#!/usr/bin/env node
/**
 * generic-auto-complete.mjs — self-completing workflow for any repo.
 * Runs on cron. Checks for available credentials and finishes pending work:
 *   - .env with STRIPE_SECRET_KEY -> runs `npm run stripe:links` if present
 *   - git remote reachable        -> commit + push pending work
 * Idempotent, prompt-free, and time-bounded so it never hangs a cron run.
 *
 * Usage: node generic-auto-complete.mjs   (run inside the target repo)
 */
import { readFileSync, existsSync } from 'node:fs';
import { resolve, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const __dirname = dirname(fileURLToPath(import.meta.url));
const root = resolve(__dirname, '..');
const envPath = resolve(root, '.env');
const TIMEOUT_MS = 90_000;

function firstLine(s){ return String(s).split(String.fromCharCode(10))[0]; }
function log(m) { console.log(`[auto ${new Date().toISOString()}] ${m}`); }

// Spawn helper: never prompt, always time-out so unattended runs can't hang.
function git(args, opts = {}) {
  return spawnSync('git', args, {
    cwd: root,
    encoding: 'utf8',
    timeout: TIMEOUT_MS,
    env: { ...process.env, GIT_TERMINAL_PROMPT: '0', GCM_TERMINAL_PROMPT: '0', GCM_INTERACTIVE: 'never', GIT_PAGER: 'cat', GIT_CONFIG_NOSYSTEM: '1' },
    ...opts,
  });
}

// Stripe links if script exists
if (existsSync(envPath)) {
  const env = readFileSync(envPath, 'utf8');
  const m = env.match(/STRIPE_SECRET_KEY=(\S+)/);
  if (m && m[1] && m[1].startsWith('sk_') && existsSync(resolve(root, 'scripts/gen-stripe-links.mjs'))) {
    log('key + gen script found — generating links…');
    const r = git(['-c', 'user.email=ansy0@ansygroup.com', '-c', 'user.name=ansy0', 'commit', '-q', '-m', 'chore: auto-complete pending work']);
    if (r.error) { log(`⚠ links commit failed: ${r.error.message}`); }
    else {
      const r2 = spawnSync('node', ['scripts/gen-stripe-links.mjs'], { cwd: root, stdio: ['ignore', 'inherit', 'inherit'], timeout: TIMEOUT_MS, env: { ...process.env, GIT_TERMINAL_PROMPT: '0', GCM_TERMINAL_PROMPT: '0', GIT_CONFIG_NOSYSTEM: '1' } });
      log(r2.error ? `⚠ links failed: ${r2.error.message}` : '✅ links done');
    }
  }
}

// Git auto-push
try {
  const st = git(['status', '--short']).stdout.trim();
  if (st) {
    git(['add', '-A']);
    git(['-c', 'user.email=ansy0@ansygroup.com', '-c', 'user.name=ansy0', 'commit', '-q', '-m', 'chore: auto-complete pending work']);
  }
  const b = git(['branch', '--show-current']).stdout.trim();
  // Retry transient network failures (GitHub 443 connect timeouts are common here).
  // Only network-level errors are retried; auth failures fail fast.
  const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
  const ATTEMPTS = 3;
  let lastErr;
  for (let i = 1; i <= ATTEMPTS; i++) {
    // stdout inherits (progress stays visible); stderr is PIPED so the failure
    // classifier below can actually read the reason (inherit => r.stderr === null).
    const r = git(['push', 'origin', b], { stdio: ['ignore', 'inherit', 'pipe'] });
    const out = (r.stderr || '') + (r.stdout || '');
    if (r.error) lastErr = r.error;
    else if (typeof r.status === 'number' && r.status !== 0) lastErr = new Error(`push exited ${r.status}`);
    else { log('✅ pushed'); lastErr = null; break; }

    if (r.stderr) process.stderr.write(r.stderr);

    const msg = String(lastErr.message || lastErr);
    // Permanent (non-transient) failures: retrying these is pure waste.
    // Note: 404 "Repository not found" is permanent here (bad remote / no access),
    // not an auth-window condition — so it must NOT trigger the retry ladder.
    const permFail = /Authentication failed|could not read Username|could not read Password|Repository not found|403 Forbidden|Invalid credentials|permission denied/i.test(out + msg);
    if (permFail) { log("⚠ permanent failure (auth/access) — not retrying: " + firstLine(msg)); throw lastErr; }
    if (i < ATTEMPTS) {
      const wait = 5000 * i;
      log("⚠ push attempt " + i + "/" + ATTEMPTS + " failed: " + firstLine(msg) + " — retrying in " + (wait/1000) + "s");
      await sleep(wait);
    } else {
      log(`⚠ push failed after ${ATTEMPTS} attempts — skipping`);
    }
  }
  if (lastErr) throw lastErr;
} catch (e) {
  log(`⚠ push skipped: ${String(e.message || e).split('\n')[0]}`);
}
log('done.');

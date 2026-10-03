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

function log(m) { console.log(`[auto ${new Date().toISOString()}] ${m}`); }

// Spawn helper: never prompt, always time-out so unattended runs can't hang.
function git(args, opts = {}) {
  return spawnSync('git', args, {
    cwd: root,
    encoding: 'utf8',
    timeout: TIMEOUT_MS,
    env: { ...process.env, GIT_TERMINAL_PROMPT: '0', GCM_TERMINAL_PROMPT: '0', GCM_INTERACTIVE: 'never', GIT_PAGER: 'cat' },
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
      const r2 = spawnSync('node', ['scripts/gen-stripe-links.mjs'], { cwd: root, stdio: ['ignore', 'inherit', 'inherit'], timeout: TIMEOUT_MS, env: { ...process.env, GIT_TERMINAL_PROMPT: '0', GCM_TERMINAL_PROMPT: '0' } });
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
  const r = git(['push', 'origin', b], { stdio: ['ignore', 'inherit', 'inherit'] });
  if (r.error) throw r.error;
  if (typeof r.status === 'number' && r.status !== 0) throw new Error(`push exited ${r.status}`);
  log('✅ pushed');
} catch (e) {
  log(`⚠ push skipped: ${String(e.message || e).split('\n')[0]}`);
}
log('done.');

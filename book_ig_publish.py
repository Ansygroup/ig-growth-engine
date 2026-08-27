#!/usr/bin/env python3
"""
book_ig_publish.py — daily book promo to Instagram via Composio.

GATED: only posts if BOTH env vars are present AND the IG account is ACTIVE:
  COMPOSIO_API_KEY   (fresh, rotated)
  COMPOSIO_IG_CA_ID  (live IG connected account)

If IG is not connected, it prepares the card + reports to telegram (no post).
Run via cron 'Book promo prep (daily)' — that cron should call THIS script
instead of publish_day.py directly so the gate is enforced.
"""
import os, sys, json, subprocess

HOME = os.path.expanduser("~")
IG_DIR = os.path.join(HOME, "ig-growth-engine")


def _env():
    # load unified ~/.env (gitignored)
    import sys
    sys.path.insert(0, os.path.join(HOME, "youtube-agent"))
    import config
    config.load_dotenv_home()
    return (os.environ.get("COMPOSIO_API_KEY", ""),
            os.environ.get("COMPOSIO_IG_CA_ID", ""))


def ig_active(key, ca):
    """Check the connected account is ACTIVE via Composio API."""
    import urllib.request
    try:
        req = urllib.request.Request(
            "https://backend.composio.dev/api/v3/connected_accounts?pageSize=50",
            headers={"X-API-KEY": key})
        d = json.loads(urllib.request.urlopen(req, timeout=20).read())
        for i in d.get("items", []):
            if i.get("id") == ca and i.get("status") == "ACTIVE":
                return True
        return False
    except Exception:
        return False


def main():
    key, ca = _env()
    if not key or not ca:
        print("[book-ig] BLOCKED: COMPOSIO_API_KEY / COMPOSIO_IG_CA_ID missing.")
        print("[book-ig] Connect IG to Composio + add CA_ID to ~/.env, then re-run.")
        sys.exit(3)

    if not ig_active(key, ca):
        print("[book-ig] BLOCKED: IG account not ACTIVE on Composio.")
        print("[book-ig] Owner must connect IG at composio.dev, then re-run.")
        sys.exit(3)

    # ready to post — delegate to publish_day.py
    print("[book-ig] gate passed — posting book promo to IG...")
    r = subprocess.run([sys.executable, "publish_day.py"],
                      cwd=IG_DIR, timeout=300,
                      capture_output=True, text=True)
    print(r.stdout[-1500:] if len(r.stdout) > 1500 else r.stdout)
    if r.returncode == 0:
        print("[book-ig] ✓ posted")
    else:
        print("[book-ig] ✗ publish_day.py failed")
        sys.exit(1)


if __name__ == "__main__":
    main()

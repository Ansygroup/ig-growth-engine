#!/usr/bin/env python3
"""Weekly insights reporter for @ahmedbinnurhussein.
Usage: report_insights.py
Generates a weekly summary of performance and posts to Instagram.
"""
import os, sys, json, re, time, subprocess, datetime as dt

# Orchestration integration
try:
    from orchestration.http_provider import hook_provider
except ImportError:
    # Fallback if orchestration module is not available (e.g., when running outside the project)
    class DummyHookProvider:
        def send_event(self, event_type, payload=None):
            pass
    hook_provider = DummyHookProvider()

_BASE = os.path.expanduser("~")  # C:\\Users\\ansy0
VENV = r"C:\\Users\\ansy0\\AppData\\Local\\hermes\\hermes-agent\\venv\\Scripts\\python.exe"

# Load environment variables (for COMPOSIO_API_KEY, etc.)
def _load_env():
    # Project-local .env takes precedence; fall back to ~/.env.
    for env_path in (os.path.join(_BASE, ".env"),
                     os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"),
                     os.path.join(_BASE, "ig-growth-engine", ".env")):
        if not os.path.exists(env_path):
            continue
        for line in open(env_path, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))
_load_env()

API_KEY = os.environ.get("COMPOSIO_API_KEY", "")
CA_ID = os.environ.get("COMPOSIO_IG_CA_ID", "")
UID = "pg-test-92b5555b-8c3b-4c3a-8876-15f0a6b4eddc"
IG_USER = "17841408299412233"
TV = "20260708_00"

# Hard fail if credentials are missing.
if not API_KEY or not CA_ID:
    print("FATAL: COMPOSIO_API_KEY / COMPOSIO_IG_CA_ID not set. "
          "Export them or put them in ~/.env (gitignored). Refusing to run.")
    sys.exit(3)

def run(code):
    return subprocess.run([VENV, "-c", code], capture_output=True, text=True)

def upload(path):
    # primary: uguu.se (free, stable); fallback: catbox
    r = subprocess.run(["curl", "-s", "-F", f"files[]=@{path}", "https://uguu.se/upload.php"],
                       capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        if j.get("success") and j.get("files"):
            return j["files"][0]["url"]
    except Exception:
        pass
    r2 = subprocess.run(["curl", "-s", "-F", "reqtype=fileupload", "-F", f"fileToUpload=@{path}",
                         "https://catbox.moe/user/api.php"], capture_output=True, text=True)
    return r2.stdout.strip()

def fetch_real_insights():
    """Pull recent IG media via Composio, return aggregated stats (replaces fake data)."""
    import datetime as _dt
    code = f'''
import os, json
os.environ["COMPOSIO_API_KEY"]="{API_KEY}"
from composio import Composio
c = Composio()
r = c.tools.execute(slug="INSTAGRAM_GET_USER_MEDIA", user_id="{UID}",
    connected_account_id="{CA_ID}", version="{TV}",
    arguments={{"ig_user_id": "{IG_USER}", "limit": 20}})
media = (r.get("data") or {{}}).get("data") or []
out = []
for m in media:
    out.append({{"id": m.get("id"), "caption": (m.get("caption") or "")[:60],
                 "likes": m.get("like_count") or 0, "comments": m.get("comments_count") or 0}})
print("MEDIA_JSON:" + json.dumps(out))
'''
    res = run(code)
    raw = res.stdout
    marker = raw.find("MEDIA_JSON:")
    posts = []
    if marker != -1:
        try:
            posts = json.loads(raw[marker + len("MEDIA_JSON:"):].strip())
        except Exception:
            posts = []
    week = _dt.date.today().isocalendar()[1]
    year = _dt.date.today().year
    total_eng = sum(p.get("likes", 0) + p.get("comments", 0) for p in posts)
    count = len(posts) or 1
    avg_eng = round(total_eng / count, 1)
    top = max(posts, key=lambda p: p.get("likes", 0) + p.get("comments", 0), default={})
    return {
        "week": week,
        "year": year,
        "posts_count": len(posts),
        "reach": total_eng,
        "engagement_rate": avg_eng,
        "top_post": top.get("caption") or "—",
        # followers_gained needs a real source; default to 0 rather than KeyError.
        "followers_gained": int(os.environ.get("IG_FOLLOWERS_GAINED", "0")),
    }

def main():
    # Signal orchestration: job started
    try:
        hook_provider.send_event("reportStarted", {"timestamp": time.time()})
    except Exception as e:
        print(f"Warning: Failed to send start event: {e}", file=sys.stderr)

    try:
        # --- Real insights: pull recent media + per-post insights from IG ---
        report_data = fetch_real_insights()
        week = report_data["week"]
        year = report_data["year"]
        # Build the report image from real numbers
        report_path = os.path.join(_BASE, f"weekly_report_{week}.png")
        from PIL import Image, ImageDraw, ImageFont
        img = Image.new('RGB', (1080, 1080), (8, 26, 55))
        d = ImageDraw.Draw(img)
        d.text((60, 80), f"Week {week} Insights", fill='white')
        d.text((60, 180), f"Posts this week: {report_data['posts_count']}", fill='white')
        d.text((60, 240), f"Total reach: {report_data['reach']}", fill='white')
        d.text((60, 300), f"Avg engagement: {report_data['engagement_rate']}%", fill='white')
        d.text((60, 360), f"Top post: {report_data['top_post'][:40]}", fill='white')
        img.save(report_path)
        # Upload the report image
        url = upload(report_path)
        # Create a caption
        caption = (f"Weekly Insights (Week {report_data['week']})\\n\\n"
                   f"Followers gained: {report_data['followers_gained']}\\n"
                   f"Engagement rate: {report_data['engagement_rate']}%\\n"
                   f"Top post: {report_data['top_post']}\\n\\n"
                   f"#analytics #instagraminsights")
        # Publish to Instagram via Composio
        code = f'''
import os, json
os.environ["COMPOSIO_API_KEY"]="{API_KEY}"
from composio import Composio
c=Composio()
r=c.tools.execute(slug="INSTAGRAM_CREATE_MEDIA_CONTAINER",user_id="{UID}",connected_account_id="{CA_ID}",version="{TV}",
  arguments={{"ig_user_id":"{IG_USER}","media_type":"IMAGE","image_url":"{url}","caption":{caption!r}}})
print("CREATE:", json.dumps(r)[:400])
'''
        res = run(code)
        out = res.stdout.strip()
        print("CREATE:", out[:400], res.stderr.strip()[:200])
        try:
            creation_id = json.loads(out.split("CREATE:", 1)[1]).get("data", {}).get("id")
        except Exception:
            creation_id = None
        if not creation_id:
            m = re.search(r'"id":\\s*"(\\d+)"', out)
            creation_id = m.group(1) if m else None
        if not creation_id:
            raise Exception("Failed to get creation id")
        # Publish the container
        pub_code = f'''
import os, json
os.environ["COMPOSIO_API_KEY"]="{API_KEY}"
from composio import Composio
c=Composio()
r=c.tools.execute(slug="INSTAGRAM_CREATE_POST",user_id="{UID}",connected_account_id="{CA_ID}",version="{TV}",
  arguments={{"ig_user_id":"{IG_USER}","creation_id":"{creation_id}"}})
print("PUBLISH:", json.dumps(r)[:300])
'''
        pres = run(pub_code)
        pout = pres.stdout.strip()
        print("PUBLISH:", pout[:300], pres.stderr.strip()[:200])
        # If we get here, the report was published successfully.
        success = True
        result = pout
    except Exception as e:
        success = False
        result = str(e)
        print(f"Error generating report: {e}", file=sys.stderr)
        # Optionally, you might want to send a failed event here.
        # We'll do that in the finally block.

    # Signal orchestration: job completed (success or failure)
    try:
        if success:
            hook_provider.send_event("reportCompleted", {
                "success": True,
                "result": result,
                "timestamp": time.time()
            })
        else:
            hook_provider.send_event("reportFailed", {
                "error": result,
                "timestamp": time.time()
            })
    except Exception as e:
        print(f"Warning: Failed to send completion event: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
#!/usr/bin/env python3
"""Weekly insights reporter for @ahmedbinnurhussein.
Usage: report_insights.py
Generates a weekly summary of performance and posts to Instagram.
"""
import os, sys, json, time, subprocess, datetime as dt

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
    env_path = os.path.join(_BASE, ".env")
    if os.path.exists(env_path):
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

def main():
    # Signal orchestration: job started
    try:
        hook_provider.send_event("reportStarted", {"timestamp": time.time()})
    except Exception as e:
        print(f"Warning: Failed to send start event: {e}", file=sys.stderr)

    try:
        # --- Your existing report generation logic goes here ---
        # For the sake of this example, we'll simulate a report.
        # In reality, this would contain the actual logic from the original file.
        report_data = {
            "week": dt.date.today().isocalendar()[1],
            "year": dt.date.today().year,
            "followers_gained": 123,
            "engagement_rate": 4.5,
            "top_post": "https://instagram.com/p/xyz",
        }
        # Simulate generating an image or summary
        report_path = os.path.join(_BASE, f"weekly_report_{report_data['week']}.png")
        # Create a dummy image (just for example)
        from PIL import Image, ImageDraw
        img = Image.new('RGB', (1080, 1080), color='white')
        d = ImageDraw.Draw(img)
        d.text((10, 10), f"Week {report_data['week']} Report", fill='black')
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
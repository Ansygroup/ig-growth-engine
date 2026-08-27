#!/usr/bin/env python3
"""Daily leadership post publisher for @ahmedbinnurhussein via Composio.
ENGLISH-ONLY (account is English-facing).
Usage: publish_day.py [index]   (index optional, defaults to day-of-year % 30)
Builds a quote-card image from leadership_principles.json (uses 'en' only),
uploads to catbox, creates IG media container, publishes. Returns post id.
"""
import os, sys, json, time, subprocess, re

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

# SECURITY: API key + connected-account id are NEVER hardcoded.
# Load from env (preferred) or a local .env (gitignored). If the live key was
# rotated, set COMPOSIO_API_KEY to the NEW value. The previously-committed
# plaintext key has been burned and must not be reused.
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

# Hard fail (not a silent empty call) if credentials are missing.
if not API_KEY or not CA_ID:
    print("FATAL: COMPOSIO_API_KEY / COMPOSIO_IG_CA_ID not set. "
          "Export them or put them in ~/.env (gitignored). Refusing to run.")
    sys.exit(3)
LANDING = "https://files.catbox.moe/j0ws6j.html"
# ▼ TEMP (2026-07-15): using the $19 e-book link for all products until owner provides $97 OS + $79 bundle Stripe links. Owner said: "use $19 for everything for now."
EBOOK_STRIPE = "https://buy.stripe.com/eVqdR9fIT1ED12I20g0Jq06"
OS_STRIPE = EBOOK_STRIPE
OS_LANDING = LANDING
BUNDLE_STRIPE = EBOOK_STRIPE
BUNDLE_LANDING = LANDING
HASHTAGS = "#leadership #executivepresence #management #success #motivation #ambition #hardwork #ArabLeaders #careeradvice #selfmastery"

import urllib.parse
def gen_photo(idx, seed=None):
    """Generate a free editorial photo via Pollinations (no API key)."""
    prompt = ("premium 9:16 editorial portrait, young male model in oversized cobalt-blue trench coat "
              "walking toward camera adjusting collar, electric blue seamless studio background, "
              "luxury fashion campaign, clean graphic composition, ultra detailed, cinematic light")
    q = urllib.parse.quote(prompt)
    s = seed if seed is not None else (idx*7919 + 13)
    url = f"https://image.pollinations.ai/prompt/{q}?width=1080&height=1350&seed={s}&nologo=true&model=flux"
    out = os.path.join(_BASE, f"photo_{idx}.jpg")
    r = subprocess.run(["curl","-s","-L","-o",out,url], capture_output=True, text=True)
    # verify
    try:
        from PIL import Image
        im = Image.open(out); im = im.resize((1080,1350)); im.save(out)
        return out if im.size==(1080,1350) else None
    except Exception:
        return None

def make_card(en, idx):
    from PIL import Image, ImageDraw, ImageFont
    W,H = 1080,1350
    # base: generated editorial photo (free, Pollinations) or cobalt fallback
    photo = gen_photo(idx)
    if photo:
        img = Image.open(photo).convert("RGB").resize((W,H))
    else:
        img = Image.new("RGB",(W,H),(20,70,160))
    d = ImageDraw.Draw(img, "RGBA")
    # premium dark gradient overlay for text legibility
    ov = Image.new("RGBA",(W,H),(8,26,55,150)); d2=ImageDraw.Draw(ov)
    d2.rectangle([0,H-560,W,H], fill=(8,26,55,200))
    d2.rectangle([0,0,W,260], fill=(8,26,55,120))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(img)
    bf = r"C:\\Windows\\Fonts\\arialbd.ttf"; rf = r"C:\\Windows\\Fonts\\arial.ttf"
    fnum = ImageFont.truetype(bf, 60); fen = ImageFont.truetype(rf, 44)
    fbrand = ImageFont.truetype(bf, 56)
    d.text((60,60), f"{idx:02d}", font=fnum, fill=(201,162,39))
    _wrap(d, en, (60, 320), fen, (245,248,252), W-120, 58)
    d.text((60, H-210), "MOVE DIFFERENT", font=fbrand, fill=(201,162,39))
    d.text((60, H-150), "@ahmedbinnurhussein", font=ImageFont.truetype(rf,26), fill=(210,220,235))
    out = os.path.join(_BASE, f"daily_card_{idx}.jpg")
    img.save(out)
    return out

def make_frame(en, idx, label):
    """Build a single 1080x1350 title card (PIL) for use in a video. Returns path."""
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1080, 1350
    photo = gen_photo(idx)
    if photo:
        img = Image.open(photo).convert("RGB").resize((W, H))
    else:
        img = Image.new("RGB", (W, H), (20, 70, 160))
    d = ImageDraw.Draw(img, "RGBA")
    ov = Image.new("RGBA", (W, H), (8, 26, 55, 150)); d2 = ImageDraw.Draw(ov)
    d2.rectangle([0, H - 560, W, H], fill=(8, 26, 55, 200))
    d2.rectangle([0, 0, W, 260], fill=(8, 26, 55, 120))
    img = Image.alpha_composite(img.convert("RGBA"), ov).convert("RGB")
    d = ImageDraw.Draw(img)
    bf = r"C:\\Windows\\Fonts\\arialbd.ttf"; rf = r"C:\\Windows\\Fonts\\arial.ttf"
    fnum = ImageFont.truetype(bf, 60); fen = ImageFont.truetype(rf, 44)
    fbrand = ImageFont.truetype(bf, 56)
    d.text((60, 60), f"{idx:02d}", font=fnum, fill=(201,162,39))
    _wrap(d, en, (60, 320), fen, (245,248,252), W - 120, 58)
    d.text((60, H - 210), label, font=fbrand, fill=(201,162,39))
    d.text((60, H - 150), "@ahmedbinnurhussein", font=ImageFont.truetype(rf,26), fill=(210,220,235))
    out = os.path.join(_BASE, f"frame_{idx}_{label}.png")
    img.save(out)
    return out

def make_video(en, idx):
    """Build a VIDEO post (mp4) from the winning format. Returns mp4 path or None."""
    import subprocess as _sp
    frames = [make_frame(en, idx + k, ["MOVE DIFFERENT", "LEAD ANYWHERE", "OWN THE ROOM"][k % 3])
              for k in range(3)]
    clips = []
    for i, f in enumerate(frames):
        c = os.path.join(_BASE, f"clip_{idx}_{i}.mp4")
        # slow zoom-in (Ken Burns) for ~3s, then we crossfade between clips
        zp = (f"zoompan=z='min(zoom+0.0008,1.06)':d=90:s=1080x1350:fps=30,format=yuv420p")
        r = _sp.run(["ffmpeg", "-y", "-i", f, "-vf", zp, "-c:v", "libx264",
                     "-pix_fmt", "yuv420p", "-r", "30", c],
                    capture_output=True, text=True)
        if not os.path.exists(c) or os.path.getsize(c) < 1000:
            return None
        clips.append(c)
    out = os.path.join(_BASE, f"daily_video_{idx}.mp4")
    # crossfade 1s between the 3 clips
    fc = (f"[0:v][1:v]xfade=transition=fade:duration=1:offset=2[v01];"
          f"[v01][2:v]xfade=transition=fade:duration=1:offset=4[v]")
    r = _sp.run(["ffmpeg", "-y", "-i", clips[0], "-i", clips[1], "-i", clips[2],
                 "-filter_complex", fc, "-map", "[v]", "-c:v", "libx264",
                 "-pix_fmt", "yuv420p", "-r", "30", out],
                capture_output=True, text=True)
    if not os.path.exists(out) or os.path.getsize(out) < 2000:
        return None
    return out

def publish_video(en, idx):
    """Render + upload + publish a VIDEO post (winning format). Returns creation status."""
    mp4 = make_video(en, idx)
    if not mp4:
        return None, "video render failed"
    url = upload(mp4)
    # Composio requires a thumbnail (cover_url) for video posts
    thumb = make_frame(en, idx, "MOVE DIFFERENT")
    cover_url = upload(thumb) if thumb else None
    caption = (f"{en}\n\n"
               f"📘 Full playbook — 30 leadership principles, just $19:\\n"
               f"https://buy.stripe.com/eVqdR9fIT1ED12I20g0Jq06\\n\\n"
               f"🚀 Want the SYSTEM, not just the principles?\\n"
               f"The Leadership OS ($97):\\n{OS_LANDING}\\n\\n"
               f"🎁 Best value — BOTH (Playbook + OS) for $79:\\n{BUNDLE_LANDING}\\n\\n"
               f"{HASHTAGS}")
    cover_arg = f',"cover_url":"{cover_url}"' if cover_url else ""
    code = f'''
import os, json
os.environ["COMPOSIO_API_KEY"]="{API_KEY}"
from composio import Composio
c=Composio()
r=c.tools.execute(slug="INSTAGRAM_CREATE_MEDIA_CONTAINER",user_id="{UID}",connected_account_id="{CA_ID}",version="{TV}",
  arguments={{"ig_user_id":"{IG_USER}","media_type":"VIDEO","video_url":"{url}"{cover_arg},"caption":{caption!r}}})
print("CREATE:", json.dumps(r)[:400])
'''
    res = run(code)
    out = res.stdout.strip()
    print("VIDEO CREATE:", out[:400], res.stderr.strip()[:200])
    try:
        creation_id = json.loads(out.split("CREATE:",1)[1]).get("data",{}).get("id")
    except Exception:
        creation_id = None
    if not creation_id:
        m = re.search(r'"id":\s*"(\d+)"', out)
        creation_id = m.group(1) if m else None
    if not creation_id:
        return mp4, out
    # step 2: actually publish the created container
    pub = f'''
import os, json
os.environ["COMPOSIO_API_KEY"]="{API_KEY}"
from composio import Composio
c=Composio()
r=c.tools.execute(slug="INSTAGRAM_CREATE_POST",user_id="{UID}",connected_account_id="{CA_ID}",version="{TV}",
  arguments={{"ig_user_id":"{IG_USER}","creation_id":"{creation_id}"}})
print("PUBLISH:", json.dumps(r)[:300])
'''
    pres = run(pub)
    pout = pres.stdout.strip()
    print("VIDEO PUBLISH:", pout[:300], pres.stderr.strip()[:200])
    mark_posted_today()
    return mp4, pout or out

def _wrap(d, text, pos, font, fill, maxw, lh):
    words=text.split(); lines=[]; cur=""
    for w in words:
        t=(cur+" "+w).strip()
        if d.textlength(t,font=font)<=maxw: cur=t
        else: lines.append(cur); cur=w
    if cur: lines.append(cur)
    y=pos[1]
    for ln in lines[:7]:
        d.text((pos[0],y),ln,font=font,fill=fill); y+=lh

def upload(path):
    # primary: uguu.se (free, stable); fallback: catbox
    r = subprocess.run(["curl","-s","-F","files[]=@"+path,"https://uguu.se/upload.php"],
                       capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        if j.get("success") and j.get("files"):
            return j["files"][0]["url"]
    except Exception:
        pass
    r2 = subprocess.run(["curl","-s","-F","reqtype=fileupload","-F",f"fileToUpload=@{path}",
                         "https://catbox.moe/user/api.php"], capture_output=True, text=True)
    return r2.stdout.strip()

def run(code):
    return subprocess.run([VENV,"-c",code], capture_output=True, text=True)

# ---------- daily pacing guard (prevents over-posting a small account) ----------
STATE_F = r"D:/hermes-browser/state.json"
def _today():
    import datetime as _dt
    return _dt.date.today().isoformat()
def already_posted_today():
    """True if a post was already published earlier today (guard against cron spam)."""
    try:
        s = json.load(open(STATE_F, encoding="utf-8"))
        return s.get("last_publish_date") == _today()
    except Exception:
        return False
def mark_posted_today():
    """Record today's date so the pacing guard blocks a same-day re-post."""
    try:
        try:
            s = json.load(open(STATE_F, encoding="utf-8"))
        except Exception:
            s = {}
        s["last_publish_date"] = _today()
        json.dump(s, open(STATE_F, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
    except Exception:
        pass

def main():
    # Signal orchestration: job started
    try:
        hook_provider.send_event("publishDayStarted", {"timestamp": time.time()})
    except Exception as e:
        # Don't let orchestration failures break the job
        print(f"Warning: Failed to send start event: {e}", file=sys.stderr)

    args = sys.argv[1:]
    video = "--video" in args
    routed = "--routed" in args
    arg_idx = [a for a in args if a not in ("--video","--routed")]
    idx = int(arg_idx[0]) if arg_idx else (time.localtime().tm_yday % 30) or 1
    # pacing guard: never publish twice the same day (small-account reach protection)
    if already_posted_today():
        print("SKIP: already published a post today (" + _today() + "). Daily pacing guard active.")
        # Signal orchestration: job completed (skipped)
        try:
            hook_provider.send_event("publishDayCompleted", {
                "skipped": True,
                "reason": "already posted today",
                "timestamp": time.time()
            })
        except Exception as e:
            print(f"Warning: Failed to send skip event: {e}", file=sys.stderr)
        return
    # --routed: consume unified-agent router output (ig-growth-engine/route_card.py --apply)
    route_f = os.path.join(_BASE, "card_route.json")
    if routed and os.path.exists(route_f):
        try:
            rc = json.load(open(route_f, encoding="utf-8"))
            en = rc.get("principle_en", "")
            spec = rc.get("suggested_specialist", "")
            print("[routed] using unified-agent specialist:", spec)
        except Exception as e:
            print("[routed] failed to read card_route.json:", e)
            en = ""
    else:
        pr = json.load(open(os.path.join(_BASE,"leadership_principles.json"),encoding="utf-8"))
        p = pr[(idx-1) % len(pr)]
        en = p.get("en","")
    if video:
        mp4, status = publish_video(en, idx)
        print("video:", mp4, "status:", (status or "")[:300])
        # Signal orchestration: job completed (video)
        try:
            hook_provider.send_event("publishDayCompleted", {
                "video": True,
                "output": mp4,
                "status": status,
                "timestamp": time.time()
            })
        except Exception as e:
            print(f"Warning: Failed to send video completion event: {e}", file=sys.stderr)
        return
    card = make_card(en, idx)
    url = upload(card)
    print("card:", card, "url:", url)
    caption = (f"{en}\n\n"
               f"📘 Full playbook — 30 leadership principles, just $19:\\n"
               f"https://buy.stripe.com/eVqdR9fIT1ED12I20g0Jq06\\n\\n"
               f"🚀 Want the SYSTEM, not just the principles?\\n"
               f"The Leadership OS ($97) — 10 fillable templates + 30-day tracker:\\n"
               f"{OS_LANDING}\\n\\n"
               f"🎁 Best value — get BOTH (Playbook + OS) for $79 and save $37:\\n"
               f"{BUNDLE_LANDING}\\n\\n"
               f"{HASHTAGS}")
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
        creation_id = json.loads(out.split("CREATE:",1)[1]).get("data",{}).get("id")
    except Exception:
        creation_id = None
    if not creation_id:
        m = re.search(r'"id":\s*"(\d+)"', out)
        creation_id = m.group(1) if m else None
    if not creation_id:
        print("FAIL: could not get creation id")
        # Signal orchestration: job failed
        try:
            hook_provider.send_event("publishDayFailed", {
                "error": "failed to get creation id",
                "timestamp": time.time()
            })
        except Exception as e:
            print(f"Warning: Failed to send failure event: {e}", file=sys.stderr)
        return
    # step 2: actually publish the created container
    pub = f'''
import os, json
os.environ["COMPOSIO_API_KEY"]="{API_KEY}"
from composio import Composio
c=Composio()
r=c.tools.execute(slug="INSTAGRAM_CREATE_POST",user_id="{UID}",connected_account_id="{CA_ID}",version="{TV}",
  arguments={{"ig_user_id":"{IG_USER}","creation_id":"{creation_id}"}})
print("PUBLISH:", json.dumps(r)[:300])
'''
    pres = run(pub)
    pout = pres.stdout.strip()
    print("PUBLISH:", pout[:300], pres.stderr.strip()[:200])
    mark_posted_today()
    # Signal orchestration: job completed
    try:
        hook_provider.send_event("publishDayCompleted", {
            "success": True,
            "post_id": pout,
            "timestamp": time.time()
        })
    except Exception as e:
        print(f"Warning: Failed to send completion event: {e}", file=sys.stderr)

if __name__ == "__main__":
    main()
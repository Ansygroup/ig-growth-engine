#!/usr/bin/env python3
"""Weekly CAROUSEL publisher for @ahmedbinnurhussein via Composio.
Builds a 7-slide premium carousel (cover + 5 principles + CTA) as 1080x1350 JPGs,
uploads each, and publishes as a single IG carousel post.
ENGLISH-ONLY copy (account is English-facing).

Usage:
    publish_carousel.py [start_idx] [--dry]
        start_idx — first principle index (1-30). Defaults to this week's slice.
        --dry     — render slides + caption locally, skip upload & publish.
"""
import os, sys, json, time, subprocess

_BASE = os.path.expanduser("~")
VENV = r"C:\Users\ansy0\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe"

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

EBOOK_STRIPE = "https://buy.stripe.com/eVqdR9fIT1ED12I20g0Jq06"
HASHTAGS = ("#leadership #executivepresence #management #success #motivation "
            "#ambition #hardwork #ArabLeaders #careeradvice #selfmastery")

if not API_KEY or not CA_ID:
    print("FATAL: COMPOSIO_API_KEY / COMPOSIO_IG_CA_ID not set.")
    sys.exit(3)

# ---------------------------------------------------------------- design system
# Editorial Luxury vibe: ink navy + ivory + muted gold, film-grain paper feel.
INK      = (12, 18, 32)        # deep ink navy
INK_2    = (20, 30, 50)
GOLD     = (201, 162, 39)      # muted antique gold — the single accent
IVORY    = (246, 243, 236)     # warm paper white
GREY     = (150, 160, 178)     # muted steel
FAINT    = (26, 38, 62)        # ghost-number tint
SLIDE_W, SLIDE_H = 1080, 1350
OUT_DIR  = os.path.join(_BASE, "carousel_out")

SERIF    = r"C:\Windows\Fonts\georgia.ttf"
SERIF_B  = r"C:\Windows\Fonts\georgiab.ttf"
SANS     = r"C:\Windows\Fonts\arial.ttf"
SANS_B   = r"C:\Windows\Fonts\arialbd.ttf"


def _font(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def _wrap_text(draw, text, font, max_w):
    """Word-wrap into lines fitting max_w. Returns list[str]."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def _draw_center(draw, lines, font, cx, y, fill, lh):
    for ln in lines:
        tw = draw.textlength(ln, font=font)
        draw.text((cx - tw / 2, y), ln, font=font, fill=fill)
        y += lh
    return y


# ---------------------------------------------------------------- slide builders
def _noise_overlay(img):
    """Subtle film-grain / paper texture."""
    import random
    from PIL import Image
    random.seed(7)  # deterministic grain
    px = img.load()
    for _ in range(SLIDE_W * SLIDE_H // 42):
        x = random.randrange(SLIDE_W)
        y = random.randrange(SLIDE_H)
        r, g, b = px[x, y]
        delta = random.choice((-5, -4, -3, 3, 4))
        px[x, y] = (max(0, min(255, r + delta)),
                    max(0, min(255, g + delta)),
                    max(0, min(255, b + delta)))


def _vignette(d):
    """Soft radial falloff so edges feel printed, not digital."""
    for i, alpha in ((0, 26), (18, 18), (36, 10)):
        d.rectangle([i, i, SLIDE_W - i, SLIDE_H - i],
                    outline=(0, 0, 0, alpha), width=18)


def _new_slide():
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (SLIDE_W, SLIDE_H), INK)
    d = ImageDraw.Draw(img, "RGBA")
    _noise_overlay(img)
    _vignette(d)
    return img, d


def _dot_grid(d, x0, y0, cols, rows, gap=22, r=2, color=(201, 162, 39, 90)):
    """Decorative dot-grid motif (top-right corner)."""
    for cx in range(cols):
        for cy in range(rows):
            x = x0 + cx * gap
            y = y0 + cy * gap
            d.ellipse([x - r, y - r, x + r, y + r], fill=color)


def _pill(d, cx, y, text, f):
    """Micro eyebrow pill — centered at cx."""
    pad_x, pad_y = 26, 12
    tw = d.textlength(text, font=f)
    w = tw + pad_x * 2
    h = f.size + pad_y * 2
    x0 = cx - w / 2
    d.rounded_rectangle([x0, y, x0 + w, y + h], radius=h / 2,
                        outline=(201, 162, 39, 120), width=2)
    d.text((cx - tw / 2, y + pad_y - 2), text, font=f, fill=GOLD)
    return y + h


def _chrome(d, slide_no, total, kicker="LEADERSHIP OS"):
    """Brand chrome: eyebrow pill top-center, footer rule + handle + page counter."""
    f_cap   = _font(SANS_B, 24)
    f_foot  = _font(SANS, 24)

    # top: eyebrow pill
    _pill(d, SLIDE_W // 2, 44, kicker.upper(), f_cap)

    # bottom: hairline, then handle left, page counter right
    d.line([72, SLIDE_H - 96, SLIDE_W - 72, SLIDE_H - 96], fill=(80, 92, 116, 110), width=1)
    d.text((72, SLIDE_H - 76), "@ahmedbinnurhussein", font=f_foot, fill=GREY)
    pc = f"{slide_no:02d} / {total:02d}"
    tw = d.textlength(pc, font=f_cap)
    d.text((SLIDE_W - 72 - tw, SLIDE_H - 76), pc, font=f_cap, fill=GOLD)


def slide_cover(theme):
    img, d = _new_slide()
    f_kicker = _font(SANS_B, 34)
    f_title  = _font(SERIF_B, 96)
    f_sub    = _font(SERIF, 42)
    f_hint   = _font(SANS_B, 30)

    _dot_grid(d, SLIDE_W - 72 - 5 * 22, 150, 5, 4)

    _pill(d, SLIDE_W // 2, 220, "THIS WEEK", f_kicker)

    lines = _wrap_text(d, theme, f_title, SLIDE_W - 160)
    total_h = len(lines) * 122
    y = (SLIDE_H - total_h) // 2 - 70
    y = _draw_center(d, lines, f_title, SLIDE_W // 2, y, IVORY, 122)

    sub_lines = ("Five principles to lead with calm,",
                 "clarity, and command.")
    yy = y + 36
    for ln in sub_lines:
        tw = d.textlength(ln, font=f_sub)
        d.text(((SLIDE_W - tw) / 2, yy), ln, font=f_sub, fill=GREY)
        yy += 58

    t = "SWIPE  →"
    tw = d.textlength(t, font=f_hint)
    d.text(((SLIDE_W - tw) / 2, SLIDE_H - 210), t, font=f_hint, fill=GOLD)
    _chrome(d, 1, 7)
    return img


def slide_principle(idx_global, slide_no, body):
    img, d = _new_slide()
    f_num   = _font(SERIF_B, 260)
    f_label = _font(SANS_B, 28)
    f_body  = _font(SERIF, 54)

    # giant ghost numeral — top-right, behind everything, quiet
    num = f"{idx_global:02d}"
    nw = d.textlength(num, font=f_num)
    d.text((SLIDE_W - 80 - nw, 150), num, font=f_num, fill=(22, 32, 52))

    # gold rule + label, left aligned above body
    d.rectangle([80, 580, 216, 588], fill=GOLD)
    d.text((80, 610), "LEADERSHIP PRINCIPLE", font=f_label, fill=GOLD)

    lines = _wrap_text(d, body, f_body, SLIDE_W - 160)
    total_h = len(lines) * 84
    y = max(700, (SLIDE_H - total_h) // 2 + 40)
    y = _draw_center(d, lines, f_body, SLIDE_W // 2, y, IVORY, 84)
    _chrome(d, slide_no, 7)
    return img


def slide_cta():
    img, d = _new_slide()
    f_title = _font(SERIF_B, 76)
    f_body  = _font(SERIF, 42)
    f_btn   = _font(SANS_B, 46)
    f_note  = _font(SANS, 30)

    _dot_grid(d, 80, 210, 5, 4)

    # serif headline with one gold word
    head1, head2 = "WANT ALL 30", "PRINCIPLES?"
    f_head = _font(SERIF_B, 84)
    y = 300
    for ln, color in ((head1, IVORY), (head2, GOLD)):
        tw = d.textlength(ln, font=f_head)
        d.text(((SLIDE_W - tw) / 2, y), ln, font=f_head, fill=color)
        y += 108

    d.line([SLIDE_W // 2 - 60, y + 30, SLIDE_W // 2 + 60, y + 30],
           fill=(201, 162, 39, 200), width=3)

    body = ("The full playbook, distilled for the Arab manager. "
            "Read it this weekend. Apply it Monday.")
    lines = _wrap_text(d, body, f_body, SLIDE_W - 220)
    y = _draw_center(d, lines, f_body, SLIDE_W // 2, y + 80, GREY, 60)

    # double-bezel gold CTA: outer ring + inner pill
    bw, bh = 680, 132
    bx, by = (SLIDE_W - bw) // 2, y + 90
    d.rounded_rectangle([bx - 10, by - 10, bx + bw + 10, by + bh + 10],
                        radius=(bh + 20) / 2, outline=(201, 162, 39, 110), width=2)
    d.rounded_rectangle([bx, by, bx + bw, by + bh], radius=bh / 2, fill=GOLD)
    t = "GET THE PLAYBOOK · $19"
    tw = d.textlength(t, font=f_btn)
    d.text((SLIDE_W // 2 - tw / 2, by + (bh - 46) // 2), t, font=f_btn, fill=INK)

    note = "link in bio"
    tw = d.textlength(note, font=f_note)
    d.text((SLIDE_W // 2 - tw / 2, by + bh + 56), note, font=f_note, fill=GOLD)
    _chrome(d, 7, 7)
    return img


# ---------------------------------------------------------------- carousel core
def build_carousel(start_idx):
    """Render 7 slides for principles [start_idx .. start_idx+4]. Returns list of paths."""
    from PIL import Image  # noqa
    os.makedirs(OUT_DIR, exist_ok=True)
    pr = json.load(open(os.path.join(_BASE, "leadership_principles.json"), encoding="utf-8"))
    n = len(pr)
    picks = [(start_idx + k) for k in range(5)]
    bodies = [pr[(i - 1) % n].get("en", "").strip() for i in picks]
    theme = "The Five Rules of Calm Command"

    slides = [("cover", slide_cover(theme))]
    for k, (ig, body) in enumerate(zip(picks, bodies), start=2):
        slides.append((f"p{ig}", slide_principle(ig, k, body)))
    slides.append(("cta", slide_cta()))

    paths = []
    stamp = time.strftime("%Y%m%d")
    index = 1
    for name, img in slides:
        p = os.path.join(OUT_DIR, f"carousel_{stamp}_{index:02d}_{name}.jpg")
        img.save(p, "JPEG", quality=92)
        paths.append(p)
        index += 1
    return paths, bodies, picks


def upload(path):
    r = subprocess.run(["curl", "-s", "-F", "files[]=@" + path,
                        "https://uguu.se/upload.php"], capture_output=True, text=True)
    try:
        j = json.loads(r.stdout)
        if j.get("success") and j.get("files"):
            return j["files"][0]["url"]
    except Exception:
        pass
    r2 = subprocess.run(["curl", "-s", "-F", "reqtype=fileupload",
                         "-F", f"fileToUpload=@{path}",
                         "https://catbox.moe/user/api.php"], capture_output=True, text=True)
    return r2.stdout.strip()


def run_code(code):
    return subprocess.run([VENV, "-c", code], capture_output=True, text=True)


def build_caption(bodies):
    bullets = "\n".join(f"• {b.split('.')[0]}." for b in bodies)
    return (
        "5 principles to lead with calm this week.\n"
        "Save this post — and swipe to the last slide.\n\n"
        f"{bullets}\n\n"
        "📘 The full 30-principle playbook ($19):\n"
        f"{EBOOK_STRIPE}\n\n"
        f"{HASHTAGS}"
    )


def _thumb_from(path):
    """Create a small JPEG thumbnail from a slide path. Returns local path."""
    from PIL import Image
    img = Image.open(path).convert("RGB")
    img.thumbnail((540, 675))
    out = path.replace(".jpg", "_thumb.jpg")
    img.save(out, "JPEG", quality=80)
    return out


def publish(image_pairs, caption):
    """Create item containers for each image, then publish the carousel.
    image_pairs: list of (full_url, thumb_url)."""
    item_code_tpl = '''
import os, json
os.environ["COMPOSIO_API_KEY"] = "%s"
from composio import Composio
c = Composio()
r = c.tools.execute(slug="INSTAGRAM_CREATE_MEDIA_CONTAINER", user_id="%s",
    connected_account_id="%s", version="%s",
    arguments={"ig_user_id": "%s", "is_carousel_item": True,
               "image_url": "%s"})
print("ITEM:", json.dumps(r)[:300])
'''
    ids = []
    for u, t in image_pairs:
        res = run_code(item_code_tpl % (API_KEY, UID, CA_ID, TV, IG_USER, u))
        out = res.stdout.strip()
        print("  item:", out[:160], res.stderr.strip()[:120])
        iid = None
        try:
            iid = (json.loads(out.split("ITEM:", 1)[1]).get("data") or {}).get("id")
        except Exception:
            import re as _re
            m = _re.search(r'"id":\s*"(\d+)"', out)
            iid = m.group(1) if m else None
        if not iid:
            print("ABORT: failed to create item for", u)
            return None
        ids.append(iid)
        time.sleep(2)

    # Try Composio's flat children format first (comma-joined string)
    children_str = ",".join(ids)
    cover_image_url = image_pairs[0][0]
    parent_code = f'''
import os, json
os.environ["COMPOSIO_API_KEY"] = "{API_KEY}"
from composio import Composio
c = Composio()
r = c.tools.execute(slug="INSTAGRAM_CREATE_MEDIA_CONTAINER", user_id="{UID}",
    connected_account_id="{CA_ID}", version="{TV}",
    arguments={{"ig_user_id": "{IG_USER}", "media_type": "CAROUSEL",
                "image_url": "{cover_image_url}",
                "children": "{children_str}", "caption": {caption!r}}})
print("PARENT:", json.dumps(r)[:400])
'''
    res = run_code(parent_code)
    out = res.stdout.strip()
    print("parent:", out[:200], res.stderr.strip()[:120])
    try:
        parent_id = (json.loads(out.split("PARENT:", 1)[1]).get("data") or {}).get("id")
    except Exception:
        import re as _re
        m = _re.search(r'"id":\s*"(\d+)"', out)
        parent_id = m.group(1) if m else None
    if not parent_id:
        return None

    pub_code = f'''
import os, json
os.environ["COMPOSIO_API_KEY"] = "{API_KEY}"
from composio import Composio
c = Composio()
r = c.tools.execute(slug="INSTAGRAM_CREATE_POST", user_id="{UID}",
    connected_account_id="{CA_ID}", version="{TV}",
    arguments={{"ig_user_id": "{IG_USER}", "creation_id": "{parent_id}"}})
print("PUBLISH:", json.dumps(r)[:300])
'''
    pres = run_code(pub_code)
    pout = pres.stdout.strip()
    print("publish:", pout[:200], pres.stderr.strip()[:120])
    return parent_id, pout


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    dry = "--dry" in sys.argv
    # default: this week's slice (week-of-year mapped onto 30 principles, step 5)
    week = int(time.strftime("%U"))
    start_idx = int(args[0]) if args else ((week * 5) % 25) + 1

    paths, bodies, picks = build_carousel(start_idx)
    print("slides:")
    for p in paths:
        print("  ", p, os.path.getsize(p) // 1024, "KB")
    caption = build_caption(bodies)
    print("\ncaption preview:\n" + caption[:400] + "\n...")

    if dry:
        print("\n[--dry] skipping upload + publish.")
        return

    urls = []
    for p in paths:
        u = upload(p)
        t = upload(_thumb_from(p))
        print("uploaded:", u, "| thumb:", t)
        urls.append((u, t))
        time.sleep(1)
    result = publish(urls, caption)
    print("RESULT:", result)


if __name__ == "__main__":
    main()

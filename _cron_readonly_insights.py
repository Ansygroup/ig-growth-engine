#!/usr/bin/env python3
"""READ-ONLY weekly IG insights pull for @ahmedbinnurhussein.
Loads project .env, pulls recent media + per-post insights via Composio.
Does NOT publish, does NOT write to the account.
"""
import os, sys, json, datetime as dt

BASE = r"C:\Users\ansy0\ig-growth-engine"
ENV = os.path.join(BASE, ".env")

def load_env():
    if os.path.exists(ENV):
        for line in open(ENV, encoding="utf-8"):
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ[k.strip()] = v.strip().strip('"').strip("'")

load_env()
API_KEY = os.environ.get("COMPOSIO_API_KEY", "")
CA_ID = os.environ.get("COMPOSIO_IG_CA_ID", "")
if not API_KEY or not CA_ID:
    print("FATAL: missing creds")
    sys.exit(3)

UID = "pg-test-92b5555b-8c3b-4c3a-8876-15f0a6b4eddc"
IG_USER = "17841408299412233"
TV = "20260708_00"

os.environ["COMPOSIO_API_KEY"] = API_KEY
from composio import Composio
c = Composio()

def safe(label, fn):
    try:
        return fn()
    except Exception as e:
        print(f"[{label}] ERROR: {type(e).__name__}: {str(e)[:300]}")
        return None

print("=" * 62)
print(f"IG INSIGHTS — @ahmedbinnurhussein  ({dt.date.today()})")
print("=" * 62)

media = []
def get_media():
    r = c.tools.execute(slug="INSTAGRAM_GET_USER_MEDIA", user_id=UID,
        connected_account_id=CA_ID, version=TV,
        arguments={"ig_user_id": IG_USER, "limit": 20})
    return (r.get("data") or {}).get("data") or []
media = safe("MEDIA", get_media) or []
print(f"\nPOSTS FETCHED: {len(media)}")

rows = []
for m in media:
    mid = m.get("id")
    cap = (m.get("caption") or "")[:90].replace("\n", " ")
    likes = m.get("like_count") or 0
    comments = m.get("comments_count") or 0
    ts = m.get("timestamp") or m.get("created_time") or ""
    ins = {}
    if mid:
        ins = safe(f"INS:{mid}", lambda mid=mid: c.tools.execute(
            slug="INSTAGRAM_GET_MEDIA_INSIGHTS", user_id=UID,
            connected_account_id=CA_ID, version=TV,
            arguments={"ig_user_id": IG_USER, "media_id": mid}) or {}) or {}
    data = ins.get("data") or []
    reach = saved = views = plays = 0
    for e in data:
        n = (e.get("name") or "")
        v = e.get("values") or []
        val = v[0].get("value") if v and isinstance(v[0], dict) else e.get("value")
        try: val = float(val)
        except Exception: val = 0
        if "reach" in n: reach = max(reach, val)
        elif "saved" in n: saved = max(saved, val)
        elif "play" in n or "views" in n: views = max(views, val)
        elif "like" in n: likes = max(likes, int(val))
        elif "comment" in n: comments = max(comments, int(val))
    rows.append(dict(id=mid, cap=cap, reach=reach, saved=saved, views=views,
                     likes=likes, comments=comments, ts=ts))
    print(f"\n  [{mid}] {ts[:10] if ts else '?'}")
    print(f"    reach={int(reach)}  saved={int(saved)}  views/plays={int(views)}  "
          f"likes={int(likes)}  comments={int(comments)}")
    print(f"    {cap[:80]}")

print("\n" + "-" * 62)
print("TOTALS (all fetched posts)")
print("-" * 62)
tot_reach = sum(r["reach"] for r in rows)
tot_saved = sum(r["saved"] for r in rows)
tot_views = sum(r["views"] for r in rows)
tot_likes = sum(r["likes"] for r in rows)
tot_com = sum(r["comments"] for r in rows)
print(f"reach={int(tot_reach)}  saved={int(tot_saved)}  views={int(tot_views)}  "
      f"likes={int(tot_likes)}  comments={int(tot_com)}")

wk = dt.date.today().isocalendar()[1]
print(f"\nWEEK {wk} SUMMARY")
print(f"  posts fetched : {len(rows)}")
print(f"  total reach   : {int(tot_reach)}")
print(f"  total saved   : {int(tot_saved)}")
print(f"  total views   : {int(tot_views)}")
print(f"  total likes   : {int(tot_likes)}")
print(f"  avg engagement: {round((tot_likes+tot_com)/max(len(rows),1),1)}")

if rows:
    top = max(rows, key=lambda r: r["reach"] + r["likes"] + r["saved"])
    print(f"\n  TOP POST: {top['cap'][:70]}")
    print(f"    reach={int(top['reach'])} saved={int(top['saved'])} likes={int(top['likes'])}")
print("\nDONE (read-only; nothing published)")

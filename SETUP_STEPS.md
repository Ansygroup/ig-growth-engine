# Launch: The Arab Manager's Leadership OS ($97)

Deliverables built (no cost):
- `build_os.py` → generates `The_Arab_Manager_Leadership_OS.pdf` (15 pages, fillable workbook + 10 templates)
- `leadership_os_landing.html` → sales page (Stripe button has a placeholder — fill it below)

## Step 1 — Create the Stripe Payment Links (2 min each, free)
You must do this in YOUR Stripe account (agent does not touch financial accounts).
Go to https://dashboard.stripe.com/payment-links → **New** → One-time payment → USD.

**A) Leadership OS — $97**
- amount **97.00**, name "The Arab Manager's Leadership OS"
- replace `REPLACE_WITH_OS_97_LINK` in `leadership_os_landing.html` and `OS_STRIPE` in `publish_day.py`

**B) Full System Bundle — $79** (Playbook $19 + OS $97, save $37)
- amount **79.00**, name "The Arab Manager's Full System (Playbook + OS)"
- replace `REPLACE_WITH_BUNDLE_79_LINK` in `leadership_bundle_landing.html` and `BUNDLE_STRIPE` in `publish_day.py`

PDF delivery (both): under **Confirmation page**, either DM the buyer the PDF manually, or
put a free permanent file link (uguu.se / catbox) in the "Thank you" message for auto-delivery.

## Step 2 — Deploy the sales pages (free, permanent)
Go to https://app.netlify.com/drop and drag each HTML file:
- `leadership_os_landing.html` → note its URL → set `OS_LANDING` in `publish_day.py`
- `leadership_bundle_landing.html` → note its URL → set `BUNDLE_LANDING` in `publish_day.py`
(Optional) Site settings → Domain → add your own domain to each.

## Step 3 — Cross-sell on IG (drive traffic)
The daily poster (`publish_day.py`) now cross-sells all three tiers via variables at the top:
- `OS_STRIPE` / `OS_LANDING` — the $97 OS
- `BUNDLE_STRIPE` / `BUNDLE_LANDING` — the $79 bundle

The caption now appends, after the $19 line:
```
🚀 Want the SYSTEM, not just the principles?
The Leadership OS ($97) — 10 fillable templates + 30-day tracker:
<OS_LANDING>

🎁 Best value — get BOTH (Playbook + OS) for $79 and save $37:
<BUNDLE_LANDING>
```
Fill the four variables above and the daily cron post sells the whole ladder for you.

Also add:
- A pinned Story / highlight: "Got the Playbook? Run the OS."
- A carousel post: "30 principles → 10 templates you actually fill in."

## Files
- `The_Arab_Manager_Leadership_OS.pdf` — the product (rebuild anytime: `python build_os.py`)
- `leadership_os_landing.html` — sales page
- `build_os.py` — generator
- `SETUP_STEPS.md` — this file

© 2026 @ahmedbinnurhussein

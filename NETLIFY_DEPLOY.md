# Deploy to Netlify (free, permanent)

1. Go to https://app.netlify.com/drop
2. Drag the file `playbook_landing.html` into the page
3. Netlify gives you a URL like: https://xxxx.netlify.app
4. (Optional) Site settings → Domain → add your own domain

Then send the Netlify URL to the agent so it can:
- update `publish_day.py` LANDING variable
- update the bio_cta / intro post captions to point to the permanent link

## Current files
- playbook_landing.html  -> the sales page (Stripe buy button: buy.stripe.com/eVqdR9fIT1ED12I20g0Jq06)
- The_Arab_Manager_Leadership_Playbook.pdf -> the product (30 principles, EN)
- publish_day.py -> daily IG poster (cron 04:30 UTC)

## Note
catbox/uguu links are temporary. Netlify/Pages = permanent free hosting.

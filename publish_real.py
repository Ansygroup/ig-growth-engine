"""Full carousel publish via proxy."""
import sys, os, time, json
LOG = open(r'C:\Users\ansy0\ig-growth-engine\publish_real.log', 'w', encoding='utf-8')
def lg(m):
    print(m, flush=True); LOG.write(m+'\n'); LOG.flush()
for line in open(os.path.expanduser('~/.env'), encoding='utf-8'):
    line = line.strip()
    if line and '=' in line and not line.startswith('#'):
        k, v = line.split('=', 1); os.environ[k.strip()] = v.strip().strip('"\'')
from composio import Composio
CA_ID = 'ca_d461BvmxN65-'
c = Composio()
# Get real IG id
r = c.tools.proxy(endpoint='/me?fields=id', method='GET', connected_account_id=CA_ID)
REAL_ID = r.data['id']
lg(f'real ig id: {REAL_ID}')

# Existing 7 real slides (full-resolution, not thumbs) — refreshed filenames
slides_urls = [
    ('01_cover', 'https://h.uguu.se/jDRgcHqN.jpg'),
    ('02_p6',    'https://h.uguu.se/pjthuMEJ.jpg'),
    ('03_p7',    'https://h.uguu.se/JbkpyFVj.jpg'),
    ('04_p8',    'https://h.uguu.se/eteMvcMJ.jpg'),
    ('05_p9',    'https://h.uguu.se/EEDLBBLr.jpg'),
    ('06_p10',   'https://n.uguu.se/jQLDhivW.jpg'),
    ('07_cta',   'https://h.uguu.se/ypwyYoQh.jpg'),
]

# Create items via proxy
lg('--- creating items ---')
item_ids = []
for name, u in slides_urls:
    body = {'is_carousel_item': 'true', 'image_url': u}
    r = c.tools.proxy(
        endpoint=f'/{REAL_ID}/media',
        method='POST',
        body=body,
        connected_account_id=CA_ID,
    )
    lg(f'  {name}: status={r.status} data={r.data}')
    item_ids.append(str(r.data['id']))

# Wait for items
time.sleep(15)

# Verify items
lg('--- verify items ---')
for cid in item_ids:
    r = c.tools.proxy(
        endpoint=f'/{cid}?fields=status_code,status',
        method='GET',
        connected_account_id=CA_ID,
    )
    lg(f'  {cid}: {r.data}')

# Parent
lg('--- parent carousel ---')
CAPTION = """The Five Rules of Calm Command.

5 principles every leader should carry into this week.

Save this. Share with your team.

Full 30-principle playbook — link in bio. $19.

#leadership #manager #career #leadershipdevelopment #ceomindset #arabmanager"""

r = c.tools.proxy(
    endpoint=f'/{REAL_ID}/media',
    method='POST',
    body={
        'media_type': 'CAROUSEL',
        'image_url': slides_urls[0][1],
        'children': ','.join(item_ids),
        'caption': CAPTION,
    },
    connected_account_id=CA_ID,
)
lg(f'  status={r.status} data={r.data}')
parent_id = r.data.get('id') if r.data else None
if not parent_id:
    lg('PARENT FAILED'); LOG.close(); sys.exit(1)

time.sleep(3)
lg('--- publish ---')
r = c.tools.proxy(
    endpoint=f'/{REAL_ID}/media_publish',
    method='POST',
    body={'creation_id': parent_id},
    connected_account_id=CA_ID,
)
lg(f'  publish: status={r.status} data={r.data}')

if r.data and r.data.get('id'):
    media_id = r.data['id']
    time.sleep(2)
    r = c.tools.proxy(
        endpoint=f'/{media_id}?fields=id,permalink,media_type,timestamp',
        method='GET',
        connected_account_id=CA_ID,
    )
    lg(f'  FINAL: {r.data}')
LOG.close()
lg('DONE')

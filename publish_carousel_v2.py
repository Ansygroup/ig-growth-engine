"""Publish carousel with proper delays and retries. CA is correct."""
import os, sys, time, json, subprocess, urllib.request
sys.path.insert(0, r'C:\Users\ansy0\ig-growth-engine')

LOG = open(r'C:\Users\ansy0\ig-growth-engine\publish_trace.log', 'w', encoding='utf-8')
def lg(m):
    print(m, flush=True)
    LOG.write(m + '\n'); LOG.flush()

for line in open(os.path.expanduser('~/.env'), encoding='utf-8'):
    line = line.strip()
    if line and '=' in line and not line.startswith('#'):
        k, v = line.split('=', 1)
        os.environ[k.strip()] = v.strip().strip('"\'')

from composio import Composio
from PIL import Image

API_KEY = os.environ.get('COMPOSIO_API_KEY', '')
UID = 'pg-test-92b5555b-8c3b-4c3a-8876-15f0a6b4eddc'
CA_ID = 'ca_d461BvmxN65-'   # verified correct account
TV = '20260708_00'
IG_USER = '17841408299412233'

c = Composio()

# Load existing slides (already designed)
SLIDES_DIR = r'C:\Users\ansy0\carousel_out'
slides = sorted([
    os.path.join(SLIDES_DIR, f) for f in os.listdir(SLIDES_DIR)
    if f.startswith('carousel_20260803') and f.endswith('.jpg') and '_preview' not in f
])
lg(f'found {len(slides)} slides')
for s in slides: lg(f'  {os.path.basename(s)}')

# Read caption
import importlib.util
spec = importlib.util.spec_from_file_location('pc', r'C:\Users\ansy0\ig-growth-engine\publish_carousel.py')
# Don't import (would re-generate). Just get CAPTION text:
CAPTION = """The Five Rules of Calm Command.

5 principles every leader should carry into this week.

Save this. Share it with your team.

Full 30-principle playbook — link in bio. $19.

#leadership #manager #career #leadershipdevelopment #ceomindset #كاريزما_قيادية"""

# Upload slides
lg('--- uploading slides ---')
urls = []
for path in slides:
    with open(path, 'rb') as f:
        data = f.read()
    req = urllib.request.Request('https://uguu.se/upload.php', data=None, method='POST')
    boundary = '----py' + os.urandom(8).hex()
    body = b''
    body += f'--{boundary}\r\n'.encode()
    body += f'Content-Disposition: form-data; name="files[]"; filename="{os.path.basename(path)}"\r\n'.encode()
    body += b'Content-Type: image/jpeg\r\n\r\n'
    body += data + b'\r\n'
    body += f'--{boundary}--\r\n'.encode()
    req = urllib.request.Request(
        'https://uguu.se/upload.php',
        data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
        method='POST'
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.loads(r.read().decode('utf-8'))
    url = resp['files'][0]['url']
    urls.append(url)
    lg(f'  {os.path.basename(path)} -> {url}')

# Create 7 item containers
lg('--- creating 7 item containers ---')
ids = []
for i, u in enumerate(urls, 1):
    r = c.tools.execute(
        slug='INSTAGRAM_CREATE_MEDIA_CONTAINER',
        user_id=UID,
        connected_account_id=CA_ID,
        version=TV,
        arguments={
            'ig_user_id': IG_USER,
            'is_carousel_item': True,
            'image_url': u,
        }
    )
    data = r.get('data') if isinstance(r, dict) else getattr(r, 'data', r)
    cid = data.get('id') if isinstance(data, dict) else None
    lg(f'  item {i}: {cid}')
    if not cid:
        lg(f'  FULL: {json.dumps(data, default=str)[:400]}')
        raise RuntimeError('item failed')
    ids.append(str(cid))

# Wait for items to be ready
lg('waiting 15s for items to be ready...')
time.sleep(15)

# Verify each via GET_POST_STATUS
lg('--- verifying items ---')
for cid in ids:
    r = c.tools.execute(
        slug='INSTAGRAM_GET_POST_STATUS',
        user_id=UID,
        connected_account_id=CA_ID,
        version=TV,
        arguments={'creation_id': cid}
    )
    data = r.get('data') if isinstance(r, dict) else getattr(r, 'data', r)
    lg(f'  {cid}: {json.dumps(data, default=str)[:200]}')

# Parent — children as Python list (Composio should JSON-encode)
lg('--- parent: children as list ---')
parent_args = {
    'ig_user_id': IG_USER,
    'media_type': 'CAROUSEL',
    'image_url': urls[0],
    'children': ids,
    'caption': CAPTION,
}
try:
    r = c.tools.execute(
        slug='INSTAGRAM_CREATE_MEDIA_CONTAINER',
        user_id=UID,
        connected_account_id=CA_ID,
        version=TV,
        arguments=parent_args,
    )
    data = r.get('data') if isinstance(r, dict) else getattr(r, 'data', r)
    lg('  RESULT: ' + json.dumps(data, default=str)[:500])
    pid = data.get('id') if isinstance(data, dict) else None
except Exception as e:
    lg('  ERR: ' + str(e)[:500])
    pid = None

if not pid:
    # Variant B: children as comma-joined string
    lg('--- parent variant B: children as comma-string ---')
    parent_args['children'] = ','.join(ids)
    try:
        r = c.tools.execute(
            slug='INSTAGRAM_CREATE_MEDIA_CONTAINER',
            user_id=UID,
            connected_account_id=CA_ID,
            version=TV,
            arguments=parent_args,
        )
        data = r.get('data') if isinstance(r, dict) else getattr(r, 'data', r)
        lg('  RESULT: ' + json.dumps(data, default=str)[:500])
        pid = data.get('id') if isinstance(data, dict) else None
    except Exception as e:
        lg('  ERR: ' + str(e)[:500])

if not pid:
    lg('BOTH variant A and B failed')
    LOG.close()
    sys.exit(1)

# Publish
lg(f'--- publishing parent id={pid} ---')
time.sleep(5)
r = c.tools.execute(
    slug='INSTAGRAM_CREATE_POST',
    user_id=UID,
    connected_account_id=CA_ID,
    version=TV,
    arguments={'ig_user_id': IG_USER, 'creation_id': pid}
)
data = r.get('data') if isinstance(r, dict) else getattr(r, 'data', r)
lg('  PUBLISH: ' + json.dumps(data, default=str)[:500])

LOG.close()
lg('DONE')

import sys, os, json, urllib.request
LOG = open(r'C:\Users\ansy0\ig-growth-engine\reupload.log', 'w', encoding='utf-8')
def lg(m):
    print(m, flush=True); LOG.write(m+'\n'); LOG.flush()
# Reupload the failing slides to uguu
to_upload = {
    '02_p6':    r'C:\Users\ansy0\carousel_out\carousel_20260803_02_p6.jpg',
    '06_p10':   r'C:\Users\ansy0\carousel_out\carousel_20260803_06_p10.jpg',
}
for name, path in to_upload.items():
    with open(path, 'rb') as f:
        data = f.read()
    boundary = '----py' + os.urandom(8).hex()
    body = b''
    body += f'--{boundary}\r\n'.encode()
    body += f'Content-Disposition: form-data; name="files[]"; filename="{os.path.basename(path)}"\r\n'.encode()
    body += b'Content-Type: image/jpeg\r\n\r\n'
    body += data + b'\r\n'
    body += f'--{boundary}--\r\n'.encode()
    req = urllib.request.Request(
        'https://uguu.se/upload.php', data=body,
        headers={'Content-Type': f'multipart/form-data; boundary={boundary}'},
        method='POST')
    with urllib.request.urlopen(req, timeout=60) as r:
        resp = json.loads(r.read().decode('utf-8'))
    lg(f'{name}: {resp["files"][0]["url"]}')
LOG.close()

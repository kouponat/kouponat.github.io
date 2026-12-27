import subprocess, re

def show(path, rev='531c8017^'):
    return subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, text=True).stdout

for f in ['contact.html', 'en/contact.html']:
    old = show(f)
    m = re.search(r'<div class="contact-grid">.*?</div>', old, re.S)
    if not m:
        print(f, 'no grid in old version'); continue
    block = m.group(0)
    s = open(f, encoding='utf-8').read()
    cur = re.search(r'<div class="contact-grid">.*?</div>', s, re.S)
    if not cur:
        print(f, 'no grid now'); continue
    s = s[:cur.start()] + block + s[cur.end():]
    open(f, 'w', encoding='utf-8').write(s)
    print(f, 'grid restored | cards:', block.count('contact-card'), '| instagram:', 'instagram.com' in block, '| tiktok:', 'tiktok.com' in block)

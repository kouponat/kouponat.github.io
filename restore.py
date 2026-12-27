import subprocess, re, glob

def show(path, rev='531c8017^'):
    return subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, text=True).stdout

old_index = show('index.html')
TIK = re.search(r'<a class="soc" href="https://www\.tiktok\.com[^>]*>.*?</a>', old_index, re.S).group(0)
INS = re.search(r'<a class="soc" href="https://www\.instagram\.com[^>]*>.*?</a>', old_index, re.S).group(0)
YT = re.search(r'<a class="soc" href="https://www\.youtube\.com[^>]*>.*?</a>', old_index, re.S).group(0)
print('snippets ok', len(TIK), len(INS), len(YT))

files = [f for f in glob.glob('*.html') + glob.glob('en/*.html') + glob.glob('articles/*.html')
         + glob.glob('en/articles/*.html') + glob.glob('offers/*.html') + glob.glob('en/offers/*.html')]
n_soc = n_same = 0
for f in files:
    s = open(f, encoding='utf-8').read()
    o = s
    # 1) footer: put tiktok + instagram right after youtube
    yt = re.search(r'<a class="soc" href="https://www\.youtube\.com[^>]*>.*?</a>', s, re.S)
    if yt and 'tiktok.com' not in s:
        s = s[:yt.end()] + TIK + INS + s[yt.end():]
        n_soc += 1
    # 2) sameAs
    if '"sameAs": ["https://www.youtube.com/@couponatalkhaleej"]' in s:
        s = s.replace('"sameAs": ["https://www.youtube.com/@couponatalkhaleej"]',
                      '"sameAs": ["https://www.tiktok.com/@lqatat_khasm", "https://www.instagram.com/couponatalkhaleej", "https://www.youtube.com/@couponatalkhaleej"]')
        n_same += 1
    if s != o:
        open(f, 'w', encoding='utf-8').write(s)
print('footer restored in', n_soc, '| sameAs restored in', n_same)

# 3) contact cards + sentences, restored from the pre-removal commit
for f in ['contact.html', 'en/contact.html']:
    old = show(f)
    cur = open(f, encoding='utf-8').read()
    cards = re.findall(r'\s*<a class="contact-card" href="https://(?:www\.)?(?:instagram\.com|tiktok\.com)[^"]*".*?</a>', old, re.S)
    if cards and 'contact-card' in cur and 'instagram.com' not in cur:
        i = cur.find('<div class="contact-grid">')
        j = cur.find('</div>', i)
        cur = cur[:j] + ''.join(cards) + '\n  ' + cur[j:]
        open(f, 'w', encoding='utf-8').write(cur)
        print(f, 'cards restored:', len(cards))

for f, old_s, new_s in [
 ('en/contact.html', 'message us on YouTube.', 'message us on Instagram or TikTok.'),
 ('en/about.html', 'the discount codes we publish on YouTube,', 'the discount codes we publish on TikTok and Instagram,'),
 ('en/privacy.html', 'If you message us on YouTube,', 'If you message us on Instagram or TikTok,'),
]:
    s = open(f, encoding='utf-8').read()
    if old_s in s:
        s = s.replace(old_s, new_s)
        open(f, 'w', encoding='utf-8').write(s)
        print(f, 'sentence restored')

left = [f for f in files if 'snapchat' in open(f, encoding='utf-8').read().lower()]
print('snapchat files:', len(left))

import re, glob, html, collections, subprocess

hrefs = collections.defaultdict(set)
for f in glob.glob('**/*.html', recursive=True):
    if f.startswith(('node_modules', '.git', 'scripts')):
        continue
    s = open(f, encoding='utf-8').read()
    for h in re.findall(r'href="([^"]+)"', s):
        h = html.unescape(h)
        if 'linkaraby.com/scripts' in h:
            hrefs[h].add(f)

for h, fs in sorted(hrefs.items(), key=lambda kv: -len(kv[1])):
    out = subprocess.run(['curl', '-s', '-o', '/dev/null', '-w', '%{http_code} %{url_effective}',
                          '-L', '--max-time', '20', '-A', 'Mozilla/5.0', h],
                         capture_output=True, text=True).stdout
    print('%2d pages | %s | bid=%s' % (len(fs), out, h.split('a_bid=')[-1]))
    if 'nazih' in out:
        print('   PAGES:', sorted(fs))

import subprocess, re, json

# extract the pre-removal versions of the four affected page types from 531c8017^
def show(path, rev='531c8017^'):
    return subprocess.run(['git', 'show', f'{rev}:{path}'], capture_output=True, text=True).stdout

old_index = show('index.html')
# footer anchors
m_tik = re.search(r'<a class="soc" href="https://www\.tiktok\.com[^>]*>.*?</a>', old_index, re.S)
m_ins = re.search(r'<a class="soc" href="https://www\.instagram\.com[^>]*>.*?</a>', old_index, re.S)
print('TIK found:', bool(m_tik), '| INS found:', bool(m_ins))
if m_tik:
    print(m_tik.group(0)[:160])
if m_ins:
    print(m_ins.group(0)[:160])
m_same = re.search(r'"sameAs": \[[^\]]*\]', old_index)
print('sameAs:', m_same.group(0)[:300] if m_same else None)

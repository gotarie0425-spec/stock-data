"""grp_q.json の「会社と相手」の組が、公開の情報で一緒に出てくるかを調べる。 python check_grp.py I N → data/gq{I}.json"""
import json, re, sys, time, requests, urllib.parse, xml.etree.ElementTree as ET, unicodedata, os
I, N = int(sys.argv[1]), int(sys.argv[2]); os.makedirs('data', exist_ok=True)
WH = {'User-Agent': 'stock-data/1.0 (https://github.com/gotarie0425-spec/stock-data)'}
UA = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)', 'Accept-Language': 'ja'}
nk = lambda s: re.sub(r'[\s・･]', '', unicodedata.normalize('NFKC', s)).lower().replace('髙', '高')
has = lambda al, t: any(nk(a) and nk(a) in t for a in al.split('|'))
C = {}
def wiki(t):
    if t in C: return C[t]
    x = ''
    for k in range(3):
        try:
            r = requests.get('https://ja.wikipedia.org/w/api.php', params=dict(action='query', prop='revisions', rvprop='content', rvslots='main', redirects=1, titles=t, format='json', formatversion=2), headers=WH, timeout=40)
            p = r.json()['query']['pages'][0]; x = p['revisions'][0]['slots']['main']['content'] if 'revisions' in p else ''; break
        except Exception as e: time.sleep(5 * (k + 1))
    time.sleep(.3); C[t] = nk(x); return C[t]
def news(q):
    for k in range(4):
        try:
            r = requests.get('https://news.google.com/rss/search?q=' + urllib.parse.quote(q) + '&hl=ja&gl=JP&ceid=JP:ja', headers=UA, timeout=30)
            if r.status_code == 200: return [(i.findtext('title') or '', (i.findtext('pubDate') or '')[5:16]) for i in ET.fromstring(r.content).iter('item')]
        except Exception as e: print(repr(e)[:100], flush=True)
        time.sleep(20 * (k + 1))
    return None
Q = json.load(open('grp_q.json', encoding='utf-8')); out = []
for n, q in enumerate(Q):
    if n % N != I: continue
    a, b, r = q['a'], q['b'], {}
    r['w'] = int(has(b, wiki(q['t'])))
    if q['k'] == 'g' and not r['w']:
        r['s'] = int(has(a, wiki(re.sub(r'[（(].*?[）)]', '', q['m']).strip())))
    if q['k'] == 'p' or not (r['w'] or r.get('s')):
        L = news('"%s" "%s"' % (a.split('|')[0], b.split('|')[0])); time.sleep(1.6)
        r['e'] = L is None; r['n'] = 0; r['h'] = []
        for t, d in (L or []):
            u = nk(re.sub(r' - [^-]+$', '', t))
            if has(a, u) and has(b, u):
                r['n'] += 1
                if len(r['h']) < 3: r['h'].append(t[:90] + '｜' + d)
    out.append([q['k'], q['c'], q['m'], r])
    if n % 60 == I: print(n, len(out), flush=True)
json.dump(out, open('data/gq%d.json' % I, 'w', encoding='utf-8'), ensure_ascii=False)

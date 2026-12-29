"""会社ページ（ウィキペディア日本語版。CC BY-SA）から、グループ会社・取引先に関する部分だけを取り出す。 data/grp.json"""
import json, re, time, requests, sys
WH = {'User-Agent': 'stock-data/1.0 (https://github.com/gotarie0425-spec/stock-data)'}
T = json.load(open(sys.argv[1], encoding='utf-8')); out = {}
def get(t):
    for k in range(4):
        try:
            r = requests.get('https://ja.wikipedia.org/w/api.php', params=dict(action='parse', page=t, prop='wikitext|revid', redirects=1, format='json', formatversion=2), headers=WH, timeout=40)
            if r.status_code == 200: return r.json().get('parse')
        except Exception as e: print(t, repr(e)[:100], flush=True)
        time.sleep(6 * (k + 1))
INF = r'主要子会社|主要株主|関係する人物|主要部門|所有者|主要取引先|取引先|親会社'
SEC = r'グループ|関連会社|関係会社|関連企業|子会社|取引先|顧客|傘下|納入|関連団体|提携|供給'
for c, t in T.items():
    p = get(t); time.sleep(.5)
    if not p: print('none', c, t); continue
    w = p['wikitext']; w = re.sub(r'<ref[^>/]*/>|<ref[^>]*>.*?</ref>|<!--.*?-->', '', w, flags=re.S)
    inf = {m[1]: m[2].strip()[:3000] for m in re.finditer(r'\n\s*\|\s*(' + INF + r')\s*=(.*?)(?=\n\s*\||\n\}\})', w, re.S) if m[2].strip()}
    H = [(m.start(), m.end(), len(m[1]), m[2].strip()) for m in re.finditer(r'^(={2,5})\s*(.+?)\s*\1\s*$', w, re.M)]; S = []
    skip = -1
    for i, (a, b, l, h) in enumerate(H):
        if a < skip: continue
        if re.search(SEC, h) and not re.search(r'スポンサー|番組|CM|提供|脚注|不祥事|事件|テレビ', h):
            e = next((x[0] for x in H[i + 1:] if x[2] <= l), len(w)); skip = e; S.append([h, w[b:e].strip()[:16000]])
    out[c] = {'t': p['title'], 'r': p.get('revid'), 'i': inf, 's': S}
json.dump(out, open('data/grp.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=0)
print(len(out), sum(1 for x in out.values() if x['s'] or x['i'].get('主要子会社')))

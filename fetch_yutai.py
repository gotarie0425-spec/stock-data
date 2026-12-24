"""株主優待の有無・権利付き最終日・種類を Yahoo!ファイナンスから集める（事実の項目だけ。優待の説明文は写さない）。"""
import sys, json, re, time, glob, os
from bs4 import BeautifulSoup
import fetch_comp as F
def one(c):
    t = F.page(f'https://finance.yahoo.co.jp/quote/{c}.T/incentive')
    if not t: return None
    b = BeautifulSoup(t, 'lxml'); g = {}
    for th in b.find_all(['th', 'dt']):
        k = th.get_text(strip=True); v = th.find_next_sibling(['td', 'dd'])
        if v and k in ('権利付き最終日', '優待の種類', '優待発生株数', '単元株数'): g[k] = v.get_text(' ', strip=True)
    txt = b.get_text(' ', strip=True)
    if '優待の種類' in g or '権利付き最終日' in g:
        d = ['%s-%02d-%02d' % (a, int(m), int(x)) for a, m, x in re.findall(r'(\d{4})年(\d+)月(\d+)日', g.get('権利付き最終日', ''))]
        return {'has': True, 'd': d, 'k': re.sub(r'\s*、\s*|\s+', '、', g.get('優待の種類', ''))[:60]}
    no = re.search(r'優待(情報)?(は|の設定は|を実施して)[^。]{0,20}(ありません|いません)', txt)
    return {'has': False} if no else {'has': None, 'n': len(txt)}
if sys.argv[1] == 'merge':
    o = {}
    for f in glob.glob('part/y*.json'): o.update(json.load(open(f)))
    old = json.load(open('data/yutai.json'))['s'] if os.path.exists('data/yutai.json') else {}
    o = {**old, **{c: v for c, v in o.items() if v.get('has') is not None}}
    json.dump({'at': F.now(), 's': o}, open('data/yutai.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('merge', len(o), sum(1 for v in o.values() if v['has']))
else:
    i, n = int(sys.argv[1]), int(sys.argv[2]); L = [c for c, v in json.load(open('list.json'))['s'].items() if v['m'] == 'JP']
    L = sorted(set(L) | {x.strip() for x in open('codes.txt') if x.strip()})[i::n]
    P = json.load(open('data/yutai.json'))['s'] if os.path.exists('data/yutai.json') else {}   # 前回取れなかった会社から先に
    L = [c for c in L if c not in P] + ([] if os.environ.get('MISS') == '1' else [c for c in L if c in P])
    if os.environ.get('LIM'): L = ['8267', '6501', '7203', '8035', '4661', '9984', '2413', '285A'][i::n]
    o = {}; os.makedirs('part', exist_ok=True); t0 = time.time()
    for j, c in enumerate(L):
        r = one(c)
        if r: o[c] = r
        if j < 8 or j % 50 == 0: print(j, '/', len(L), c, r, flush=True)
        time.sleep(1.2)
        if time.time() - t0 > 2700: break
    json.dump(o, open(f'part/y{i}.json', 'w'), ensure_ascii=False); print('done', len(o), '/', len(L), 'unknown', sum(1 for v in o.values() if v['has'] is None))

"""各社の企業プロフィール（特色・所在地・代表者・設立・従業員数・事業の分類など）を Yahoo!ファイナンスの企業情報ページから取り、data/prof.json に保存する（Claude不要）。"""
import requests, re, json, time, os, datetime, sys
from bs4 import BeautifulSoup
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36', 'Accept-Language': 'ja'}
codes = [c.strip() for c in open('codes.txt') if c.strip()][:int(os.environ.get('LIMIT', '9999'))]
def get(u):
    for i in range(4):
        try:
            r = requests.get(u, headers=H, timeout=15)
            if r.status_code == 200: return r.text
            print('status', u, r.status_code, flush=True)
        except Exception as e: print('exc', u, repr(e)[:120], flush=True)
        time.sleep(15 * (i + 1))
    return None
out = {'at': datetime.date.today().isoformat(), 's': {}, 'errs': []}
if os.path.exists('data/prof.json'):
    try: out['s'] = json.load(open('data/prof.json')).get('s', {})
    except Exception: pass
for n, c in enumerate(codes):
    t = get(f'https://finance.yahoo.co.jp/quote/{c}.T/profile')
    time.sleep(1.3)
    if not t:
        out['errs'].append(c); continue
    soup = BeautifulSoup(t, 'html.parser'); d = {}
    for tr in soup.find_all('tr'):
        th, td = tr.find('th'), tr.find('td')
        if th and td:
            k = th.get_text(strip=True); v = td.get_text(' ', strip=True)
            if k and v and v != '---': d[k] = v[:600]
    if d: out['s'][c] = d
    else: out['errs'].append(c)
    if n % 25 == 0: print(n, len(out['s']), flush=True)
os.makedirs('data', exist_ok=True)
json.dump(out, open('data/prof.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print('done', len(out['s']), len(out['errs']))
if len(out['s']) < min(150, len(codes)): sys.exit(1)

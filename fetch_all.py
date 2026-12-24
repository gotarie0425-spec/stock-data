# 全上場企業(JPX一覧の内国株式)の直近20営業日の終値・出来高を data/all.json に出す
import json, io, sys, time, urllib.request
import pandas as pd, yfinance as yf
import re
PAGE = 'https://www.jpx.co.jp/markets/statistics-equities/misc/01.html'
H = {'User-Agent': 'Mozilla/5.0'}
html = urllib.request.urlopen(urllib.request.Request(PAGE, headers=H), timeout=60).read().decode('utf-8', 'ignore')
m = re.search(r'href="([^"]*data_j\.xls[x]?)"', html)
if not m:
    print('link not found'); sys.exit(1)
URL = urllib.request.urljoin(PAGE, m.group(1))
print('url', URL, file=sys.stderr)
raw = urllib.request.urlopen(urllib.request.Request(URL, headers=H), timeout=60).read()
df = pd.read_excel(io.BytesIO(raw))
col = [c for c in df.columns if '区分' in str(c) and '市場' in str(c)][0]
df = df[df[col].astype(str).str.contains('内国株式')]
codes = [str(x).strip() for x in df['コード']]
codes = [c for c in codes if len(c) == 4]
print('codes', len(codes), file=sys.stderr)
out = {}
for i in range(0, len(codes), 250):
    ch = codes[i:i + 250]
    try:
        d = yf.download([c + '.T' for c in ch], period='1mo', interval='1d', auto_adjust=False,
                        progress=False, group_by='ticker', threads=True)
    except Exception as e:
        print('chunk err', i, e, file=sys.stderr)
        continue
    for c in ch:
        try:
            t = d[c + '.T'].dropna(subset=['Close'])
            # 上場廃止・株式併合のあとに、けた違いの値が混ざることがある。前日の20倍を超えた所から後ろは捨てる
            x = [float(v) for v in t['Close']]
            k = next((i for i in range(1, len(x)) if x[i] / x[i - 1] > 20), None)
            if k: t = t.iloc[:k]; print('異常値を除外', c, x[k])
            if len(t) < 5:
                continue
            t = t.tail(20)
            out[c] = {'d': [f'{x.month}/{x.day}' for x in t.index],
                      'c': [round(float(v), 1) for v in t['Close']],
                      'v': [int(v) if v == v else 0 for v in t['Volume']]}
        except Exception:
            pass
    time.sleep(1)
if len(out) < 1500:
    print('too few', len(out))
    sys.exit(1)
json.dump({'at': time.strftime('%Y-%m-%dT%H:%MZ', time.gmtime()), 'n': len(out), 's': out},
          open('data/all.json', 'w'), ensure_ascii=False, separators=(',', ':'))
print('ok', len(out))

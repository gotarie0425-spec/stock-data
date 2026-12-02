"""米国株29銘柄の直近約1か月の終値・出来高を data/us.json に保存（Claudeの使用量はかからない）。"""
import json, os, sys, datetime as dt
import yfinance as yf
codes = open('us.txt').read().split()
df = yf.download(codes, period='2mo', interval='1d', auto_adjust=False, group_by='ticker', progress=False, threads=True)
out = {'at': dt.datetime.utcnow().isoformat() + 'Z', 's': {}, 'errs': []}
for c in codes:
    try:
        s = df[c].dropna(subset=['Close']).tail(25)
        if s.empty: raise ValueError('no data')
        out['s'][c] = {'d': [i.strftime('%Y-%m-%d') for i in s.index],
                       'c': [round(float(v), 2) for v in s['Close']],
                       'v': [int(v) for v in s['Volume']]}
    except Exception as e:
        out['errs'].append(c + ': ' + str(e)[:80])
os.makedirs('data', exist_ok=True)
json.dump(out, open('data/us.json', 'w'), ensure_ascii=False)
print('ok', len(out['s']), out['errs'])
if len(out['s']) < 25: sys.exit(1)

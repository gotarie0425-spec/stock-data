"""株価を取得して data/prices.json に保存する（Claudeの使用量はかからない）。
codes.txt に1行1銘柄（日本株は4けたのコード）。"""
import json, sys, datetime as dt
import yfinance as yf

codes = [c.strip() for c in open('codes.txt', encoding='utf-8') if c.strip()]
tickers = [c + '.T' for c in codes] + ['USDJPY=X', '^N225']
import traceback
out = {'fetchedAt': dt.datetime.utcnow().isoformat() + 'Z', 'source': 'yfinance', 'stocks': {}, 'errors': []}
try:
    df = yf.download(tickers, period='10d', interval='1d', auto_adjust=False,
                     group_by='ticker', progress=False, threads=True)
except Exception:
    df = None
    out['errors'].append('download: ' + traceback.format_exc()[-600:])
for t in tickers:
    try:
        s = df[t].dropna(subset=['Close'])
        if s.empty:
            raise ValueError('no data')
        key = t[:-2] if t.endswith('.T') else t
        out['stocks'][key] = {
            'd': [i.strftime('%Y-%m-%d') for i in s.index],
            'c': [round(float(v), 4) for v in s['Close']],
            'v': [int(v) for v in s['Volume']],
        }
    except Exception as e:
        out['errors'].append(t + ': ' + str(e))
import os; os.makedirs('data', exist_ok=True)
json.dump(out, open('data/prices.json', 'w', encoding='utf-8'), ensure_ascii=False)
print('ok', len(out['stocks']), 'errors', len(out['errors']))
for e in out['errors'][:10]:
    print(e)
if not out['stocks']:
    sys.exit(1)

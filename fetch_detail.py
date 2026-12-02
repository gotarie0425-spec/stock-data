"""各社の詳細チャート用データ（日足60本の始値・高値・安値・終値・出来高、週足・月足）を data/detail.json に保存（Claude不要）。"""
import json, datetime as dt, sys
import yfinance as yf
names = json.load(open('data/names.json', encoding='utf-8'))
codes = sorted(set(names) | set(open('codes.txt').read().split()))
df = yf.download([c + '.T' for c in codes], period='3y', interval='1d', auto_adjust=False, group_by='ticker', progress=False, threads=True)
out = {'at': dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'), 's': {}, 'errs': []}
def r(v): return round(float(v), 1)
for c in codes:
    try:
        d = df[c + '.T'].dropna(subset=['Close'])
        t = d.tail(60)
        w = d['Close'].resample('W').last().dropna().tail(156)
        m = d['Close'].resample('ME').last().dropna().tail(60)
        out['s'][c] = {'d': [i.strftime('%Y-%m-%d') for i in t.index], 'o': [r(v) for v in t['Open']], 'h': [r(v) for v in t['High']],
                       'l': [r(v) for v in t['Low']], 'c': [r(v) for v in t['Close']], 'v': [int(v) for v in t['Volume']],
                       'wd': [i.strftime('%Y-%m-%d') for i in w.index], 'w': [r(v) for v in w],
                       'md': [i.strftime('%Y-%m') for i in m.index], 'm': [r(v) for v in m]}
    except Exception as e:
        out['errs'].append(c)
json.dump(out, open('data/detail.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(out['s']), len(out['errs']))
if len(out['s']) < 150: sys.exit(1)

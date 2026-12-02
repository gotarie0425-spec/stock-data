"""日経225など全銘柄の現在値（約20分遅れ）を stocks.json に保存。5分足の最新値と、前の取引日の終値から前日比を出す。"""
import json, datetime as dt, traceback
import yfinance as yf
names = json.load(open('data/names.json', encoding='utf-8'))
codes = sorted(set(names) | set(open('codes.txt').read().split()))
tk = [c + '.T' for c in codes]
out = {'at': dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'), 's': {}, 'errors': []}
df = yf.download(tk, period='5d', interval='5m', auto_adjust=False, group_by='ticker', progress=False, threads=True)
for c in codes:
    try:
        d = df[c + '.T'].dropna(subset=['Close'])
        days = sorted(set(i.date() for i in d.index))
        last = d[[i.date() == days[-1] for i in d.index]]
        prev = d[[i.date() == days[-2] for i in d.index]] if len(days) > 1 else None
        out['s'][c] = [round(float(last['Close'].iloc[-1]), 1),
                       round(float(prev['Close'].iloc[-1]), 1) if prev is not None and len(prev) else None,
                       round(float(last['High'].max()), 1), round(float(last['Low'].min()), 1),
                       int(last['Volume'].sum()), last.index[-1].strftime('%m/%d %H:%M'),
                       [round(float(v), 1) for v in last['Close']],
                       [i.hour * 60 + i.minute for i in last.index]]
    except Exception:
        out['errors'].append(c)
out['names'] = names
json.dump(out, open('stocks.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
print(len(out['s']), len(out['errors']))

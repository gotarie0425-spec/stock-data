"""株価を取得して data/prices.json に保存する（Claudeの使用量はかからない）。
codes.txt に1行1銘柄（日本株は4けたのコード）。"""
import json, sys, datetime as dt
import yfinance as yf

codes = [c.strip() for c in open('codes.txt', encoding='utf-8') if c.strip()]
tickers = [c + '.T' for c in codes] + ['USDJPY=X', '^N225']
import traceback
out = {'fetchedAt': dt.datetime.utcnow().isoformat() + 'Z', 'source': 'yfinance', 'stocks': {}, 'errors': []}
try:
    df = yf.download(tickers, period='1mo', interval='1d', auto_adjust=False,
                     group_by='ticker', progress=False, threads=True)
except Exception:
    df = None
    out['errors'].append('download: ' + traceback.format_exc()[-600:])
for t in tickers:
    try:
        s = df[t].dropna(subset=['Close'])
        # 上場廃止・株式併合のあとに、けた違いの値が混ざることがある。前日の20倍を超えた所から後ろは捨てる
        x = [float(v) for v in s['Close']]
        k = next((i for i in range(1, len(x)) if x[i] / x[i - 1] > 20), None)
        if k: s = s.iloc[:k]; print('異常値を除外', t, x[k])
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

# 日経平均の長期（アプリ用の market/nk225 と同じ形）
try:
    n = yf.download('^N225', period='8mo', interval='1d', auto_adjust=False, progress=False)
    if hasattr(n.columns, 'levels') and n.columns.nlevels > 1:
        n.columns = n.columns.get_level_values(0)
    n = n.dropna(subset=['Close']).tail(130)
    ix = list(n.index)
    nk = {'asOf': '%d年%d月%d日' % (ix[-1].year, ix[-1].month, ix[-1].day),
          'c': [round(float(v), 2) for v in n['Close']],
          'd': ['%d/%d' % (i.month, i.day) for i in ix]}
    # 株式分割・併合（1か月分）。r=1株が何株になるか。アプリが持ち株と過去の株価を直すのに使う
    try:
        sp = []; us = open('us.txt').read().split()
        U = yf.download(us, period='1mo', interval='1d', auto_adjust=False, actions=True, group_by='ticker', progress=False)
        J = yf.download([c + '.T' for c in codes], period='1mo', interval='1d', auto_adjust=False, actions=True, group_by='ticker', progress=False)
        for df2, L in ((J, [c + '.T' for c in codes]), (U, us)):
            for t in L:
                try: q = df2[t]['Stock Splits'].dropna()
                except Exception: continue
                for i, r in q.items():
                    r = float(r)
                    if r > 0 and abs(r - 1) > .001:
                        sp.append({'code': t[:-2] if t.endswith('.T') else t, 'd': i.strftime('%Y-%m-%d'), 'r': round(r) if abs(r - round(r)) < .001 else round(r, 6)})
        nk['sp'] = sp; print('splits', sp)
    except Exception as e:
        print('splits skipped', e)
    if len(nk['c']) >= 100:
        json.dump(nk, open('data/nk225.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('nk225', len(nk['c']), nk['asOf'])
except Exception as e:
    print('nk225 skipped', e)

# 直近20営業日の終値（アプリの market/c20 にそのまま書ける形）
try:
    S = out['stocks']; D = S['7203']['d'][-20:]; md = lambda d: '%d/%d' % (int(d[5:7]), int(d[8:10])); o = {}
    for c, s in S.items():
        if len(c) == 4 and s['d'][-20:] == D:
            o[c] = [round(v, 1) if v >= 1000 else round(v, 2) for v in s['c'][-20:]]
    if len(o) >= 150 and len(D) == 20:
        json.dump({'at': out['fetchedAt'], 'd': [md(d) for d in D], 's': o}, open('data/c20.json', 'w', encoding='utf-8'), separators=(',', ':'))
        print('c20', len(o), D[-1])
except Exception as e:
    print('c20 skipped', e)

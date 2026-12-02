import json, datetime as dt, traceback
import pandas as pd, yfinance as yf
exec(open('fetch_live.py').read().split("out={")[0].split("import yfinance as yf")[1])  # SYMS
out={'at':dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),'errors':[]}
today=pd.Timestamp(dt.datetime.utcnow().date())
dd=pd.date_range(end=today,periods=93,freq='D')
wend=today-pd.Timedelta(days=(today.weekday()+1)%7)  # 直近の日曜
wd=pd.date_range(end=wend,periods=260,freq='W-SUN')
md=pd.date_range(end=today,periods=121,freq='ME')[-120:]
day=lambda ix:[int(x.value//86400000000000) for x in ix]
out['dd']=day(dd);out['wd']=day(wd);out['md']=day(md)
out['d']={};out['w']={};out['m']={}
df=yf.download([s[0] for s in SYMS],period='10y',interval='1d',auto_adjust=False,group_by='ticker',progress=False,threads=True)
def rnd(v):
    if v!=v: return None
    v=float(v)
    return round(v,0) if abs(v)>=1000 else round(v,2) if abs(v)>=10 else round(v,4) if abs(v)>=1 else round(v,5)
for yfs,key,name,grp,q in SYMS:
    try:
        s=df[yfs]['Close'].dropna(); s.index=pd.to_datetime(s.index).tz_localize(None).normalize()
        s=s[~s.index.duplicated(keep='last')]
        full=s.resample('D').last().ffill()
        pick=lambda ix:[rnd(full.reindex(ix,method='ffill').get(x)) if x>=full.index[0] else None for x in ix]
        out['d'][key]=pick(dd);out['w'][key]=pick(wd);out['m'][key]=pick(md)
    except Exception:
        out['errors'].append(key+': '+traceback.format_exc()[-150:])
# 仮想通貨は円で表示する（同じ日の米ドル/円をかける）
for _g in ('d','w','m'):
    _u=out[_g].get('USDJPY')
    if not _u: continue
    for yfs,key,name,grp,q in SYMS:
        if grp!='cr' or key not in out[_g]: continue
        out[_g][key]=[None if (a is None or b is None) else round(a*b,3) for a,b in zip(out[_g][key],_u)]
json.dump(out,open('hist.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(out['d']),len(out['errors']),len(json.dumps(out)))

# 日経平均の長期グラフ（アプリの market/nkl と同じ形）
try:
    n = yf.download('^N225', period='11y', interval='1d', auto_adjust=False, progress=False)
    if hasattr(n.columns, 'nlevels') and n.columns.nlevels > 1:
        n.columns = n.columns.get_level_values(0)
    n = n.dropna(subset=['Close'])
    n.index = pd.to_datetime(n.index).tz_localize(None).normalize()
    cl = n['Close'].astype(float)
    lab = lambda d: '%02d/%d/%d' % (d.year % 100, d.month, d.day)
    r1 = lambda v: round(float(v), 1)
    y1 = cl.tail(250)
    wk = cl.groupby([cl.index.isocalendar().year.values, cl.index.isocalendar().week.values])
    wlast = wk.last(); wfirst = pd.Series([g.index[0] for _, g in wk], index=wlast.index)
    wd = [(wfirst[k], wlast[k]) for k in wlast.index]
    mk = cl.groupby([cl.index.year, cl.index.month]); ml = mk.last()
    md2 = [('%02d/%d' % (k[0] % 100, k[1]), v) for k, v in ml.items()]
    nkl = {'asOf': cl.index[-1].strftime('%Y-%m-%d'),
           'y1': {'c': [r1(v) for v in y1], 'd': [lab(i) for i in y1.index]},
           'y3': {'c': [r1(v) for _, v in wd[-156:]], 'd': [lab(d) for d, _ in wd[-156:]]},
           'y5': {'c': [r1(v) for _, v in wd[-260:]], 'd': [lab(d) for d, _ in wd[-260:]]},
           'y10': {'c': [r1(v) for _, v in md2[-120:]], 'd': [d for d, _ in md2[-120:]]}}
    if len(nkl['y10']['c']) >= 100 and len(nkl['y5']['c']) >= 200:
        json.dump(nkl, open('nkl.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('nkl', nkl['asOf'], [len(nkl[k]['c']) for k in ('y1', 'y3', 'y5', 'y10')])
except Exception:
    print('nkl skipped', traceback.format_exc()[-300:])

# ローソク足（全日本株の直近20営業日）: アプリの market/oj1..oj3 にそのまま書ける形
try:
    codes = [c.strip() for c in open('codes.txt', encoding='utf-8') if c.strip()]
    df2 = yf.download([c + '.T' for c in codes], period='2mo', interval='1d', auto_adjust=False,
                      group_by='ticker', progress=False, threads=True)
    idx = df2.index.tz_localize(None) if getattr(df2.index, 'tz', None) is not None else df2.index
    cnt = {}
    for c in codes:
        try:
            s2 = df2[c + '.T']['Close'].dropna()
            for i in s2.index:
                cnt[i] = cnt.get(i, 0) + 1
        except Exception:
            pass
    good = [i for i in sorted(cnt) if cnt[i] >= len(codes) * 0.8][-20:]
    labs = ['%d/%d' % (i.month, i.day) for i in good]
    def r2(v):
        v = float(v)
        return None if v != v else (round(v, 1) if abs(v) >= 500 else round(v, 2))
    S = {}
    for c in codes:
        try:
            t = df2[c + '.T'].reindex(good)
            if t['Close'].isna().all():
                continue
            S[c] = {'o': [r2(v) for v in t['Open']], 'h': [r2(v) for v in t['High']], 'l': [r2(v) for v in t['Low']]}
        except Exception:
            pass
    ks = sorted(S)
    n3 = (len(ks) + 2) // 3
    for j in range(3):
        part = {k: S[k] for k in ks[j * n3:(j + 1) * n3]}
        json.dump({'d': labs, 'at': out['at'], 's': part}, open('oj%d.json' % (j + 1), 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
    print('ohlc', len(S), labs[0], labs[-1])
except Exception:
    print('ohlc skipped', traceback.format_exc()[-300:])

# 各銘柄の週足(52)・月足(36)の調整後終値 → stk.json
try:
    import pandas as _pd
    _codes = [l.strip() for l in open('codes.txt') if l.strip()]
    _s = {}
    for _i in range(0, len(_codes), 100):
        _ch = _codes[_i:_i + 100]
        _d = yf.download([c + '.T' for c in _ch], period='4y', interval='1d', auto_adjust=False,
                         progress=False, group_by='ticker', threads=True)
        for c in _ch:
            try:
                a = _d[c + '.T']['Adj Close'].dropna()
                if len(a) < 60: continue
                w = a.resample('W-FRI').last().dropna().tail(52)
                m = a.resample('ME').last().dropna().tail(36)
                f = lambda v: round(float(v), 2) if float(v) < 500 else int(round(float(v)))
                _s[c] = {'w': [f(v) for v in w], 'm': [f(v) for v in m]}
            except Exception:
                pass
    if len(_s) > 150:
        json.dump({'at': out['at'], 's': _s}, open('stk.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
        print('stk', len(_s))
except Exception as e:
    print('stk error', e)

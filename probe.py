import json, traceback, urllib.request, re, os, datetime as dt
out={'at':dt.datetime.utcnow().isoformat()+'Z'}
def get(u,t=30):
    return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)','Accept-Language':'ja'}),timeout=t).read()
def tryit(k,f):
    try: out[k]=f()
    except Exception: out[k]='ERR '+traceback.format_exc()[-300:]
# 1 JPX names
def jpx():
    import pandas as pd, io
    b=get('https://www.jpx.co.jp/markets/statistics-equities/misc/tvdivq0000001vg2-att/data_j.xls',60)
    df=pd.read_excel(io.BytesIO(b))
    m={str(r['コード']):r['銘柄名'] for _,r in df.iterrows()}
    codes=open('codes.txt').read().split()
    got={c:m.get(c) for c in codes}
    json.dump(got,open('data/names.json','w',encoding='utf-8'),ensure_ascii=False)
    return {'rows':len(df),'found':sum(1 for v in got.values() if v),'missing':[c for c,v in got.items() if not v][:20],'cols':list(df.columns)[:6],'sample':{c:got[c] for c in ['7203','285A','8035']}}
os.makedirs('data',exist_ok=True)
tryit('jpx',jpx)
# 2 weekly/monthly via yfinance
def wm():
    import yfinance as yf
    w=yf.download(['7203.T','^N225'],period='2y',interval='1wk',progress=False,auto_adjust=False,group_by='ticker')
    m=yf.download(['7203.T','^N225'],period='5y',interval='1mo',progress=False,auto_adjust=False,group_by='ticker')
    y=yf.download(['^N225'],period='max',interval='1mo',progress=False)
    return {'w7203':len(w['7203.T'].dropna()),'m7203':len(m['7203.T'].dropna()),'nk_max_m':len(y.dropna()),'nk_first':str(y.index[0])[:10]}
tryit('wm',wm)
# 3 OHLC daily (candles)
def ohlc():
    import yfinance as yf
    d=yf.download('7203.T',period='1mo',interval='1d',progress=False,auto_adjust=False)
    return {'cols':[str(c) for c in d.columns][:6],'rows':len(d)}
tryit('ohlc',ohlc)
# 4 Yahoo JP pages
for k,u in [('yj_perf','https://finance.yahoo.co.jp/quote/7203.T/performance'),('yj_profile','https://finance.yahoo.co.jp/quote/7203.T/profile'),('yj_hist','https://finance.yahoo.co.jp/quote/7203.T/history')]:
    def f(u=u):
        b=get(u).decode('utf-8','replace')
        return {'len':len(b),'has_table':'業績のテーブル' in b,'has_avg':'平均年収' in b,'hist_rows':b.count('<tr')}
    tryit(k,f)
# 5 NTA xlsx page
def nta():
    b=get('https://www.nta.go.jp/information/release/kokuzeicho/2025/minkan/index.htm').decode('utf-8','replace')
    return len(b)
tryit('nta',nta)
json.dump(out,open('data/probe.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)

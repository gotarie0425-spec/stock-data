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
json.dump(out,open('hist.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(out['d']),len(out['errors']),len(json.dumps(out)))

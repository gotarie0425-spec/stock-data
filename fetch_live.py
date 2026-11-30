import json, datetime as dt, traceback
import yfinance as yf
SYMS=[('USDJPY=X','USDJPY','米ドル/円'),('EURJPY=X','EURJPY','ユーロ/円'),('GBPJPY=X','GBPJPY','英ポンド/円'),('AUDJPY=X','AUDJPY','豪ドル/円'),('BTC-USD','BTC','ビットコイン'),('ETH-USD','ETH','イーサリアム')]
out={'at':dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),'s':{},'errors':[]}
try:
    df=yf.download([s[0] for s in SYMS],period='3d',interval='5m',auto_adjust=False,group_by='ticker',progress=False,threads=True)
except Exception:
    df=None; out['errors'].append(traceback.format_exc()[-300:])
for yfs,key,name in SYMS:
    try:
        d=df[yfs].dropna(subset=['Close'])
        t=[int(x.timestamp()//60) for x in d.index]
        r=lambda col:[round(float(v),4 if 'JPY' not in key and key not in('BTC','ETH') else 3) for v in d[col]]
        out['s'][key]={'n':name,'t0':t[0],'t':[x-t[0] for x in t],'o':r('Open'),'h':r('High'),'l':r('Low'),'c':r('Close')}
    except Exception:
        out['errors'].append(key+': '+traceback.format_exc()[-150:])
json.dump(out,open('live.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print({k:len(v['c']) for k,v in out['s'].items()},len(out['errors']))

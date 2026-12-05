import json, datetime as dt, traceback
import yfinance as yf
SYMS=[('NIY=F','NIY','日経平均先物（円建て）','ix','idx'),('1306.T','TOPIX','TOPIX（連動ETF 1306）','ix','idx'),('2516.T','GROWTH','グロース250（連動ETF 2516）','ix','idx'),('^DJI','DJI','NYダウ','ix','idx'),('^GSPC','SPX','S&P500','ix','idx'),('^IXIC','IXIC','ナスダック総合','ix','idx'),('^VIX','VIX','VIX（恐怖指数）','ix','idx'),('USDJPY=X','USDJPY','米ドル/円','fx','jpy'),('EURJPY=X','EURJPY','ユーロ/円','fx','jpy'),('GBPJPY=X','GBPJPY','英ポンド/円','fx','jpy'),('AUDJPY=X','AUDJPY','豪ドル/円','fx','jpy'),('CADJPY=X','CADJPY','カナダドル/円','fx','jpy'),('CHFJPY=X','CHFJPY','スイスフラン/円','fx','jpy'),('NZDJPY=X','NZDJPY','NZドル/円','fx','jpy'),('EURUSD=X','EURUSD','ユーロ/米ドル','fx','usd'),('GBPUSD=X','GBPUSD','英ポンド/米ドル','fx','usd'),('AUDUSD=X','AUDUSD','豪ドル/米ドル','fx','usd'),
('BTC-USD','BTC','ビットコイン','cr','usd'),('ETH-USD','ETH','イーサリアム','cr','usd'),('XRP-USD','XRP','リップル(XRP)','cr','usd'),('SOL-USD','SOL','ソラナ','cr','usd'),('BNB-USD','BNB','BNB','cr','usd'),('DOGE-USD','DOGE','ドージコイン','cr','usd'),('ADA-USD','ADA','カルダノ(ADA)','cr','usd'),('TRX-USD','TRX','トロン(TRX)','cr','usd'),('AVAX-USD','AVAX','アバランチ','cr','usd'),('LINK-USD','LINK','チェーンリンク','cr','usd'),('DOT-USD','DOT','ポルカドット','cr','usd'),('LTC-USD','LTC','ライトコイン','cr','usd'),('BCH-USD','BCH','ビットコインキャッシュ','cr','usd'),('XLM-USD','XLM','ステラルーメン','cr','usd'),('ATOM-USD','ATOM','コスモス(ATOM)','cr','usd')]
out={'at':dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),'s':{},'errors':[]}
try:
    df=yf.download([s[0] for s in SYMS],period='3d',interval='5m',auto_adjust=False,group_by='ticker',progress=False,threads=True)
except Exception:
    df=None; out['errors'].append(traceback.format_exc()[-300:])
for yfs,key,name,grp,q in SYMS:
    try:
        d=df[yfs].dropna(subset=['Close'])
        t=[int(x.timestamp()//60) for x in d.index]
        r=lambda col:[round(float(v),(3 if q=='jpy' else (5 if float(d['Close'].iloc[-1])<10 else 3))) for v in d[col]]
        out['s'][key]={'n':name,'g':grp,'q':q,'t0':t[0],'t':[x-t[0] for x in t],'o':r('Open'),'h':r('High'),'l':r('Low'),'c':r('Close')}
    except Exception:
        out['errors'].append(key+': '+traceback.format_exc()[-150:])
# 仮想通貨は円で表示する（ドル建ての値に、同じ時刻の米ドル/円をかける）
import bisect
_u=out['s'].get('USDJPY')
if _u:
    _ut=[_u['t0']+x for x in _u['t']]
    for _k,_v in out['s'].items():
        if _v['g']!='cr': continue
        _idx=[max(0,bisect.bisect_right(_ut,_v['t0']+x)-1) for x in _v['t']]
        for _col in ('o','h','l','c'):
            _v[_col]=[round(a*_u['c'][i],3) for a,i in zip(_v[_col],_idx)]
        _v['q']='jpy'
json.dump(out,open('live.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print({k:len(v['c']) for k,v in out['s'].items()},len(out['errors']))

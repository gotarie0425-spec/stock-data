import json, urllib.request, urllib.parse, xml.etree.ElementTree as ET, email.utils, datetime as dt, traceback
out={'at':dt.datetime.utcnow().isoformat()+'Z','g':{},'y':{},'errors':[]}
names={'7203':'トヨタ自動車','8035':'東京エレクトロン','6758':'ソニーグループ'}
for code,n in names.items():
    try:
        q=urllib.parse.quote(n+' when:7d')
        u='https://news.google.com/rss/search?q='+q+'&hl=ja&gl=JP&ceid=JP:ja'
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=30).read()
        items=[]
        for it in ET.fromstring(r).iter('item'):
            items.append({'t':it.findtext('title'),'l':it.findtext('link'),'d':it.findtext('pubDate'),'s':(it.find('source').text if it.find('source') is not None else '')})
        out['g'][code]=items[:6]
    except Exception: out['errors'].append('google '+code+': '+traceback.format_exc()[-300:])
try:
    import yfinance as yf
    out['y']['7203']=yf.Ticker('7203.T').news[:5]
except Exception: out['errors'].append('yf: '+traceback.format_exc()[-300:])
import os; os.makedirs('data',exist_ok=True)
json.dump(out,open('data/news_test.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)

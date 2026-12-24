import requests,json,re,yfinance as yf
from bs4 import BeautifulSoup
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36','Accept-Language':'ja'}
o={}
for u in ['https://finance.yahoo.co.jp/quote/7203.T/profile','https://finance.yahoo.co.jp/quote/7203.T','https://finance.yahoo.co.jp/quote/AAPL/profile','https://finance.yahoo.co.jp/quote/AAPL','https://finance.yahoo.co.jp/quote/141A.T/profile','https://api.nasdaq.com/api/quote/list-type/nasdaq100','https://en.wikipedia.org/wiki/Nasdaq-100','https://www.slickcharts.com/nasdaq100']:
    try:
        r=requests.get(u,headers=H,timeout=30);t=BeautifulSoup(r.text,'html.parser').get_text(' ',strip=True)
        o[u]=[r.status_code,len(r.text),t[:3500]]
        i=r.text.find('特色');o[u].append(r.text[max(0,i-300):i+900] if i>=0 else '')
    except Exception as e:o[u]=repr(e)[:200]
for t in ['7203.T','2871.T','141A.T','8306.T','AAPL','BRK-B']:
    try:o[t]=yf.Ticker(t).info
    except Exception as e:o[t]=repr(e)[:200]
try:
    r=requests.get('https://ja.wikipedia.org/w/api.php',params=dict(action='query',prop='extracts|langlinks',exintro=1,explaintext=1,titles='3M',format='json'),headers={'User-Agent':'stock-data/1.0 (github.com/gotarie0425-spec/stock-data)'},timeout=20);o['jawiki']=[r.status_code,r.text[:800]]
except Exception as e:o['jawiki']=repr(e)
json.dump(o,open('probe.json','w'),ensure_ascii=False,indent=0)

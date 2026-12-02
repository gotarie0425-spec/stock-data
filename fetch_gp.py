import requests,re,json,time,datetime,os,sys
from bs4 import BeautifulSoup
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
codes=[c.strip() for c in open('codes.txt') if c.strip()][:int(os.environ.get('LIMIT','9999'))]
def num(s):
    s=s.replace(',','').strip()
    try:return float(s)
    except Exception:return None
def get(u):
    for i in range(4):
        try:
            r=requests.get(u,headers=H,timeout=20)
            if r.status_code==200:return r.text
            print('status',u,r.status_code,flush=True)
            if r.status_code==404:return None
        except Exception as e:print('exc',u,repr(e)[:100],flush=True)
        time.sleep(10*(i+1))
    return None
def gp(code):
    t=get(f'https://stockanalysis.com/quote/tyo/{code.lower()}/financials/')
    if not t:return None
    soup=BeautifulSoup(t,'html.parser')
    for tb in soup.find_all('table'):
        rows=[[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'])] for tr in tb.find_all('tr')]
        if not any(r and r[0].startswith('Fiscal Year') for r in rows):continue
        hd=next(r for r in rows if r and r[0].startswith('Fiscal Year'))
        j=next((i for i,x in enumerate(hd) if i>0 and x.startswith('FY')),None)
        if j is None:return None
        m=re.search(r'(\d{4})',hd[j]);
        rv=next((r for r in rows if r and re.match(r'Revenue\b|Operating Revenue',r[0])),None)
        g=next((r for r in rows if r and r[0].startswith('Gross Profit')),None)
        if not(rv and g and len(rv)>j and len(g)>j):return None
        a,b=num(rv[j]),num(g[j])
        if not a or b is None:return None
        return {'p':m.group(1),'r':round(b/a*100,1)}
    return None
S={}
if os.path.exists('data/gp.json'):
    try:S=json.load(open('data/gp.json')).get('s',{})
    except Exception:pass
miss=[]
for n,c in enumerate(codes):
    if n%25==0:print(n,len(S),flush=True)
    r=gp(c)
    if r:S[c]=r
    else:miss.append(c)
    time.sleep(1.5)
now=datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=9)
json.dump({'at':now.strftime('%Y-%m-%d'),'n':len(S),'miss':miss,'s':S},open('data/gp.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(S),len(miss))
if len(S)<120:sys.exit(1)

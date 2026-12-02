import requests,re,json,time,datetime,sys
from bs4 import BeautifulSoup
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36','Accept-Language':'ja'}
import os
codes=[c.strip() for c in open('codes.txt') if c.strip()][:int(os.environ.get('LIMIT','9999'))]
def get(u):
    for i in range(4):
        try:
            r=requests.get(u,headers=H,timeout=15)
            if r.status_code==200:return r.text
            print('status',u,r.status_code,flush=True)
        except Exception as e:print('exc',u,repr(e)[:150],flush=True)
        time.sleep(15*(i+1))
    return None
def num(s):
    s=s.replace(',','').replace('％','').replace('%','').strip()
    try:return float(s)
    except Exception:return None
def perf(code):
    t=get(f'https://finance.yahoo.co.jp/quote/{code}.T/performance')
    if not t:return None
    soup=BeautifulSoup(t,'html.parser')
    tb=soup.find('table',attrs={'aria-label':'業績のテーブル'})
    if not tb:
        print('notable',code,len(t),flush=True);return None
    rows=[]
    for tr in tb.find('tbody').find_all('tr'):
        th=tr.find('th');tds=tr.find_all('td')
        if not th or len(tds)<7:continue
        m=re.match(r'(\d{4})年(\d{1,2})月期',th.get_text(' ',strip=True))
        if not m or m.group(1)=='0000':continue
        y,mo=int(m.group(1)),int(m.group(2))
        rev=num(tds[0].get_text());op=num(tds[1].get_text());ni=num(tds[5].get_text())
        std=tds[6].get_text(strip=True)
        if rev is None:continue
        rows.append((y,mo,rev,op,ni,std))
    if not rows:return None
    rows.sort()
    rows=rows[-4:]
    f=lambda v:None if v is None else round(v/100,1)
    s=rows[-1][5]
    st='I' if 'IFRS' in s.upper() else ('U' if ('米' in s or 'US' in s.upper()) else 'J')
    return {'fy':[f'{str(y)[2:]}/{mo}' for y,mo,*_ in rows],'rev':[f(r[2]) for r in rows],'op':[f(r[3]) for r in rows],'ni':[f(r[4]) for r in rows],'std':st}
def prof(code):
    t=get(f'https://finance.yahoo.co.jp/quote/{code}.T/profile')
    if not t:return None
    soup=BeautifulSoup(t,'html.parser');d={}
    for tr in soup.find_all('tr'):
        th=tr.find('th');td=tr.find('td')
        if th and td:d[th.get_text(strip=True)]=td.get_text(strip=True)
    a=d.get('平均年収','');g=d.get('平均年齢','')
    ma=re.match(r'([\d,]+)千円',a);mg=re.match(r'([\d.]+)歳',g)
    if not ma:return None
    return [round(int(ma.group(1).replace(',',''))/10),float(mg.group(1)) if mg else None]
import os
F={};S={};errs=[]
if os.path.exists('data/fin.json'):
    try:
        o=json.load(open('data/fin.json'));F=o.get('f',{});S=o.get('sal',{})
    except Exception:pass
for n,c in enumerate(codes):
    if n%20==0:print(n,len(F),len(S),flush=True)
    p=perf(c)
    if p:F[c]=p
    else:errs.append(c)
    time.sleep(1.2)
    q=prof(c)
    if q:S[c]=q
    time.sleep(1.2)
now=datetime.datetime.utcnow()+datetime.timedelta(hours=9)
json.dump({'at':now.strftime('%Y-%m-%d'),'nf':len(F),'ns':len(S),'errs':errs,'f':F,'sal':S},open('data/fin.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(F),len(S),len(errs))
if len(F)<150:sys.exit(1)

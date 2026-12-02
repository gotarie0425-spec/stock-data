import requests,re
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
for code in ['7203','2897']:
    r=requests.get(f'https://stockanalysis.com/quote/tyo/{code}/financials/',headers=H,timeout=30)
    t=r.text;print(code,r.status_code,len(t))
    for k in ['Gross Profit','Revenue','Fiscal Year','Period Ending']:
        for m in list(re.finditer(k,t))[:2]:
            print(k,re.sub(r'<[^>]+>','|',t[m.start()-30:m.start()+500]).replace('\n',' ')[:420]);print('--')

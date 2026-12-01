import requests,re,sys
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36','Accept-Language':'ja'}
for code,pg in [('7203','performance'),('7203','profile')]:
    r=requests.get(f'https://finance.yahoo.co.jp/quote/{code}.T/{pg}',headers=H,timeout=30)
    t=r.text
    print(pg,r.status_code,len(t))
    i=t.find('業績のテーブル'); print('tbl',i, t[i-100:i+1500] if i>0 else '')
    for k in ['平均年収','averageAnnualSalary','AverageAnnualSalary','grossProfit','売上総利益']:
        j=t.find(k); print(k,j,t[max(0,j-150):j+250].replace('\n',' ') if j>=0 else '')

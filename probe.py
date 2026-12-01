import requests,re
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36','Accept-Language':'ja'}
t=requests.get('https://finance.yahoo.co.jp/quote/7203.T/profile',headers=H,timeout=30).text
for m in re.finditer('平均',t):
    print(m.start(),t[max(0,m.start()-200):m.start()+200].replace('\n',' '));print('----')
for m in re.finditer(r'(?i)salary|averageAge|平均年齢',t):
    print('K',m.start(),t[max(0,m.start()-100):m.start()+150].replace('\n',' '))
t2=requests.get('https://finance.yahoo.co.jp/quote/7203.T/performance',headers=H,timeout=30).text
i=t2.find('<tbody>',t2.find('業績のテーブル')); print(re.sub(r'class="[^"]*"','',t2[i:i+2500]))

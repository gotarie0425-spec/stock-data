import requests,re
from bs4 import BeautifulSoup
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
for code in ['7203','2897','9984']:
    t=requests.get(f'https://stockanalysis.com/quote/tyo/{code}/financials/',headers=H,timeout=30).text
    soup=BeautifulSoup(t,'html.parser')
    for tb in soup.find_all('table'):
        rows=[[c.get_text(' ',strip=True) for c in tr.find_all(['th','td'])] for tr in tb.find_all('tr')]
        if any(r and r[0].startswith('Period Ending') for r in rows):
            for r in rows[:3]:print(code,'H',r[:5])
            for r in rows:
                if r and r[0] in('Revenue','Gross Profit','Operating Revenue','Cost of Revenue'):print(code,r[:5])
            break

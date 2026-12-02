import requests,re
H={'User-Agent':'Mozilla/5.0'}
for u in ['https://www.nta.go.jp/publication/statistics/kokuzeicho/jikeiretsu/index.htm','https://www.nta.go.jp/publication/statistics/kokuzeicho/minkan/index.htm','https://www.nta.go.jp/publication/statistics/kokuzeicho/minkan/jikeiretsu/index.htm']:
    r=requests.get(u,headers=H,timeout=40);print(u,r.status_code,len(r.text))
    for m in re.findall(r'href="([^"]*(?:xlsx?|jikeiretsu)[^"]*)"',r.text)[:25]:print('  ',m)

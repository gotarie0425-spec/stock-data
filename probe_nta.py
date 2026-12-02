import requests
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36','Accept-Language':'ja,en;q=0.8','Accept':'text/html,application/xhtml+xml'}
r=requests.get('https://www.nta.go.jp/publication/statistics/kokuzeicho/minkan/index.htm',headers=H,timeout=40)
print(r.status_code,r.headers.get('content-type'));print(r.text[:1200])

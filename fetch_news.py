import json, os, re, time, html, urllib.request, urllib.parse, xml.etree.ElementTree as ET, email.utils, datetime as dt, traceback
UA={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64)','Accept-Language':'ja'}
def get(u,t=30):
    return urllib.request.urlopen(urllib.request.Request(u,headers=UA),timeout=t).read()
codes=[c.strip() for c in open('codes.txt',encoding='utf-8') if c.strip()]
os.makedirs('data',exist_ok=True); os.makedirs('docs',exist_ok=True)
try: names=json.load(open('data/names.json',encoding='utf-8'))
except Exception: names={}
errors=[]
def name_of(c):
    if names.get(c): return names[c]
    try:
        b=get('https://finance.yahoo.co.jp/quote/%s.T'%c).decode('utf-8','replace')
        m=re.search(r'<title>([^<]*)</title>',b)
        t=html.unescape(m.group(1)) if m else ''
        n=re.split(r'[【\(（]',t)[0].strip()
        n=n.replace('(株)','').replace('（株）','').strip()
        if n: names[c]=n; return n
    except Exception: errors.append('name '+c)
    return None
BAD=('公式企業サイト','公式サイト','株価','銘柄','掲示板','IR情報','企業情報')
res={}
for c in codes:
    n=name_of(c)
    if not n: continue
    items=[]
    try:
        u='https://news.google.com/rss/search?q='+urllib.parse.quote('"%s" when:7d'%n)+'&hl=ja&gl=JP&ceid=JP:ja'
        root=ET.fromstring(get(u))
        seen=set()
        for it in root.iter('item'):
            t=it.findtext('title') or ''
            s=it.find('source'); src=(s.text if s is not None else '') or ''
            if src and t.endswith(' - '+src): t=t[:-len(' - '+src)]
            if any(b in t for b in BAD[:2]) or any(b in src for b in BAD[:2]) or t in seen: continue
            seen.add(t)
            try: d=email.utils.parsedate_to_datetime(it.findtext('pubDate')).astimezone(dt.timezone.utc).strftime('%Y-%m-%dT%H:%MZ')
            except Exception: d=''
            items.append({'t':t,'s':src,'d':d,'l':it.findtext('link') or ''})
        items.sort(key=lambda x:x['d'],reverse=True)
    except Exception: errors.append('news '+c+' '+traceback.format_exc()[-120:])
    res[c]={'n':n,'x':items[:8]}
    time.sleep(0.4)
json.dump(names,open('data/names.json','w',encoding='utf-8'),ensure_ascii=False)
out={'at':dt.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'),'errors':errors[:20],'c':res}
json.dump(out,open('docs/news.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
print(len(res),'errors',len(errors),'with news',sum(1 for v in res.values() if v['x']))

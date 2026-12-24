# 指数の構成銘柄と直近の値動きを docs/members.json に出す
# TOPIX(JPX公式CSV)、グロース250(グロース市場の時価総額上位250社で近似)、ダウ30、S&P500、ナスダック100
import io, json, os, re, sys, time, datetime, urllib.request
from concurrent.futures import ThreadPoolExecutor
import pandas as pd
import yfinance as yf

H = {'User-Agent': 'Mozilla/5.0'}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=60).read()


def log(*a):
    print(*a, file=sys.stderr)


def stat(closes):
    """closes: 古い順の終値リスト(最大20)。前日比・1週(5営業日)・1か月(約20営業日)の騰落率%"""
    c = [x for x in closes if x == x and x is not None]
    if len(c) < 2:
        return None
    last = c[-1]

    def pc(n):
        return round((last / c[-1 - n] - 1) * 100, 2) if len(c) > n and c[-1 - n] else None
    return {'p': round(last, 2 if last < 1000 else 1), 'd': pc(1), 'wk': pc(5), 'mo': pc(len(c) - 1)}


# ---------- 日本株の価格は data/all.json を流用 ----------
allj = json.load(open('data/all.json', encoding='utf-8'))
ALL = allj.get('s', {})
log('all.json codes', len(ALL), allj.get('at'))


def jp_stat(code):
    x = ALL.get(code)
    return stat(x['c']) if x else None


out = {'at': datetime.datetime.utcnow().strftime('%Y-%m-%dT%H:%MZ'), 'idx': {}}

# ---------- TOPIX ----------
raw = get('https://www.jpx.co.jp/automation/markets/indices/topix/files/topixweight_j.csv')
for enc in ('cp932', 'utf-8-sig', 'utf-8'):
    try:
        df = pd.read_csv(io.BytesIO(raw), encoding=enc, dtype=str)
        break
    except Exception:
        df = None
cols = list(df.columns)
log('topix cols', cols)


def pick(*keys):
    for k in keys:
        for c in cols:
            if k in str(c):
                return c
    return None


cn, cc, cs, cw = pick('銘柄名'), pick('コード'), pick('業種'), pick('ウエイト', 'ウェイト')
rows = []
for _, r in df.iterrows():
    code = str(r[cc]).strip()
    if not re.fullmatch(r'[0-9]{3}[0-9A-Z]', code):
        continue
    try:
        w = round(float(str(r[cw]).replace('%', '')), 4) if cw else None
    except Exception:
        w = None
    row = {'c': code, 'n': str(r[cn]).strip(), 's': str(r[cs]).strip() if cs else '', 'w': w}
    st = jp_stat(code)
    if st:
        row.update(st)
    rows.append(row)
rows.sort(key=lambda x: -(x['w'] or 0))
out['idx']['TOPIX'] = {'t': 'TOPIX（東証株価指数）', 'cur': 'JPY', 'note': 'JPX公式の構成銘柄別ウエイト一覧(月次更新)。ウエイトは指数に占める割合(%)。', 'rows': rows}
log('topix', len(rows), 'with price', sum(1 for r in rows if 'p' in r))

# ---------- グロース250(近似) ----------
PAGE = 'https://www.jpx.co.jp/markets/statistics-equities/misc/01.html'
html = get(PAGE).decode('utf-8', 'ignore')
m = re.search(r'href="([^"]*data_j\.xls[x]?)"', html)
dj = pd.read_excel(io.BytesIO(get(urllib.request.urljoin(PAGE, m.group(1)))), dtype=str)
mk = [c for c in dj.columns if '市場' in str(c)][0]
g = dj[dj[mk].astype(str).str.contains('グロース')].copy()
g['コード'] = g['コード'].astype(str).str.strip()
g = g[g['コード'].str.fullmatch(r'[0-9]{3}[0-9A-Z]')]
sec = [c for c in dj.columns if '33業種区分' in str(c)]
sec = sec[0] if sec else None
log('growth listed', len(g))


def mcap(code):
    for _ in range(2):
        try:
            v = yf.Ticker(code + '.T').fast_info['market_cap']
            if v:
                return code, float(v)
        except Exception:
            time.sleep(0.5)
    return code, None


with ThreadPoolExecutor(8) as ex:
    caps = dict(ex.map(mcap, list(g['コード'])))
ok = sum(1 for v in caps.values() if v)
log('growth mcap ok', ok, '/', len(caps))
g['cap'] = g['コード'].map(caps)
g = g[g['cap'].notna()].sort_values('cap', ascending=False).head(250)
tot = g['cap'].sum()
rows = []
for _, r in g.iterrows():
    code = r['コード']
    row = {'c': code, 'n': str(r['銘柄名']).strip(), 's': str(r[sec]).strip() if sec else '',
           'w': round(r['cap'] / tot * 100, 3), 'cap': round(r['cap'] / 1e8)}
    st = jp_stat(code)
    if st:
        row.update(st)
    rows.append(row)
out['idx']['GROWTH'] = {'t': '東証グロース市場250指数（近似）', 'cur': 'JPY',
                       'note': 'グロース市場の時価総額上位250社で作った近似リストです。JPX公式の構成(年1回10月入替)と少し違う場合があります。ウエイトは時価総額の比率(%)の目安、capは時価総額(億円)。',
                       'rows': rows}
log('growth', len(rows))

# ---------- 米国 ----------


def wiki_table(url, need):
    """need: [[候補列名...],[候補列名...]] 各グループのどれかの列が含まれる表を返す"""
    html = get(url).decode('utf-8', 'ignore')
    for t in pd.read_html(io.StringIO(html)):
        t.columns = [' '.join(map(str, c)) if isinstance(c, tuple) else str(c) for c in t.columns]
        if all(any(n in c for c in t.columns for n in grp) for grp in need):
            return t
    log('NOT FOUND', url, len(html), [list(t.columns)[:6] for t in pd.read_html(io.StringIO(html))][:12])
    raise RuntimeError('table not found ' + url)


def col(t, *keys):
    for k in keys:
        for c in t.columns:
            if k in c:
                return c
    return None


def tk(x):
    return re.sub(r'^(NYSE|NASDAQ):', '', str(x).strip()).replace('.', '-')


us = {}
sp = wiki_table('https://en.wikipedia.org/wiki/List_of_S%26P_500_companies', [['Symbol', 'Ticker'], ['Security', 'Company']])
k1, k2, k3 = col(sp, 'Symbol', 'Ticker'), col(sp, 'Security', 'Company'), col(sp, 'GICS Sector', 'Sector')
spr = [{'c': tk(r[k1]), 'n': str(r[k2]), 's': str(r[k3]) if k3 else ''} for _, r in sp.iterrows()]
ndr = []
try:
    j = json.loads(get('https://api.nasdaq.com/api/quote/list-type/nasdaq100'))
    for r in j['data']['data']['rows']:
        ndr.append({'c': tk(r['symbol']), 'n': str(r['companyName']), 's': ''})
    log('ndx via nasdaq api', len(ndr))
except Exception as e:
    log('nasdaq api failed', e)
if len(ndr) < 90:
    try:
        nd = wiki_table('https://en.wikipedia.org/wiki/Nasdaq-100', [['Ticker', 'Symbol'], ['Company', 'Security']])
        k1, k2, k3 = col(nd, 'Ticker', 'Symbol'), col(nd, 'Company', 'Security'), col(nd, 'Sector', 'Industry', 'ICB')
        ndr = [{'c': tk(r[k1]), 'n': str(r[k2]), 's': str(r[k3]) if k3 else ''} for _, r in nd.iterrows()]
    except Exception as e:
        log('ndx wiki failed', e)
if len(ndr) < 90:
    try:
        t = get('https://www.slickcharts.com/nasdaq100').decode('utf-8', 'ignore')
        ndr = []
        for sy, nm in re.findall(r'<a href="/symbol/([A-Z.\-]+)">([^<]+)</a>', t):
            if nm.strip() != sy and tk(sy) not in [x['c'] for x in ndr]:
                ndr.append({'c': tk(sy), 'n': nm.strip(), 's': ''})
        log('ndx via slickcharts', len(ndr))
    except Exception as e:
        log('ndx slickcharts failed', e)
if len(ndr) < 90:   # どこからも取れない日は、前回の一覧（無ければ構成銘柄リスト）を使う
    try:
        ndr = [{'c': x['c'], 'n': x['n'], 's': x.get('s', '')} for x in json.load(open('docs/members.json', encoding='utf-8'))['idx']['NDX']['rows']]
    except Exception as e:
        log('ndx previous failed', e)
    if len(ndr) < 90 and os.path.exists('data/comp/list.json'):
        ndr = [{'c': c, 'n': v['n'], 's': v['s']} for c, v in json.load(open('data/comp/list.json', encoding='utf-8'))['s'].items() if 'NDX' in v['i']]
    log('ndx fallback', len(ndr))
DOW_FALLBACK = [('AAPL','Apple'),('AMGN','Amgen'),('AMZN','Amazon'),('AXP','American Express'),('BA','Boeing'),('CAT','Caterpillar'),
    ('CRM','Salesforce'),('CSCO','Cisco'),('CVX','Chevron'),('DIS','Walt Disney'),('GS','Goldman Sachs'),('HD','Home Depot'),
    ('HON','Honeywell'),('IBM','IBM'),('JNJ','Johnson & Johnson'),('JPM','JPMorgan Chase'),('KO','Coca-Cola'),('MCD',"McDonald's"),
    ('MMM','3M'),('MRK','Merck'),('MSFT','Microsoft'),('NKE','Nike'),('NVDA','Nvidia'),('PG','Procter & Gamble'),('SHW','Sherwin-Williams'),
    ('TRV','Travelers'),('UNH','UnitedHealth'),('V','Visa'),('VZ','Verizon'),('WMT','Walmart')]
djr = []
try:
    dj30 = wiki_table('https://en.wikipedia.org/wiki/Dow_Jones_Industrial_Average', [['Symbol', 'Ticker'], ['Company']])
    k1, k2, k3 = col(dj30, 'Symbol', 'Ticker'), col(dj30, 'Company'), col(dj30, 'Industry')
    djr = [{'c': tk(r[k1]), 'n': str(r[k2]), 's': str(r[k3]) if k3 else ''} for _, r in dj30.iterrows()]
except Exception as e:
    log('dow wiki failed', e)
if len(djr) != 30:
    djr = [{'c': a, 'n': b, 's': ''} for a, b in DOW_FALLBACK]
    out['dow_fallback'] = True
log('us lists', len(djr), len(spr), len(ndr))

tickers = sorted({x['c'] for x in djr + spr + ndr})
px = {}
for i in range(0, len(tickers), 200):
    ch = tickers[i:i + 200]
    try:
        d = yf.download(ch, period='1mo', interval='1d', auto_adjust=False, progress=False, group_by='ticker', threads=True)
    except Exception as e:
        log('us chunk err', e)
        continue
    for t in ch:
        try:
            s = d[t]['Close'].dropna()
            if len(s) >= 2:
                px[t] = stat([float(v) for v in s.tail(20)])
        except Exception:
            pass
    time.sleep(1)
log('us prices', len(px), '/', len(tickers))
for key, title, lst, note in (
        ('DJI', 'NYダウ（30社）', djr, 'ダウ工業株30種平均の構成30社。株価平均型の指数です。'),
        ('SPX', 'S&P500（約500社）', spr, '米国の大型株500社。時価総額加重型。'),
        ('NDX', 'ナスダック100（100社）', ndr, 'ナスダック上場の非金融の大型株100社。ナスダック総合(約3,000社)の代表として載せています。')):
    rows = []
    for x in lst:
        r = dict(x)
        if x['c'] in px:
            r.update(px[x['c']])
        rows.append(r)
    out['idx'][key] = {'t': title, 'cur': 'USD', 'note': note, 'rows': rows}

json.dump(out, open('docs/members.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
log('written', {k: len(v['rows']) for k, v in out['idx'].items()})

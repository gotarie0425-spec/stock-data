"""指数の構成銘柄すべての企業情報を機械的に集める（Claude不要）。
  python fetch_comp.py list          … 対象の一覧 data/comp/list.json と ナスダック100の一覧
  python fetch_comp.py shard I N     … I番目(0始まり)/N分割ぶんの企業情報 data/comp/s{I}.json
  python fetch_comp.py wiki          … 会社紹介（ウィキペディア日本語版の冒頭。CC BY-SA）data/comp/wiki.json
  python fetch_comp.py chart         … 週足1年・月足5年 data/comp/chart.json
"""
import sys, re, json, time, os, datetime, unicodedata, requests
D = 'data/comp'; os.makedirs(D, exist_ok=True)
H = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36', 'Accept-Language': 'ja'}
WH = {'User-Agent': 'stock-data/1.0 (https://github.com/gotarie0425-spec/stock-data)'}
dump = lambda o, f: json.dump(o, open(f, 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
load = lambda f: json.load(open(f, encoding='utf-8'))
now = lambda: (datetime.datetime.utcnow() + datetime.timedelta(hours=9)).strftime('%Y-%m-%d %H:%M')


def ndx():
    t = requests.get('https://www.slickcharts.com/nasdaq100', headers=H, timeout=40).text
    out = []
    for sy, nm in re.findall(r'<a href="/symbol/([A-Z.\-]+)">([^<]+)</a>', t):
        sy = sy.replace('.', '-')
        if nm.strip() != sy and sy not in [x['c'] for x in out]:
            out.append({'c': sy, 'n': nm.strip()})
    return out


def mk_list():
    m = load('docs/members.json')['idx']; L = {}
    nd = m['NDX']['rows'] or ndx()
    print('ndx', len(nd))
    for k, rows in [(k, m[k]['rows']) for k in ('TOPIX', 'GROWTH', 'DJI', 'SPX')] + [('NDX', nd)]:
        for r in rows:
            x = L.setdefault(r['c'], {'n': unicodedata.normalize('NFKC', r['n']), 's': r.get('s', ''), 'm': 'JP' if k in ('TOPIX', 'GROWTH') else 'US', 'i': {}})
            x['i'][k] = r.get('w') or 0
            x['s'] = x['s'] or r.get('s', '')
    for c in open('codes.txt'):
        c = c.strip()
        if c in L: L[c]['i']['N225'] = 0
    L.setdefault('TSM', {'n': 'Taiwan Semiconductor Manufacturing', 's': 'Information Technology', 'm': 'US', 'i': {}})   # 登録銘柄だが、どの指数にも入らない
    for c in ('4722', '3676'): L.pop(c, None)   # 上場廃止（JPXの一覧から消えるまでの間、外しておく）
    dump({'at': now(), 's': L}, D + '/list.json'); print('list', len(L))


KEYS = {'trailingPE': 'per', 'forwardPE': 'fper', 'priceToBook': 'pbr', 'returnOnEquity': 'roe', 'returnOnAssets': 'roa', 'debtToEquity': 'de', 'currentRatio': 'cr',
        'operatingMargins': 'om', 'profitMargins': 'nm', 'grossMargins': 'gm', 'revenueGrowth': 'rg', 'earningsGrowth': 'eg', 'marketCap': 'cap', 'dividendYield': 'dy', 'payoutRatio': 'po', 'beta': 'beta',
        'fiftyTwoWeekHigh': 'hi', 'fiftyTwoWeekLow': 'lo', 'targetMeanPrice': 'tp', 'recommendationKey': 'rk', 'numberOfAnalystOpinions': 'na', 'totalRevenue': 'rev', 'netIncomeToCommon': 'ni',
        'totalCash': 'cash', 'totalDebt': 'debt', 'freeCashflow': 'fcf', 'fullTimeEmployees': 'emp', 'website': 'web', 'sector': 'sec', 'industry': 'ind', 'city': 'city', 'state': 'st', 'country': 'cty',
        'earningsTimestampStart': 'ear', 'mostRecentQuarter': 'mrq', 'currentPrice': 'px', 'financialCurrency': 'cur'}


def rnd(v):
    if isinstance(v, float):
        return int(v) if abs(v) >= 1e6 else float('%.5g' % v) if v == v and abs(v) != float('inf') else None
    return v


def info(tk):
    import yfinance as yf
    for i in range(4):
        try:
            t = yf.Ticker(tk); q = t.info
            if q and len(q) > 20:
                o = {b: rnd(q[a]) for a, b in KEYS.items() if q.get(a) not in (None, '', 'none', 'Infinity')}
                of = (q.get('companyOfficers') or [])
                ceo = [x for x in of if re.search(r'\bCEO\b|Chief Executive|President & Rep', str(x.get('title')))]
                if ceo: o['ceo'] = re.sub(r'\s+', ' ', ceo[0]['name'])
                return t, o
        except Exception as e:
            print('info', tk, repr(e)[:100], flush=True)
        time.sleep(8 * (i + 1))
    return None, None


def usfin(t):
    try:
        d = t.income_stmt
        if d is None or d.empty: return None
        cs = sorted(d.columns)[-4:]
        g = lambda *ks: next(([None if d.at[k, c] != d.at[k, c] else round(float(d.at[k, c]) / 1e6, 1) for c in cs] for k in ks if k in d.index), [None] * len(cs))
        r = {'fy': [f'{str(c.year)[2:]}/{c.month}' for c in cs], 'rev': g('Total Revenue', 'Operating Revenue'), 'op': g('Operating Income', 'Total Operating Income As Reported'), 'ni': g('Net Income'), 'std': 'U'}
        k = [i for i in range(len(cs)) if r['rev'][i] is not None or r['ni'][i] is not None]
        for a in ('fy', 'rev', 'op', 'ni'): r[a] = [r[a][i] for i in k]
        return r if k else None
    except Exception as e:
        print('fin', repr(e)[:100], flush=True)


def page(u):
    for i in range(2):   # 続けて失敗したら次へ（後で「続きだけ」を取り直す）
        try:
            r = requests.get(u, headers=H, timeout=20)
            if r.status_code == 200: return r.text
            if r.status_code == 404: return None
            print('status', u, r.status_code, flush=True)
        except Exception as e:
            print('exc', u, repr(e)[:100], flush=True)
        time.sleep(12 * (i + 1))


def num(s):
    try: return float(re.sub(r'[,％%]', '', s).strip())
    except Exception: return None


def jpfin(c):
    from bs4 import BeautifulSoup
    t = page(f'https://finance.yahoo.co.jp/quote/{c}.T/performance')
    tb = t and BeautifulSoup(t, 'lxml').find('table', attrs={'aria-label': '業績のテーブル'})
    if not tb: return None
    R = []
    for tr in tb.find('tbody').find_all('tr'):
        th = tr.find('th'); td = tr.find_all('td')
        m = th and re.match(r'(\d{4})年(\d{1,2})月期', th.get_text(' ', strip=True))
        if not m or len(td) < 7 or m.group(1) == '0000': continue
        q = [num(td[i].get_text()) for i in (0, 1, 5)]
        if q == [None] * 3: continue
        R.append((int(m.group(1)), int(m.group(2)), *q, td[6].get_text(strip=True)))
    if not R: return None
    R = sorted(R)[-4:]; f = lambda v: None if v is None else round(v / 100, 2); s = R[-1][5].upper()
    return {'fy': [f'{str(r[0])[2:]}/{r[1]}' for r in R], 'rev': [f(r[2]) for r in R], 'op': [f(r[3]) for r in R], 'ni': [f(r[4]) for r in R], 'std': 'I' if 'IFRS' in s else 'U' if ('米' in s or 'US' in s) else 'J'}


PK = {'本社所在地': 'addr', '代表者名': 'ceo', '設立年月日': 'est', '上場年月日': 'lst', '決算': 'fye', '市場名': 'mkt', '従業員数（連結）': 'empc', '従業員数（単独）': 'emps', '平均年齢': 'age', '平均年収': 'sal'}


def jpprof(c):
    from bs4 import BeautifulSoup
    t = page(f'https://finance.yahoo.co.jp/quote/{c}.T/profile')
    if not t: return {}
    o = {}
    for tr in BeautifulSoup(t, 'lxml').find_all('tr'):
        th, td = tr.find('th'), tr.find('td')
        k = th and td and PK.get(th.get_text(strip=True))
        v = k and re.sub(r'\s*Yahoo!路線情報で確認', '', td.get_text(' ', strip=True))
        if v and v != '---': o[k] = v[:120]
    return o


def shard(i, n):
    import glob
    L = load(D + '/list.json')['s']; have = {}
    if not os.environ.get('FULL'):   # 前回取れた分は飛ばす
        for f in glob.glob(D + '/s*.json') + glob.glob(D + '/r*.json') + glob.glob(D + '/q*.json'): have.update(load(f)['s'])
    ok = lambda c: c in have and (L[c]['m'] == 'US' or ('addr' in have[c] and 'fin' in have[c]))
    cs = [c for c in sorted(L) if not ok(c)][i::n]; out = {}; print('todo', len(cs)); bad = []; t0 = time.time()
    for j, c in enumerate(cs):
        jp = L[c]['m'] == 'JP'; t, o = info(c + '.T' if jp else c); o = o or {}
        if jp:
            f = jpfin(c); time.sleep(1.5); p = jpprof(c); time.sleep(1.5)
            if p.get('ceo'): o['ceo'] = p['ceo']
            o.update(p)
        else: f = usfin(t) if t else None
        if f: o['fin'] = f
        if o: out[c] = o
        else: bad.append(c)
        if j % 20 == 0: print(j, '/', len(cs), len(out), round(time.time() - t0), flush=True)
        if time.time() - t0 > 3000: print('time over'); bad += cs[j + 1:]; break
    dump({'at': now(), 's': out, 'bad': bad}, f"{D}/{os.environ.get('OUT', 's')}{i}.json"); print('done', len(out), 'bad', bad)


def wiki():
    L = load(D + '/list.json')['s']; T = {}
    q = '''SELECT ?t ?a WHERE { ?c p:P414 ?s . ?s ps:P414 ?x ; pq:P249 ?t . VALUES ?x { %s } ?a schema:about ?c ; schema:isPartOf <https://ja.wikipedia.org/> . FILTER NOT EXISTS { ?s pq:P582 ?e } }'''
    for mk, ex in (('JP', 'wd:Q217475'), ('US', 'wd:Q13677 wd:Q82059')):
        for k in range(3):
            try:
                r = requests.get('https://query.wikidata.org/sparql', params={'query': q % ex, 'format': 'json'}, headers=WH, timeout=90); r.raise_for_status()
                for b in r.json()['results']['bindings']:
                    c = b['t']['value'].strip().replace('.', '-')
                    if c in L and L[c]['m'] == mk: T.setdefault(c, requests.utils.unquote(b['a']['value'].split('/wiki/')[1]).replace('_', ' '))
                break
            except Exception as e: print('sparql', mk, repr(e)[:200], flush=True); time.sleep(20)
        print(mk, 'wikidata', len(T), flush=True)
    guess = {c: x['n'] for c, x in L.items() if c not in T}
    out = {}

    def ext(M, chk):
        B = {}
        for c, t in M.items(): B.setdefault(t, []).append(c)
        ts = list(B)
        for i in range(0, len(ts), 20):
            p = dict(action='query', prop='extracts|pageprops', exintro=1, explaintext=1, exlimit=20, redirects=1, titles='|'.join(ts[i:i + 20]), format='json', formatversion=2)
            for k in range(4):
                try:
                    j = requests.get('https://ja.wikipedia.org/w/api.php', params=p, headers=WH, timeout=40).json()['query']; break
                except Exception as e: print('wiki', repr(e)[:120], flush=True); j = None; time.sleep(8 * (k + 1))
            time.sleep(.4)
            if not j: continue
            back = {}
            for k in ('normalized', 'redirects'):
                for x in j.get(k, []): back.setdefault(x['to'], []).append(x['from'])
            for pg in j.get('pages', []):
                x = pg.get('extract') or ''
                if not x or 'disambiguation' in (pg.get('pageprops') or {}): continue
                al = [pg['title']]
                for a in al:
                    for b in back.get(a, []):
                        if b not in al: al.append(b)
                x = re.sub(r'\s*\n+\s*', '\n', x).strip()
                if chk and not re.search(r'会社|企業|メーカー|グループ|銀行', x[:200]): continue
                for a in al:
                    for c in B.get(a, []): out[c] = {'t': pg['title'], 'x': x[:700]}
    ext(T, False); a = len(out); ext(guess, True)
    if os.path.exists(D + '/wiki.json') and len(out) < len(L): out = {**{c: v for c, v in load(D + '/wiki.json')['s'].items() if c in L}, **out}
    dump({'at': now(), 's': out}, D + '/wiki.json')
    print('wiki', a, len(out), {m: sum(1 for c in out if L[c]['m'] == m) for m in ('JP', 'US')})


def chart():
    import yfinance as yf
    L = load(D + '/list.json')['s']; tk = {(c + '.T' if x['m'] == 'JP' else c): c for c, x in L.items()}; out = {}; ts = sorted(tk); dw = {}; dm = {}; d20 = {}
    r = lambda v: float('%.5g' % v)
    for per, iv, k, n, dd in (('2y', '1wk', 'w', 53, dw), ('5y', '1mo', 'm', 60, dm), ('2mo', '1d', 'd', 21, d20)):
        for i in range(0, len(ts), 150):
            ch = ts[i:i + 150]
            for a in range(3):
                try: d = yf.download(ch, period=per, interval=iv, auto_adjust=False, progress=False, group_by='ticker', threads=8); break
                except Exception as e: print('dl', repr(e)[:100]); d = None; time.sleep(20)
            if d is None: continue
            for t in ch:
                try:
                    s = d[t]['Close'].dropna().tail(n)
                    if len(s) >= 2:
                        out.setdefault(tk[t], {})[k] = [r(float(v)) for v in s]
                        out[tk[t]][k + 'd'] = [s.index[0].strftime('%Y-%m-%d'), s.index[-1].strftime('%Y-%m-%d')]
                except Exception: pass
            time.sleep(2)
        print(iv, sum(1 for v in out.values() if k in v), flush=True)
    if os.path.exists(D + '/chart.json'): out = {**{c: v for c, v in load(D + '/chart.json')['s'].items() if c in L}, **out}
    dump({'at': now(), 's': out}, D + '/chart.json')


def weekly(i, n):
    """週1回の更新。指標は全社、業績・基本情報は4分の1ずつ（約1か月でひと回り）。取れない会社は前回の値を残す。"""
    L = load(D + '/list.json')['s']; old = load(D + '/info.json')['s'] if os.path.exists(D + '/info.json') else {}
    wk = datetime.date.today().isocalendar()[1] % 4; cs = sorted(L)[i::n]; out = {}; bad = []; t0 = time.time()
    # 途中で時間切れになっても毎週同じ会社が残らないよう、始める場所をずらす
    k0 = len(cs) * wk // 4; cs = cs[k0:] + cs[:k0]
    for j, c in enumerate(cs):
        jp = L[c]['m'] == 'JP'; p0 = old.get(c, {}); t, o = info(c + '.T' if jp else c)
        if not o: bad.append(c); continue
        turn = sum(map(ord, c)) % 4 == wk or 'fin' not in p0 or (jp and 'addr' not in p0); f = None; p = {}
        if turn and jp: f = jpfin(c); time.sleep(1.5); p = jpprof(c); time.sleep(1.5)
        elif turn: f = usfin(t)
        keep = {k: p0[k] for k in list(PK.values()) + ['fin'] if k in p0 and (jp or k == 'fin')}
        out[c] = {**o, **keep, **p}
        if f: out[c]['fin'] = f
        if j % 20 == 0: print(j, '/', len(cs), len(out), round(time.time() - t0), flush=True)
        time.sleep(.3)
        if time.time() - t0 > 3000: print('time over'); break
    dump({'at': now(), 's': out}, f'{D}/w{i}.json'); print('done', len(out), 'bad', len(bad), bad[:30])


def merge():
    import glob
    L = load(D + '/list.json')['s']; o = load(D + '/info.json')['s'] if os.path.exists(D + '/info.json') else {}; n = 0
    for f in glob.glob(D + '/w*.json'):
        if re.search(r'/w\d+\.json$', f): s = load(f)['s']; o.update(s); n += len(s)
    dump({'at': now(), 'n': n, 's': {c: v for c, v in o.items() if c in L}}, D + '/info.json'); print('merge', n, '/', len(L))


if __name__ == '__main__':
    a = sys.argv[1]
    if a == 'list': mk_list()
    elif a == 'shard': shard(int(sys.argv[2]), int(sys.argv[3]))
    elif a == 'wiki': wiki()
    elif a == 'chart': chart()
    elif a == 'weekly': weekly(int(sys.argv[2]), int(sys.argv[3]))
    elif a == 'merge': merge()

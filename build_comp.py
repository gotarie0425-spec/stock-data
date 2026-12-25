"""集めた企業情報を、アプリのDBの形（db/u_jp.json, u_us.json, ud0〜39.json）にまとめる。説明文は comp_desc.json（自分で書いたもの）を優先する。"""
import json,glob,re,datetime,os,sys
R='data/comp/';J=lambda f:json.load(open(f,encoding='utf-8'))
L=J(R+'list.json')['s'];W=J(R+'wiki.json')['s'];C=J(R+'chart.json')['s'];S=J(R+'info.json')['s'];N=J(R+'info.json').get('n')
DD=J('comp_desc.json');DX=DD['x'];DN=DD['n'];P2=J('comp_prod2.json');PR=J('comp_prod.json');YU=J('data/yutai.json')['s'] if os.path.exists('data/yutai.json') else {};RD={}
NOW=datetime.datetime.now(datetime.timezone.utc)+datetime.timedelta(hours=9);TODAY=NOW.date()
GICS={'Industrials':'資本財・産業','Information Technology':'情報技術','Financials':'金融','Health Care':'ヘルスケア','Consumer Discretionary':'一般消費財・サービス','Consumer Staples':'生活必需品','Utilities':'公益（電気・ガス・水道）','Real Estate':'不動産','Materials':'素材','Communication Services':'通信・メディア','Energy':'エネルギー'}
Y2G={'Technology':'情報技術','Financial Services':'金融','Healthcare':'ヘルスケア','Consumer Cyclical':'一般消費財・サービス','Consumer Defensive':'生活必需品','Basic Materials':'素材','Industrials':'資本財・産業','Communication Services':'通信・メディア','Energy':'エネルギー','Utilities':'公益（電気・ガス・水道）','Real Estate':'不動産'}
IND=dict(x.split('=') for x in '''Specialty Industrial Machinery=産業機械
Specialty Chemicals=特殊化学品
Software - Application=業務ソフト・アプリ
Engineering & Construction=建設・エンジニアリング
Banks - Regional=地方銀行
Banks - Diversified=大手銀行
Conglomerates=複合企業
Information Technology Services=ITサービス
Auto Parts=自動車部品
Packaged Foods=加工食品
Electronic Components=電子部品
Software - Infrastructure=基盤ソフト・セキュリティ
Restaurants=外食
Internet Content & Information=ネットサービス
Household & Personal Products=日用品・化粧品
Semiconductor Equipment & Materials=半導体の製造装置・材料
Specialty Business Services=企業向けサービス
Steel=鉄鋼
Staffing & Employment Services=人材サービス
Drug Manufacturers - Specialty & Generic=医薬品（専門薬・後発薬）
Drug Manufacturers - General=医薬品（大手）
Real Estate Services=不動産サービス
Real Estate - Diversified=不動産（総合）
Real Estate - Development=不動産開発
Biotechnology=バイオ
Advertising Agencies=広告
Internet Retail=ネット通販
Leisure=レジャー
Building Products & Equipment=住宅設備・建材
Building Materials=建設資材
Scientific & Technical Instruments=計測・精密機器
Chemicals=化学
Electrical Equipment & Parts=電気設備・部品
Electronic Gaming & Multimedia=ゲーム
Specialty Retail=専門店
Tools & Accessories=工具・部品
Department Stores=百貨店
Discount Stores=ディスカウント店・大型スーパー
Medical Devices=医療機器
Medical Instruments & Supplies=医療器具・用品
Medical Care Facilities=病院・介護施設
Medical Distribution=医薬品卸
Semiconductors=半導体
Credit Services=カード・信用サービス
Farm & Heavy Construction Machinery=農機・建機
Apparel Retail=衣料品店
Apparel Manufacturing=衣料品メーカー
Business Equipment & Supplies=事務機器・用品
Furnishings, Fixtures & Appliances=家具・住宅設備・家電
Capital Markets=証券・投資銀行
Health Information Services=医療情報サービス
Consulting Services=コンサルティング
Grocery Stores=食品スーパー
Packaging & Containers=包装・容器
Computer Hardware=コンピューター機器
Pharmaceutical Retailers=ドラッグストア・薬局
Auto Manufacturers=自動車メーカー
Auto & Truck Dealerships=自動車販売
Personal Services=個人向けサービス
Pollution & Treatment Controls=環境・公害防止装置
Confectioners=菓子
Textile Manufacturing=繊維
Other Industrial Metals & Mining=非鉄金属・鉱業
Other Precious Metals & Mining=貴金属
Gold=金の採掘
Electronics & Computer Distribution=電子機器の卸
Consumer Electronics=家電・電子機器
Residential Construction=住宅建設
Entertainment=娯楽・映像
Asset Management=資産運用
Aerospace & Defense=航空宇宙・防衛
Industrial Distribution=産業用品の卸
Beverages - Non-Alcoholic=清涼飲料
Beverages - Brewers=ビール
Beverages - Wineries & Distilleries=酒類
Paper & Paper Products=紙・パルプ
Lumber & Wood Production=木材
Home Improvement Retail=ホームセンター
Rental & Leasing Services=レンタル・リース
Oil & Gas Refining & Marketing=石油精製・販売
Oil & Gas E&P=石油・ガスの開発
Oil & Gas Integrated=総合石油
Oil & Gas Midstream=石油・ガスの輸送
Oil & Gas Equipment & Services=石油・ガスの設備とサービス
Oil & Gas Drilling=石油・ガスの掘削
Agricultural Inputs=肥料・農薬
Communication Equipment=通信機器
Education & Training Services=教育
Diagnostics & Research=検査・研究支援
Footwear & Accessories=靴・服飾品
Luxury Goods=高級品
Waste Management=廃棄物処理
Food Distribution=食品卸
Metal Fabrication=金属加工
Telecom Services=通信
Utilities - Renewable=再生可能エネルギー
Utilities - Regulated Gas=ガス
Utilities - Regulated Electric=電力
Utilities - Regulated Water=水道
Utilities - Diversified=電気・ガス（総合）
Utilities - Independent Power Producers=発電
Travel Services=旅行
Security & Protection Services=警備・防犯
Financial Conglomerates=総合金融
Financial Data & Stock Exchanges=金融データ・取引所
Aluminum=アルミ
Copper=銅
Farm Products=農産物・畜産
Infrastructure Operations=インフラ運営
Resorts & Casinos=リゾート・カジノ
Gambling=ギャンブル関連
Lodging=ホテル
Broadcasting=放送
Publishing=出版
Insurance - Diversified=保険（総合）
Insurance - Life=生命保険
Insurance - Property & Casualty=損害保険
Insurance - Reinsurance=再保険
Insurance - Specialty=専門保険
Insurance Brokers=保険仲介
Healthcare Plans=医療保険
Mortgage Finance=住宅ローン
Coking Coal=石炭（製鉄用）
Thermal Coal=石炭（発電用）
Uranium=ウラン
Solar=太陽光発電
Tobacco=たばこ
Integrated Freight & Logistics=総合物流
Railroads=鉄道
Trucking=トラック輸送
Airlines=航空
Airports & Air Services=空港・航空サービス
Marine Shipping=海運
Recreational Vehicles=レジャー用の車・船
REIT - Residential=REIT（住宅）
REIT - Retail=REIT（商業施設）
REIT - Industrial=REIT（物流施設）
REIT - Office=REIT（オフィス）
REIT - Healthcare Facilities=REIT（医療・介護施設）
REIT - Hotel & Motel=REIT（ホテル）
REIT - Specialty=REIT（特殊施設）
REIT - Diversified=REIT（総合）
REIT - Mortgage=REIT（住宅ローン）'''.split('\n'))
DROP={'5857','CNP'}
TH=J('comp_theme.json');TB={}
for _i,_t in enumerate(TH['order']):
    for _c in TH['t'][_t]:TB[_c]=TB.get(_c,0)|1<<_i
# アプリの「業界」の名前にそろえる（日本は日経の業種名）
GN={'情報・通信業':'情報通信','サービス業':'サービス','卸売業':'商社','建設業':'建設','食料品':'食品','銀行業':'銀行','不動産業':'不動産','輸送用機器':'自動車','その他製品':'その他製造','金属製品':'非鉄・金属','非鉄金属':'非鉄・金属','その他金融業':'その他金融','ガラス・土石製品':'窯業','証券、商品先物取引業':'証券','繊維製品':'繊維','保険業':'保険','ゴム製品':'ゴム','倉庫・運輸関連業':'倉庫','水産・農林業':'水産','石油・石炭製品':'石油','海運業':'海運','空運業':'空運'}
GX={'7014':'造船','7003':'造船','7012':'造船','7309':'その他製造','402A':'機械','7409':'機械','7102':'機械'}
RAIL=set('9020 9021 9022 9023 9001 9003 9005 9006 9007 9008 9009 9010 9024 9031 9041 9042 9044 9045 9046 9048 9052 9081 9142'.split())
IL={}
def ix(l,v):   # 業種名は番号で持つ（1つのドキュメントを256KB未満におさめるため）
    a=IL.setdefault(l,[])
    if v not in a:a.append(v)
    return a.index(v)
def genre(k,c,sec,ind):
    if k=='US':
        if ind.startswith('半導体'):return '半導体'
        if ind in('業務ソフト・アプリ','基盤ソフト・セキュリティ','ITサービス'):return 'ソフトウェア'
        return 'IT機器・電子部品' if sec=='情報技術' else sec
    if c in GX:return GX[c]
    if c in RAIL:return '鉄道・バス'
    if sec=='陸運業':return '陸運'
    if sec=='電気・ガス業':return 'ガス' if c in('9531','9532','9533','9534','9535','9536','9543','8174') else '電力'
    return GN.get(sec,sec)
un=set();FC={'EUR':'億ユーロ','CNY':'億元'}
KANA={'PTC':'','V':'ビザ','AME':'アメテック','CRH':'','MSCI':'','WDAY':'ワークデイ','SLB':'シュルンベルジェ','AAPL':'アップル','AMZN':'アマゾン','NVDA':'エヌビディア','NDAQ':'ナスダック','HPQ':'ヒューレット・パッカード','META':'メタ','TMUS':'ティーモバイル','UBER':'ウーバー'}
NAME={'DIS':'ウォルト・ディズニー','EBAY':'eBay','AFL':'アフラック','ALL':'オールステート','NSC':'ノーフォーク・サザン','DOW':'ダウ','LIN':'リンデ','PTC':'PTC','HSY':'ハーシー','XYZ':'Block','KO':'コカ・コーラ','HCA':'HCAヘルスケア'}
def hs(c):
    h=0
    for x in c:h=(h*31+ord(x))%9973
    return h%40
def r(v,n=2):
    if not isinstance(v,(int,float)) or v!=v or abs(v)==float('inf'):return None
    v=round(v,n);return int(v) if v==int(v) else v
def pc(a,b): return r((a/b-1)*100,2) if a and b else None
def trim(x):
    x=re.sub(r'（[^（）]*(英|:|：|略称|ローマ)[^（）]*）','',x);x=re.sub(r'\s+',' ',x).strip()
    p=re.findall(r'[^。]*。',x) or [x];o=''
    for s in p:
        if o and len(o)+len(s)>170:break
        o+=s
    return o if len(o)<=300 else o[:295]+'…'
def ed(v):
    if not v:return None
    d=datetime.datetime.fromtimestamp(v,datetime.timezone.utc)+datetime.timedelta(hours=9)
    return f'{d.year}年{d.month}月{d.day}日' if d.date()>=TODAY else None
B={'TOPIX':1,'GROWTH':2,'DJI':4,'SPX':8,'NDX':16,'N225':32}
jp={};us={};D=[{} for _ in range(40)];miss=[];fix=[];dyx=[];nm=[]
last={'JP':{},'US':{}}
for c,l in L.items():
    k=l['m'];s=S.get(c,{});ch=C.get(c,{});w=W.get(c) if c not in DROP else None
    if not s:miss.append(c)
    d=ch.get('d') or [];px=d[-1] if d else s.get('px')
    if d and s.get('px') and not .5<d[-1]/s['px']<2 and d[-1]/(d[-2] if len(d)>1 else d[-1])>5: fix.append(c);px=s['px'];d=d[:-1]+[px];ch['w']=ch['w'][:-1]+[px];ch['m']=ch['m'][:-1]+[px];ch['d']=d
    if d: last[k][ch['dd'][1]]=last[k].get(ch['dd'][1],0)+1
    i=0;wt=0
    for x,v in l['i'].items(): i|=B.get(x,0);wt=max(wt,v or 0)
    cap=s.get('cap')
    # 通貨がドルでない時価総額も yfinance は株価の通貨で返す
    if cap: cap=cap/1e8 if k=='JP' else cap/1e6
    name=l['n'];en=''
    if k=='US':
        en=re.sub(r'( New York Registry Shares| American Depositary Shares| Class A Subordinate Voting Shares| Common Stock| Class A| Ordinary Shares| Common Shares).*$','',l['n'])
        if c in DN:name=DN[c]
        elif w:name=re.sub(r' \(.*?\)$','',w['t'])
        name=NAME.get(c,name)
        if not re.search('[ァ-ヶ]',name) and w:
            z=re.search('[ァ-ヶー][ァ-ヶー・＝=]{2,}',w['x'][:110])
            z=KANA.get(c,z.group(0).strip('・') if z else '')
            if z:en=en+'（'+z+'）'
        nm.append(c+' '+name+('/'+en if '（' in en else ''))
        sec=GICS.get(l['s']) or Y2G.get(s.get('sec')) or 'その他'
    else: sec=l['s'] or 'その他'
    y=ch.get('w') or []
    dy=s.get('dy')
    if dy:
        im=s['po']/s['per']*100 if s.get('po') and s.get('per') else None
        if k=='JP' and ((im and dy>3 and dy>im*1.8) or (not im and dy>6)): dyx.append((c,dy,im and round(im,2)));dy=None
    y1=pc(px,y[0]) if len(y)>=52 else None
    row=[name,sec,i,r(wt,3),r(px,2),pc(px,d[-2]) if len(d)>1 else None,pc(px,d[-6]) if len(d)>5 else None,pc(px,d[-21]) if len(d)>20 else None,r(cap,0),r(s.get('per'),1),r(s.get('pbr'),2) if (s.get('pbr') or 0)>0 and s['pbr']<300 and not (k=='US' and s.get('cur') not in('USD',None)) else None,r(s['roe']*100,1) if s.get('roe') is not None else None,r(dy,2),y1]
    if en and en!=name:row.append(en)
    (jp if k=='JP' else us)[c]=row
    o={}
    if y:o['w']=[r(v,2 if k=='US' else 1) for v in y];o['wd']=ch['wd']
    if ch.get('m') and len(ch['m'])>=15:o['m']=[r(v,2 if k=='US' else 1) for v in ch['m']];o['md']=ch['md']
    if c in DX:o['x']=DX[c]
    elif w:o['x']=trim(w['x']);o['xt']=w['t']
    if s.get('fin') and s['fin'].get('fy'):
        f=s['fin'];o['fin']={q:([r(v,0 if q!='x' and k=='US' else 1) for v in f[q]] if q in('rev','op','ni') else f[q]) for q in ('fy','rev','op','ni','std') if q in f}
    for q,n in (('om',4),('de',1),('hi',2),('lo',2),('tp',2),('po',3)):
        if s.get(q) is not None:o[q]=r(s[q],n)
    for q in ('na','est','lst','mkt','fye','empc','emps','emp','sal','age','web','ceo','addr'):
        if s.get(q):o[q]=s[q]
    if ed(s.get('ear')):o['ear']=ed(s['ear'])
    if o.get('ceo'):o['ceo']=re.sub(r'^(Mr|Ms|Mrs|Dr|Prof|Sir)\.? ','',o['ceo']).replace('\u3000',' ')
    if k=='US' and s.get('cur') in FC and 'fin' in o:o['fin']['cu']=FC[s['cur']]
    if s.get('ind') and s['ind']!='Shell Companies':
        if s['ind'] in IND:o['ind']=IND[s['ind']]
        else:un.add(s['ind'])
    if k=='US' and not o.get('addr'):
        a=', '.join(x for x in (s.get('city'),s.get('st'),s.get('cty')) if x)
        if a:o['addr']=a
    if len(row)<15:row.append(0)
    row+=[ix(k+'i',o.get('ind','')),ix(k+'g',genre(k,c,sec,o.get('ind',''))),TB.get(c,0) if k=='JP' else 0]
    if k=='JP' and c in YU:o['yu']=YU[c]
    if c in P2 and c not in PR:o['p']=P2[c]
    if c in PR:   # 登録銘柄：ページを開いてすぐ出せるよう、説明・製品・優待・高値安値を1つにまとめる
        RD[c]={'p':PR[c]}
        if o.get('x') and k=='JP':RD[c]['d']=o['x']
        for q in ('hi','lo','yu'):
            if q in o:RD[c][q]=o[q]
    D[hs(c)][c]=o
print('miss',len(miss),miss[:40],'unmapped ind',un);print({k:sorted(v.items())[-4:] for k,v in last.items()})
fm=lambda z:(lambda d:f'{d.month}月{d.day}日')(datetime.date.fromisoformat(max(z,key=z.get)))
out=sys.argv[1]+'/';os.makedirs(out,exist_ok=True);j=lambda n,o:(open(out+n+'.json','w',encoding='utf-8').write(json.dumps(o,ensure_ascii=False,separators=(',',':'))),print(n,len(json.dumps(o,ensure_ascii=False,separators=(',',':')).encode()),end=' '))
j('u_jp',{'at':f'{TODAY.year}年{TODAY.month}月{TODAY.day}日','px':fm(last['JP']),'il':IL['JPi'],'gl':IL['JPg'],'s':jp});j('u_us',{'at':f'{TODAY.year}年{TODAY.month}月{TODAY.day}日','px':fm(last['US']),'il':IL['USi'],'gl':IL['USg'],'s':us})
for n in range(40):j(f'ud{n}',{'s':D[n]})
for c in PR:RD.setdefault(c,{'p':PR[c]})
j('rd',{'at':f'{TODAY.year}年{TODAY.month}月{TODAY.day}日','s':RD})
print()
ok=sum(1 for v in list(jp.values())+list(us.values()) if v[4] is not None and v[8] is not None)
print('ok',ok,'/',len(L),'fix',fix,'dyx',len(dyx),'no x',sum(1 for d in D for o in d.values() if 'x' not in o),'unmapped',un)
assert len(L)>2200 and ok>len(L)*.93, '取れた会社が少なすぎる'
json.dump({'at':str(TODAY),'n':len(L),'jp':len(jp),'us':len(us),'pj':fm(last['JP']),'pu':fm(last['US']),'fresh':N},open(out+'meta.json','w'),ensure_ascii=False)

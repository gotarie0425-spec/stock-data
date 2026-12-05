import yfinance as yf
for s in ['^TOPX','^TOPIX','1306.T','NIY=F','NKD=F','^N225','2516.T','^TSEMOTHERS','^N225G','^DJI','^GSPC','^IXIC','^VIX','^N400','^NDX','^SOX']:
    try:
        d=yf.download(s,period='5d',interval='1d',auto_adjust=False,progress=False)
        if hasattr(d.columns,'nlevels') and d.columns.nlevels>1: d.columns=d.columns.get_level_values(0)
        d=d.dropna(subset=['Close'])
        print(s,len(d),float(d['Close'].iloc[-1]) if len(d) else None)
    except Exception as e: print(s,'ERR',str(e)[:80])

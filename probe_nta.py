import requests,io
from openpyxl import load_workbook
H={'User-Agent':'Mozilla/5.0'}
for u in ['https://www.nta.go.jp/publication/statistics/kokuzeicho/minkan/jikeiretsu/xls02/m04.xlsx','https://www.nta.go.jp/publication/statistics/kokuzeicho/minkan/jikeiretsu/xls/m04.xlsx']:
    r=requests.get(u,headers=H,timeout=40);print(u,r.status_code,len(r.content))
    if r.status_code==200:
        wb=load_workbook(io.BytesIO(r.content),data_only=True);print(wb.sheetnames)
        ws=wb[[n for n in wb.sheetnames if '３－８' in n or '3-8' in n or '３-８' in n][0]]
        for row in list(ws.iter_rows(values_only=True))[:12]:print([c for c in row][:14])
        break

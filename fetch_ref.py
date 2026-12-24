"""説明文を自分の言葉で書くための参考（事業概要の英文）を集める。原文は公開しないよう暗号化して保存する。"""
import sys, json, time, re, subprocess
import yfinance as yf
i, n = int(sys.argv[1]), int(sys.argv[2]); T = json.load(open('data/comp/tgt.json'))[i::n]; o = {}
for c in T:
    for k in range(3):
        try:
            q = yf.Ticker(c + '.T' if re.fullmatch(r'\d{3}[0-9A-Z]', c) else c).info
            if q and len(q) > 20: o[c] = (q.get('longBusinessSummary') or '')[:700]; break
        except Exception as e: print(c, repr(e)[:80], flush=True)
        time.sleep(6 * (k + 1))
    time.sleep(.6)
print(len(T), len(o))
json.dump(o, open('/tmp/o.json', 'w'))
subprocess.check_call(['openssl', 'cms', '-encrypt', '-binary', '-aes256', '-outform', 'DER', '-in', '/tmp/o.json', '-out', f'data/comp/refb{i}.enc', 'comp_ref_cert.pem'])

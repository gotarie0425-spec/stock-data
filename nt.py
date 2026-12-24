"""ニュース年表の下書きを、当時の見出しと照らし合わせる（見出しは確認用。暗号化して保存）。"""
import json, sys, time, re, urllib.request, urllib.parse, xml.etree.ElementTree as ET, email.utils, datetime as dt, subprocess
i, n = int(sys.argv[1]), int(sys.argv[2]); T = json.load(open('nt_q.json'))[i::n]; o = {}; bad = 0
for k, q, a, b in T:   # キー, 検索語, 始まり, 終わり
    u = 'https://news.google.com/rss/search?q=' + urllib.parse.quote(f'{q} after:{a} before:{b}') + '&hl=ja&gl=JP&ceid=JP:ja'
    for t in range(3):
        try:
            r = ET.fromstring(urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0', 'Accept-Language': 'ja'}), timeout=25).read())
            L = []
            for it in r.iter('item'):
                L.append([email.utils.parsedate_to_datetime(it.findtext('pubDate')).strftime('%Y-%m-%d'), (it.findtext('title') or '')[:70]])
            o[k] = L[:8]; break
        except Exception as e:
            print(k, repr(e)[:80], flush=True); bad += 1; time.sleep(20 * (t + 1))
    time.sleep(1.1)
print('done', len(o), '/', len(T), 'hit', sum(1 for v in o.values() if v), 'err', bad)
json.dump(o, open('/tmp/o.json', 'w'), ensure_ascii=False)
subprocess.check_call(['openssl', 'cms', '-encrypt', '-binary', '-aes256', '-outform', 'DER', '-in', '/tmp/o.json', '-out', f'nt{i}.enc', 'comp_ref_cert.pem'])

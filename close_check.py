"""平日16時台のはじめに、その日の終値が確定したあとの株価がまだ無ければ「fetch」と出す（live.yml から5分ごとに呼ぶ）。"""
import json, sys, datetime as dt
now = dt.datetime.fromisoformat(sys.argv[1]) if len(sys.argv) > 1 else dt.datetime.utcnow()
at = dt.datetime.fromisoformat((sys.argv[2] if len(sys.argv) > 2 else json.load(open('data/prices.json'))['fetchedAt']).rstrip('Z')[:19])
m = now.hour * 60 + now.minute
ok = now.date().weekday() < 5 and 6 * 60 + 58 <= m <= 7 * 60 + 45 and at < dt.datetime(now.year, now.month, now.day, 6, 55)
print('fetch' if ok else 'skip')

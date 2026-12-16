"""合言葉（IG_TOKEN）の期限を60日のばす。新しい合言葉はファイルに書くだけで、画面には出さない。"""
import json, os, sys, urllib.parse, urllib.request
t = os.environ.get("IG_TOKEN", "").strip()
out = sys.argv[1]
if not t:
    sys.exit("IG_TOKEN がありません")
q = urllib.parse.urlencode({"grant_type": "ig_refresh_token", "access_token": t})
with urllib.request.urlopen("https://graph.instagram.com/refresh_access_token?" + q, timeout=60) as r:
    d = json.loads(r.read().decode())
new = d["access_token"]
print(f"::add-mask::{new}")
with open(out, "w") as fh:
    fh.write(new)
print("期限をのばしました。あと", int(d.get("expires_in", 0)) // 86400, "日")

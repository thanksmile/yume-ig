"""ほかのアカウントの公開投稿を集めて、反応が多い順に並べる（Instagram の business_discovery を使う）。
合言葉は GitHub の Secrets から渡される。結果は research/ に書く（合言葉は書かない）。
  python3 tools/research.py trust_pos irohasystem ...
"""
import datetime, json, os, sys, urllib.parse, urllib.request

API = os.environ.get("IG_API_VERSION", "v23.0")
IG_ID = os.environ.get("IG_ID", "").strip()
TOKEN = os.environ.get("IG_TOKEN", "").strip()
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JST = datetime.timezone(datetime.timedelta(hours=9))
FIELDS = ("business_discovery.username({u}){{username,name,followers_count,media_count,"
          "media.limit(60){{caption,like_count,comments_count,media_type,media_product_type,timestamp,permalink}}}}")


def get(host, params):
    url = f"https://{host}/{API}/{IG_ID}?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"Authorization": f"Bearer {TOKEN}"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"{e.code}: {e.read().decode(errors='replace')[:300]}")


def fetch(u):
    errs = []
    for host in ("graph.facebook.com", "graph.instagram.com"):
        try:
            return get(host, {"fields": FIELDS.format(u=u)})["business_discovery"]
        except Exception as e:  # noqa
            errs.append(f"{host}: {e}")
    raise RuntimeError(" / ".join(errs))


def first_line(c):
    c = (c or "").strip().replace("\r", "")
    line = c.split("\n")[0] if c else ""
    return (line[:40] + "…") if len(line) > 40 else line


def main(users):
    rows, accts, fails = [], [], []
    for u in users:
        try:
            d = fetch(u)
        except Exception as e:
            fails.append((u, str(e)[:300]))
            continue
        fol = d.get("followers_count") or 0
        media = (d.get("media") or {}).get("data", [])
        accts.append((u, fol, d.get("media_count"), len(media)))
        for m in media:
            eng = (m.get("like_count") or 0) + 3 * (m.get("comments_count") or 0)
            rows.append({"user": u, "fol": fol, "eng": eng, "rate": eng / fol * 100 if fol else 0, **m})
    rows.sort(key=lambda r: r["rate"], reverse=True)
    today = datetime.datetime.now(JST).strftime("%Y-%m-%d")
    out = [f"# ほかのアカウントの調べ（{today}）", "",
           "反応＝いいね＋コメント×3。反応率＝反応÷フォロワー数（大きいアカウントと小さいアカウントを同じものさしで比べるため）。",
           "再生数はこの仕組みでは取れないので入っていない。", "", "## アカウント", "",
           "| アカウント | フォロワー | 投稿数 | 調べた数 |", "| --- | --- | --- | --- |"]
    out += [f"| @{a} | {f} | {c} | {n} |" for a, f, c, n in accts]
    if fails:
        out += ["", "## 調べられなかった", ""] + [f"- @{u}: {e}" for u, e in fails]
    out += ["", "## 反応率が高い順（上位40）", "", "| # | アカウント | 日付 | 形 | いいね | コメント | 反応率% | 最初の一行 | URL |",
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
    for i, r in enumerate(rows[:40], 1):
        kind = r.get("media_product_type") or r.get("media_type")
        out.append(f"| {i} | @{r['user']} | {r.get('timestamp','')[:10]} | {kind} | {r.get('like_count')} | {r.get('comments_count')} | "
                   f"{r['rate']:.2f} | {first_line(r.get('caption')).replace('|','/')} | {r.get('permalink','')} |")
    by = {}
    for r in rows:
        k = r.get("media_product_type") or r.get("media_type")
        by.setdefault(k, []).append(r["rate"])
    out += ["", "## 形ごとの平均反応率", "", "| 形 | 本数 | 平均反応率% |", "| --- | --- | --- |"]
    out += [f"| {k} | {len(v)} | {sum(v)/len(v):.2f} |" for k, v in sorted(by.items(), key=lambda x: -sum(x[1])/len(x[1]))]
    os.makedirs(os.path.join(ROOT, "research"), exist_ok=True)
    p = os.path.join(ROOT, "research", f"{today}.md")
    open(p, "w").write("\n".join(out) + "\n")
    print("\n".join(out[:12]))
    print("書きました:", p, "／ 投稿", len(rows), "本")


if __name__ == "__main__":
    main([u.lstrip("@") for u in (sys.argv[1:] or os.environ.get("USERS", "").split())])

"""queue/ の中から、今日（日本時間）の投稿を Instagram に出す。

GitHub Actions から毎日動く。合言葉（IG_TOKEN）は GitHub の Secrets から渡される。
ファイルにもログにも、合言葉は書かない。

  python3 tools/publish.py            今日の分を出す
  python3 tools/publish.py --date 2026-12-17   その日の分を出す（手で動かす時）
  python3 tools/publish.py --dry      出さずに、何を出すかだけ表示
"""
import argparse, datetime, json, os, sys, time, urllib.parse, urllib.request

API = os.environ.get("IG_API_VERSION", "v23.0")
# Instagramログインの合言葉なら graph.instagram.com、統合ログイン（ビジネスポートフォリオ）なら graph.facebook.com
HOSTS = [f"https://{h}/{API}" for h in ("graph.instagram.com", "graph.facebook.com")]
HOST = HOSTS[0]
RUPLOAD = f"https://rupload.facebook.com/ig-api-upload/{API}"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "queue")
STATE = os.path.join(ROOT, "state", "posted.json")
JST = datetime.timezone(datetime.timedelta(hours=9))


def token():
    t = os.environ.get("IG_TOKEN", "").strip()
    if not t:
        sys.exit("IG_TOKEN がありません（GitHub の Secrets に入れてください）")
    return t


def call(method, url, params=None, data=None, headers=None):
    params = dict(params or {})
    h = {"Authorization": f"Bearer {token()}"}
    h.update(headers or {})
    if method == "GET":
        url = url + "?" + urllib.parse.urlencode(params)
        body = None
    elif data is not None:
        body = data
    else:
        body = urllib.parse.urlencode(params).encode()
        h["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=body, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")
        raise RuntimeError(f"{method} {url.split('?')[0]} -> {e.code}: {msg[:500]}")


def raw_url(folder, name):
    repo = os.environ.get("GITHUB_REPOSITORY", "thanksmile/yume-ig")
    branch = os.environ.get("GITHUB_REF_NAME", "main")
    rel = os.path.relpath(os.path.join(folder, name), ROOT).replace(os.sep, "/")
    return f"https://raw.githubusercontent.com/{repo}/{branch}/{urllib.parse.quote(rel)}"


def wait_ready(cid, tries=60):
    for _ in range(tries):
        st = call("GET", f"{HOST}/{cid}", {"fields": "status_code,status"})
        code = st.get("status_code")
        if code == "FINISHED":
            return
        if code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"作成に失敗: {st}")
        time.sleep(10)
    raise RuntimeError("時間内に準備が終わりませんでした")


def publish_reel(ig, folder, post):
    path = os.path.join(folder, post["files"][0])
    size = os.path.getsize(path)
    p = {"media_type": "REELS", "upload_type": "resumable", "caption": post["caption"], "share_to_feed": "true"}
    if post.get("cover"):
        p["cover_url"] = raw_url(folder, post["cover"])
    c = call("POST", f"{HOST}/{ig}/media", p)
    cid = c["id"]
    with open(path, "rb") as fh:
        call("POST", f"{RUPLOAD}/{cid}", data=fh.read(),
             headers={"Authorization": f"OAuth {token()}", "offset": "0", "file_size": str(size),
                      "Content-Type": "application/octet-stream"})
    wait_ready(cid)
    return call("POST", f"{HOST}/{ig}/media_publish", {"creation_id": cid})["id"]


def publish_carousel(ig, folder, post):
    kids = []
    for f in post["files"]:
        k = call("POST", f"{HOST}/{ig}/media", {"image_url": raw_url(folder, f), "is_carousel_item": "true"})
        kids.append(k["id"])
    for k in kids:
        wait_ready(k)
    c = call("POST", f"{HOST}/{ig}/media", {"media_type": "CAROUSEL", "children": ",".join(kids), "caption": post["caption"]})
    wait_ready(c["id"])
    return call("POST", f"{HOST}/{ig}/media_publish", {"creation_id": c["id"]})["id"]


def load_state():
    if os.path.exists(STATE):
        return json.load(open(STATE))
    return {}


def save_state(s):
    os.makedirs(os.path.dirname(STATE), exist_ok=True)
    with open(STATE, "w") as fh:
        json.dump(s, fh, ensure_ascii=False, indent=1, sort_keys=True)


def connect():
    """合言葉の種類に合う場所（graph.instagram.com か graph.facebook.com）を見つける。"""
    global HOST
    ig_id = os.environ.get("IG_ID", "").strip()
    errs = []
    for h in HOSTS:
        HOST = h
        try:
            name = call("GET", f"{HOST}/{ig_id}", {"fields": "username"}).get("username")
            print("つながりました:", name, "（", h.split('/')[2], "）")
            return ig_id
        except RuntimeError as e:
            errs.append(str(e)[:200])
    raise RuntimeError("つながりません: " + " / ".join(errs))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--date")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--check", action="store_true", help="出さずに、つながるかだけ確かめる")
    a = ap.parse_args()
    if a.check:
        connect()
        return
    day = a.date or datetime.datetime.now(JST).strftime("%Y-%m-%d")
    state = load_state()
    todo = []
    if a.date:
        for name in sorted(os.listdir(QUEUE)):
            pj = os.path.join(QUEUE, name, "post.json")
            if os.path.exists(pj) and name not in state and json.load(open(pj))["date"] == day:
                todo.append((name, json.load(open(pj))))
    else:
        # 1日1本。今日もう出していれば何もしない。出せなかった日の分は、古い順に1日1本ずつ出す
        if any(v.get("at", "")[:10] == day for v in state.values()):
            print(f"{day}: 今日の分はもう出しています")
            return
        for name in sorted(os.listdir(QUEUE)):
            pj = os.path.join(QUEUE, name, "post.json")
            if not os.path.exists(pj) or name in state:
                continue
            post = json.load(open(pj))
            if post["date"] <= day:
                todo.append((name, post))
                break
    if not todo:
        print(f"{day}: 出す投稿はありません")
        return
    if a.dry:
        for name, post in todo:
            print("出す予定:", name, post["type"], post["files"])
        return
    ig_id = connect()
    failed = False
    for name, post in todo:
        folder = os.path.join(QUEUE, name)
        try:
            mid = publish_reel(ig_id, folder, post) if post["type"] == "reel" else publish_carousel(ig_id, folder, post)
            state[name] = {"media_id": mid, "at": datetime.datetime.now(JST).isoformat(timespec="minutes")}
            save_state(state)
            print("出しました:", name)
        except Exception as e:  # 1本失敗しても、ほかは続ける
            failed = True
            print("失敗:", name, str(e))
    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()

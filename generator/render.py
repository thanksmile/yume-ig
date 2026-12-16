import os, html, subprocess, sys
from PIL import Image
from playwright.sync_api import sync_playwright
sys.path.insert(0, os.path.dirname(__file__))
from spec import POSTS

BASE = os.path.dirname(os.path.abspath(__file__))
SRC = f"{BASE}/src"
OUT = f"{BASE}/out"
TMP = f"{BASE}/tmp"
os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
FONT = f"file://{BASE}/node_modules/@fontsource/noto-serif-jp"
BRAND = "夜の夢レジ｜完全フルオーダーPOS"

def br(t):
    return html.escape(t).replace("\n", "<br>")

def crop(img, box, key):
    p = f"{TMP}/{key}.png"
    im = Image.open(f"{SRC}/{img}").convert("RGB")
    w, h = im.size
    x0, y0, x1, y1 = box
    im.crop((int(x0*w), int(y0*h), int(x1*w), int(y1*h))).save(p)
    return "file://" + p

HEAD = f"""<!doctype html><html><head><meta charset=utf-8>
<link rel=stylesheet href="{FONT}/400.css"><link rel=stylesheet href="{FONT}/700.css"><link rel=stylesheet href="{FONT}/900.css">
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
body{{font-family:'Noto Serif JP',serif;font-feature-settings:'palt';-webkit-font-smoothing:antialiased}}
</style>"""

REEL_CSS = """<style>
.f{width:1080px;height:1920px;position:relative;overflow:hidden;color:#fff;
 background:radial-gradient(ellipse 900px 700px at 50% 38%,rgba(201,168,106,.20),transparent 70%),
 radial-gradient(ellipse 1200px 900px at 50% 110%,rgba(120,70,30,.35),transparent 70%),#0d0a08}
.f:before{content:'';position:absolute;inset:44px;border:1.5px solid rgba(201,168,106,.45)}
.f:after{content:'';position:absolute;inset:58px;border:1px solid rgba(201,168,106,.18)}
.c{position:absolute;left:90px;right:90px;top:250px;bottom:420px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;z-index:2}
.sm{color:#d9b97a;font-size:46px;font-weight:700;letter-spacing:.06em;margin-bottom:46px}
.big{font-size:100px;font-weight:900;line-height:1.38;letter-spacing:.02em;text-shadow:0 4px 30px rgba(0,0,0,.6)}
.big.m{font-size:86px}
.sub{color:#e9dcc3;font-size:46px;line-height:1.6;margin-top:50px;font-weight:400}
.rule{width:180px;height:2px;background:linear-gradient(90deg,transparent,#c9a86a,transparent);margin:46px auto}
.cap{font-size:62px;font-weight:900;line-height:1.4;margin-bottom:54px}
.shot{width:920px;max-height:1010px;object-fit:cover;object-position:top;border-radius:30px;border:3px solid #c9a86a;box-shadow:0 30px 80px rgba(0,0,0,.7)}
.lab{color:#d9b97a;font-size:110px;font-weight:900;margin-bottom:30px}
.pill{display:inline-block;background:linear-gradient(180deg,#e2c487,#b8914f);color:#1a120b;font-size:40px;font-weight:700;padding:26px 50px;border-radius:999px;margin-top:70px;line-height:1.4}
.ft{position:absolute;left:0;right:0;bottom:150px;text-align:center;color:#c9a86a;font-size:34px;letter-spacing:.12em;z-index:2}
</style>"""

def reel_scene(sc, key):
    k = sc[0]
    if k == "hook":
        inner = (f"<div class=sm>{br(sc[2])}</div>" if sc[2] else "") + f"<div class=big>{br(sc[1])}</div>"
    elif k == "text":
        inner = f"<div class='big m'>{br(sc[1])}</div>" + (f"<div class=rule></div><div class=sub>{br(sc[2])}</div>" if sc[2] else "")
    elif k == "shot":
        inner = f"<div class=cap>{br(sc[3])}</div><img class=shot src='{crop(sc[1], sc[2], key)}'>"
    elif k == "step":
        inner = f"<div class=lab>{br(sc[1])}</div><div class=big>{br(sc[2])}</div>" + (f"<div class=pill>{br(sc[3])}</div>" if sc[3] else "")
    elif k == "cta":
        inner = f"<div class='big m'>{br(sc[1])}</div><div class=pill>{br(sc[2])}</div>"
    return HEAD + REEL_CSS + f"</head><body><div class=f><div class=c>{inner}</div><div class=ft>{BRAND}</div></div></body></html>"

CAR_CSS = """<style>
.f{width:1080px;height:1350px;position:relative;overflow:hidden;background:#f6efe4;color:#3b2516}
.f:before{content:'';position:absolute;inset:36px;border:2px solid #b08a58}
.f:after{content:'';position:absolute;inset:48px;border:1px solid rgba(176,138,88,.45)}
.hd{position:absolute;top:84px;left:0;right:0;text-align:center;color:#8a5a33;font-size:30px;letter-spacing:.18em;font-weight:700;z-index:2}
.hd:after{content:'';display:block;width:120px;height:2px;background:#b08a58;margin:18px auto 0}
.c{position:absolute;left:110px;right:110px;top:190px;bottom:170px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;z-index:2}
.t{font-size:84px;font-weight:900;line-height:1.4;color:#5a321a}
.s{font-size:36px;color:#8a5a33;margin-top:56px;line-height:1.6}
.num{width:150px;height:150px;border-radius:50%;background:#6b3f22;color:#f6e7cf;font-size:80px;font-weight:900;display:flex;align-items:center;justify-content:center;margin-bottom:50px}
.pt{font-size:72px;font-weight:900;color:#5a321a;line-height:1.35}
.pb{font-size:44px;line-height:1.7;margin-top:46px;color:#3b2516}
.ct{font-size:58px;font-weight:900;color:#5a321a;margin-bottom:50px}
ul{list-style:none;text-align:left;width:100%}
li{font-size:38px;line-height:1.45;padding:20px 0 20px 76px;position:relative;border-bottom:1px dashed #c9ae86}
li:before{content:'';position:absolute;left:6px;top:24px;width:40px;height:40px;border:3px solid #6b3f22;border-radius:8px;background:#fff}
li:after{content:'';position:absolute;left:18px;top:28px;width:13px;height:24px;border:solid #b8452e;border-width:0 6px 6px 0;transform:rotate(45deg)}
.shot{max-width:700px;max-height:860px;border-radius:24px;border:3px solid #b08a58;box-shadow:0 20px 50px rgba(60,30,10,.25)}
.lb{font-size:52px;font-weight:700;color:#8a5a33}
.bv{font-size:124px;font-weight:900;color:#5a321a;margin:26px 0;line-height:1.2}
.pg{position:absolute;bottom:92px;left:0;right:0;text-align:center;color:#a07a4e;font-size:28px;letter-spacing:.1em;z-index:2}
.dark{background:radial-gradient(ellipse 800px 600px at 50% 40%,rgba(201,168,106,.22),transparent 70%),#0d0a08;color:#fff}
.dark:before{border-color:rgba(201,168,106,.55)} .dark:after{border-color:rgba(201,168,106,.2)}
.dark .hd{color:#c9a86a} .dark .t{color:#fff;font-size:76px} .dark .s{color:#e9dcc3}
.pill{display:inline-block;background:linear-gradient(180deg,#e2c487,#b8914f);color:#1a120b;font-size:36px;font-weight:700;padding:24px 46px;border-radius:999px;margin-top:64px}
</style>"""

def car_slide(sl, key, i, n):
    k = sl[0]; dark = False
    if k == "cover":
        inner = f"<div class=t>{br(sl[1])}</div><div class=s>{br(sl[2])}</div>"
    elif k == "point":
        inner = f"<div class=num>{sl[1]}</div><div class=pt>{br(sl[2])}</div><div class=pb>{br(sl[3])}</div>"
    elif k == "check":
        inner = f"<div class=ct>{br(sl[1])}</div><ul>" + "".join(f"<li>{html.escape(x)}</li>" for x in sl[2]) + "</ul>"
    elif k == "shotslide":
        inner = f"<div class=ct>{br(sl[1])}</div><img class=shot src='{crop(sl[2], sl[3], key)}'>"
    elif k == "big":
        inner = f"<div class=lb>{br(sl[1])}</div><div class=bv>{br(sl[2])}</div><div class=s>{br(sl[3])}</div>"
    elif k == "end":
        dark = True
        inner = f"<div class=t>{br(sl[1])}</div><div class=pill>{br(sl[2])}</div><div class=s>プロフィールのリンクから</div>"
    pg = "スワイプ →" if i == 0 else f"{i+1} / {n}"
    return HEAD + CAR_CSS + f"</head><body><div class='f{' dark' if dark else ''}'><div class=hd>夜の夢レジ</div><div class=c>{inner}</div><div class=pg>{pg}</div></div></body></html>"

def shoot(page, htmlstr, path, w, h):
    hp = f"{TMP}/page.html"
    open(hp, "w").write(htmlstr)
    page.set_viewport_size({"width": w, "height": h})
    page.goto("file://" + hp)
    page.evaluate("document.fonts.ready")
    page.wait_for_timeout(150)
    page.screenshot(path=path, clip={"x": 0, "y": 0, "width": w, "height": h})

def make_reel(frames, out, durs):
    # each scene shown dur seconds, 0.4s fade between
    T = 0.4
    inp = []
    for f, d in zip(frames, durs):
        inp += ["-loop", "1", "-t", str(d), "-i", f]
    fc = []; prev = "[0:v]"; off = 0
    for i in range(1, len(frames)):
        off += durs[i-1] - T
        lab = f"[v{i}]"
        fc.append(f"{prev}[{i}:v]xfade=transition=fade:duration={T}:offset={off:.2f}{lab}")
        prev = lab
    fc.append(f"{prev}format=yuv420p,fps=30[out]")
    cmd = ["ffmpeg", "-y", "-loglevel", "error"] + inp + ["-f", "lavfi", "-t", str(sum(durs)-T*(len(frames)-1)), "-i", "anullsrc=r=44100:cl=stereo",
           "-filter_complex", ";".join(fc), "-map", "[out]", "-map", f"{len(frames)}:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
           "-c:a", "aac", "-shortest", "-movflags", "+faststart", out]
    subprocess.run(cmd, check=True)

if __name__ == "__main__":
    only = set(sys.argv[1:])
    with sync_playwright() as p:
        b = p.chromium.launch(); page = b.new_page()
        for po in POSTS:
            if only and po["slug"] not in only: continue
            d = f"{OUT}/{po['slug']}"; os.makedirs(d, exist_ok=True)
            if po["type"] == "reel":
                frames = []
                for j, sc in enumerate(po["scenes"]):
                    fp = f"{d}/scene{j+1}.png"
                    shoot(page, reel_scene(sc, f"{po['slug']}_{j}"), fp, 1080, 1920)
                    frames.append(fp)
                durs = [2.6] + [3.0]*(len(frames)-2) + [3.6]
                make_reel(frames, f"{d}/{po['slug']}.mp4", durs)
                os.replace(frames[0], f"{d}/cover.png")
                frames[0] = f"{d}/cover.png"
                for j, f in enumerate(frames[1:]): os.replace(f, f"{TMP}/{po['slug']}_scene{j+2}.png")
            else:
                n = len(po["slides"])
                for j, sl in enumerate(po["slides"]):
                    shoot(page, car_slide(sl, f"{po['slug']}_{j}", j, n), f"{d}/{j+1:02d}.png", 1080, 1350)
            print("done", po["slug"])
        b.close()

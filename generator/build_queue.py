"""render.py で作った out/ を、自動投稿の queue/ に並べる。
使い方: python3 generator/build_queue.py <out のフォルダ> <captions のファイル>
"""
import importlib.util, json, os, shutil, sys
from PIL import Image

sys.path.insert(0, os.path.dirname(__file__))
from spec import POSTS  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE = os.path.join(ROOT, "queue")


def jpg(src, dst):
    Image.open(src).convert("RGB").save(dst, "JPEG", quality=92)


def main(out_dir, cap_file):
    spec = importlib.util.spec_from_file_location("caps", cap_file)
    caps = importlib.util.module_from_spec(spec); spec.loader.exec_module(caps)
    for po in POSTS:
        n = po["no"]
        d = os.path.join(QUEUE, f"{caps.DATES[n]}_{po['slug']}")
        os.makedirs(d, exist_ok=True)
        src = os.path.join(out_dir, po["slug"])
        files = []
        if po["type"] == "reel":
            shutil.copy(os.path.join(src, f"{po['slug']}.mp4"), os.path.join(d, "reel.mp4"))
            jpg(os.path.join(src, "cover.png"), os.path.join(d, "cover.jpg"))
            files = ["reel.mp4"]
        else:
            for f in sorted(x for x in os.listdir(src) if x.endswith(".png")):
                name = f.replace(".png", ".jpg")
                jpg(os.path.join(src, f), os.path.join(d, name))
                files.append(name)
        post = {"date": caps.DATES[n], "time": "13:00", "type": po["type"], "title": po["title"],
                "files": files, "caption": caps.CAPTIONS[n]}
        if po["type"] == "reel":
            post["cover"] = "cover.jpg"
        with open(os.path.join(d, "post.json"), "w") as fh:
            json.dump(post, fh, ensure_ascii=False, indent=1)
        print("queued", d)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])

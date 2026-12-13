"""Build the gallery from works.json, optionally verifying the web exports."""
from pathlib import Path
import argparse, hashlib, json, re, subprocess

ROOT = Path(__file__).resolve().parents[1]
SITE = "https://47.76.25.13/portfolio/"


def require(ok, message):
    if not ok:
        raise SystemExit(message)


def verify_video(path, work, original=False, audio=True):
    require(path.is_file(), f"Missing {path}")
    if original:
        require(hashlib.sha256(path.read_bytes()).hexdigest() == work["sha256"],
                f"Original file hash mismatch in {path}")
    cmd = ["ffprobe", "-v", "error", "-show_streams", "-of", "json", str(path)]
    streams = json.loads(subprocess.check_output(cmd))["streams"]
    video, = [s for s in streams if s["codec_type"] == "video"]
    require(len([s for s in streams if s["codec_type"] == "audio"]) == int(audio),
            f"Unexpected audio in {path}")
    w, h = video["width"], video["height"]
    if original:
        require((w, h) == (work["width"], work["height"]), f"Wrong resolution in {path}")
    require(abs(w * work["height"] / work["width"] - h) <= 1, f"Wrong aspect in {path}")
    require(abs(float(video["duration"]) - work["seconds"]) < 0.05, f"Wrong time in {path}")


def render(works, media):
    lines = ["# AI Muses　·　AI 缪斯", "",
             "一颗星落进她的眼睛，另一颗落在雨后的天台。", "",
             f"[个人实验室]({SITE}#playground)　/　高明翰的 AI 拟人短片与动态壁纸", ""]
    for key in ["folder", "slug", "bvid"]:
        values = [w[key] for w in works if key != "bvid" or not w.get("gallery_only")]
        require(len(set(values)) == len(values), "Duplicate " + key)
    for item in works:
        folder, slug = item["folder"], item["slug"]
        require(re.fullmatch(r"characters/[a-z0-9-]+/[a-z0-9-]+", folder), folder)
        require(re.fullmatch(r"[a-z0-9-]+", slug), slug)
        require((ROOT / folder / "README.md").is_file(), "Missing notes for " + folder)
        cover = ROOT / folder / "cover.jpg"
        require(cover.is_file() and 0 < cover.stat().st_size < 500000, "Check " + str(cover))
        if item.get("gallery_only"):
            lines.extend([f"## {item['title']}　·　{item['name']}", "",
                          f"[![{item['alt']}]({folder}/cover.jpg)]({folder}/)", "",
                          item["caption"], "",
                          f"**[作品介绍]({folder}/)**　·　{item['seconds']} 秒　·　{item['audio']}", ""])
            continue
        bv = item["bvid"]
        require(re.fullmatch(r"BV[0-9A-Za-z]{10}", bv), bv)
        require(re.fullmatch(r"[a-f0-9]{64}", item["sha256"]), slug + " needs a SHA-256")
        if media:
            path = media / slug
            require((path / "index.html").is_file(), "Missing player for " + slug)
            require((path / "cover.jpg").read_bytes() == cover.read_bytes(), "Cover mismatch for " + slug)
            verify_video(path / (slug + ".mp4"), item, original=True)
            verify_video(path / "loop.mp4", item, audio=False)
            verify_video(path / "stream.mp4", item)
        url = SITE + slug + "/"
        lines.extend([f"## {item['title']}　·　{item['name']}", "",
                      f"[![{item['alt']}]({folder}/cover.jpg)]({url})", "",
                      item["caption"], "",
                      f"**[播放 {item['seconds']} 秒 · {item['audio']}]({url})**　"
                      f"[原画 {item['width']} × {item['height']}]({url}{slug}.mp4)　"
                      f"[哔哩哔哩](https://www.bilibili.com/video/{bv}/)　"
                      f"[角色与作品]({folder}/)", ""])
    lines.extend(["---", "", "个人非商业创作，含 AI 生成画面。角色为非官方拟人想象。", "",
                  "[素材与署名](NOTICE.md)　·　[作品归档方法](workflows/publishing.md)", ""])
    return "\n".join(lines)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check", action="store_true", help="Verify README without writing")
    p.add_argument("--media", type=Path, help="Directory containing the web players and MP4s")
    p.add_argument("--export-site", type=Path, help="Write a TypeScript list for the portfolio")
    args = p.parse_args()
    works = json.loads((ROOT / "works.json").read_text(encoding="utf-8"))
    text = render(works, args.media)
    readme = ROOT / "README.md"
    if args.check:
        require(readme.read_text(encoding="utf-8") == text, "Run python3 tools/gallery.py to update README.md")
    else:
        readme.write_text(text, encoding="utf-8")
    if args.export_site:
        fields = ("slug", "name", "title", "width", "height", "seconds", "audio")
        rows = [{k: w[k] for k in fields} for w in works if not w.get("gallery_only")]
        out = json.dumps(rows, ensure_ascii=False, indent=2)
        args.export_site.write_text("// Generated from AI-Muses/works.json by tools/gallery.py\nexport const works = " +
                                    out + " as const;\n", encoding="utf-8")
    print(f"OK · {len(works)} works")


if __name__ == "__main__":
    main()

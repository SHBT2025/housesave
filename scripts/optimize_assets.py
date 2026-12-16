"""Convert the Blender-baked PNG masters into compact WebP files used at runtime.

    public/assets/textures/<set>_<kind>.png  ->  <set>_<kind>.webp   (same resolution, lossy WebP)
    public/assets/thumbs/<key>.png           ->  <key>.webp          (resized to 256 px, alpha kept)

The PNG masters are deleted so the repository / Pages bundle only ships the small WebP files.
Runs automatically at the end of `npm run assets`; can also be run alone:  npm run assets:optimize
"""
import os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TEX_DIR = os.path.join(ROOT, "public", "assets", "textures")
THUMB_DIR = os.path.join(ROOT, "public", "assets", "thumbs")

# albedo keeps the richest colour detail; rough maps are low-frequency; normal maps are noisy, so a slightly higher quality keeps the relief clean
TEX_QUALITY = {"albedo": 82, "rough": 72, "normal": 86}
THUMB_SIZE = 256
THUMB_QUALITY = 80


def webp_name(png_name):
    return os.path.splitext(png_name)[0] + ".webp"


def convert_dir(folder, quality_for, resize=None):
    n = 0
    before = after = 0
    for fn in sorted(os.listdir(folder)):
        if not fn.lower().endswith(".png"):
            continue
        src = os.path.join(folder, fn)
        dst = os.path.join(folder, webp_name(fn))
        before += os.path.getsize(src)
        with Image.open(src) as im:
            if resize and im.size != (resize, resize):
                im = im.resize((resize, resize), Image.LANCZOS)
            alpha = im.mode in ("RGBA", "LA") or "transparency" in im.info
            im = im.convert("RGBA" if alpha else "RGB")
            im.save(dst, "WEBP", quality=quality_for(fn), method=6)
        after += os.path.getsize(dst)
        n += 1
        os.remove(src)
        print(f"  {os.path.basename(folder)}/{fn} -> {webp_name(fn)}  {os.path.getsize(dst) / 1024:.0f} KB")
    return n, before, after


def main():
    folders = [d for d in (TEX_DIR, THUMB_DIR) if os.path.isdir(d)]
    if not folders:
        raise SystemExit("assets folders not found under " + ROOT)
    if not any(f.lower().endswith(".png") for d in folders for f in os.listdir(d)):
        print("[optimize] no PNG masters found; WebP files already in place")
        return

    def tex_quality(fn):
        stem = os.path.splitext(fn)[0]
        for kind, q in TEX_QUALITY.items():
            if stem.endswith("_" + kind):
                return q
        return 82

    stats = []
    if os.path.isdir(TEX_DIR):
        stats.append(("textures",) + convert_dir(TEX_DIR, tex_quality))
    if os.path.isdir(THUMB_DIR):
        stats.append(("thumbs",) + convert_dir(THUMB_DIR, lambda fn: THUMB_QUALITY, resize=THUMB_SIZE))
    for name, n, b, a in stats:
        print(f"[optimize] {name}: {n} files  {b / 1048576:.1f} MB -> {a / 1048576:.2f} MB")
    print(f"[optimize] total: {sum(s[2] for s in stats) / 1048576:.1f} MB -> {sum(s[3] for s in stats) / 1048576:.2f} MB")


if __name__ == "__main__":
    main()

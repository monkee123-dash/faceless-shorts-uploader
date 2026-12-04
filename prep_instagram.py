"""Make a ready-to-post Instagram handoff folder from a queue folder.

Usage: python prep_instagram.py queue/<charts|paradox>/<slug> <out_dir>
Creates <out_dir>/<slug>/ with video.mp4 and caption.txt (caption only, ready to copy).
Add the trending sound in the Instagram app, paste the caption, post.
"""
import re, shutil, sys
from pathlib import Path

src, out = Path(sys.argv[1]), Path(sys.argv[2])
post = (src / "post.md").read_text()
ig = post.split("## Instagram", 1)
if len(ig) < 2:
    sys.exit("no Instagram section in post.md")
m = re.search(r"Caption:\s*```\n(.*?)\n```", ig[1], re.S)
if not m:
    sys.exit("no Instagram caption found")
dest = out / src.name
dest.mkdir(parents=True, exist_ok=True)
shutil.copy2(src / "video.mp4", dest / "video.mp4")
(dest / "caption.txt").write_text(m.group(1).strip() + "\n")
print(f"Ready: {dest}")

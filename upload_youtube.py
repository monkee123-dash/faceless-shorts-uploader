"""Upload one queued video to YouTube (private by default).

Usage: python upload_youtube.py queue/<charts|paradox>/<slug> [--privacy private|unlisted|public]
Folder must hold video.mp4 and post.md (same format as the pipeline's post.md).
Secrets (env): YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET,
YOUTUBE_REFRESH_TOKEN_CHARTS, YOUTUBE_REFRESH_TOKEN_PARADOX.
"""
import argparse, json, os, re, sys
from pathlib import Path
import requests

def block_after(text, label):
    m = re.search(rf"{label}:\s*```\n(.*?)\n```", text, re.S)
    return m.group(1).strip() if m else ""

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    a = ap.parse_args()
    folder = Path(a.folder)
    brand = folder.parent.name.upper()
    if brand not in ("CHARTS", "PARADOX"):
        sys.exit("folder must be queue/<charts|paradox>/<slug>")
    post = (folder / "post.md").read_text()
    yt = post.split("## Instagram")[0]
    title, desc = block_after(yt, "Title"), block_after(yt, "Description")
    tags = [t.strip() for t in block_after(yt, r"Tags[^:]*").split(",") if t.strip()]
    if not title:
        sys.exit("no YouTube title found in post.md")
    tok = requests.post("https://oauth2.googleapis.com/token", data={
        "client_id": os.environ["YOUTUBE_CLIENT_ID"],
        "client_secret": os.environ["YOUTUBE_CLIENT_SECRET"],
        "refresh_token": os.environ[f"YOUTUBE_REFRESH_TOKEN_{brand}"],
        "grant_type": "refresh_token"}, timeout=30)
    tok.raise_for_status()
    h = {"Authorization": f"Bearer {tok.json()['access_token']}"}
    video = folder / "video.mp4"
    meta = {"snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "27"},
            "status": {"privacyStatus": a.privacy, "selfDeclaredMadeForKids": False}}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        headers={**h, "Content-Type": "application/json", "X-Upload-Content-Type": "video/mp4",
                 "X-Upload-Content-Length": str(video.stat().st_size)}, data=json.dumps(meta), timeout=60)
    r.raise_for_status()
    with open(video, "rb") as f:
        up = requests.put(r.headers["Location"], data=f, headers={**h, "Content-Type": "video/mp4"}, timeout=600)
    up.raise_for_status()
    print(f"Uploaded ({a.privacy}): https://youtube.com/shorts/{up.json()['id']}")

main()

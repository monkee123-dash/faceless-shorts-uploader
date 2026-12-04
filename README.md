# faceless-shorts-uploader
Uploads finished Shorts to YouTube from GitHub Actions. Nothing runs without your approval click.

1. Put `video.mp4` + `post.md` in `queue/<charts|paradox>/<slug>/`.
2. Actions > Upload to YouTube > Run workflow (folder path, privacy).
3. Approve the run (environment `youtube-approval`). The video uploads private by default.

Setup (once): add repo secrets YOUTUBE_CLIENT_ID, YOUTUBE_CLIENT_SECRET, YOUTUBE_REFRESH_TOKEN_CHARTS, YOUTUBE_REFRESH_TOKEN_PARADOX; create environment `youtube-approval` with yourself as required reviewer.
Instagram: not automated (no trending sounds via API). `python prep_instagram.py queue/<brand>/<slug> <out_dir>` makes a folder with video.mp4 + caption.txt to drop in iCloud; add the sound in the app, paste the caption, post.

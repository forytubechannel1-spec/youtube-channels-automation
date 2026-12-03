# Automation Guide — Running Both Channels

## 1. Local Draft Pipeline
Use `pipeline/generate_content_pack.py` to scaffold a new dated draft folder (`script.md` + `metadata.json` + topic log):

```powershell
python pipeline/generate_content_pack.py --channel history-facts --format short --topic "The Antikythera Mechanism"
python pipeline/generate_content_pack.py --channel ai-news --format long --topic "Top AI Releases This Week"
```

## 2. Recurring Content Generation (Antigravity `/schedule`)
Run `/schedule` in Antigravity to automatically research trending AI news / historical facts, generate scripts, and create thumbnail images on a daily or weekly cadence.

## 3. Automated YouTube Uploads (YouTube Data API v3)
To upload videos automatically without browser clicks:
1. Go to **Google Cloud Console** (`console.cloud.google.com`) under `forytubechannel1@gmail.com`.
2. Create a project and enable **YouTube Data API v3**.
3. Create **OAuth 2.0 Client ID** credentials (Desktop app) and download `client_secret.json` into `pipeline/` (keep it private, never commit it).
4. Use `google-api-python-client` + `google-auth-oauthlib` to upload `final_video.mp4` + `metadata.json` as `private` or `scheduled` drafts.

"""
Automated YouTube Data API v3 uploader for The Fact Ledger & Neural Brief.

Setup:
1. Download OAuth 2.0 Desktop client credentials from Google Cloud Console
   and save as: pipeline/client_secret.json
2. First run for each channel opens a browser OAuth prompt so you can select
   that specific Brand Channel and save its token in pipeline/tokens/.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
PIPELINE_DIR = Path(__file__).resolve().parent
CLIENT_SECRET = PIPELINE_DIR / "client_secret.json"
TOKENS_DIR = PIPELINE_DIR / "tokens"

CATEGORY_IDS = {
    "history-facts": "27",  # Education
    "ai-news": "28",        # Science & Technology
    "urdu-history": "27",   # Education
    "urdu-ai": "28",        # Science & Technology
    "multiverse": "24",     # Entertainment
}

CLIENT_SECRETS_MAP = {
    "history-facts": PIPELINE_DIR / "client_secret.json",
    "ai-news": PIPELINE_DIR / "client_secret.json",
    "urdu-history": PIPELINE_DIR / "client_secret_urdu.json",
    "urdu-ai": PIPELINE_DIR / "client_secret_urdu.json",
    "multiverse": PIPELINE_DIR / "client_secret_multiverse.json",
}


def get_youtube_service(channel_key: str):
    client_secret_path = CLIENT_SECRETS_MAP.get(channel_key, CLIENT_SECRET)
    if not client_secret_path.exists():
        raise FileNotFoundError(
            f"Missing {client_secret_path}. Download your OAuth 2.0 Desktop client JSON "
            f"from Google Cloud Console and save it as {client_secret_path.name}."
        )

    TOKENS_DIR.mkdir(parents=True, exist_ok=True)
    token_path = TOKENS_DIR / f"{channel_key}.json"
    creds = None

    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file(str(client_secret_path), SCOPES)
            creds = flow.run_local_server(port=0)
        token_path.write_text(creds.to_json(), encoding="utf-8")

    return build("youtube", "v3", credentials=creds)


def upload_video(
    channel_key: str,
    video_path: Path,
    title: str,
    description: str,
    tags: list[str],
    privacy_status: str = "private",
    publish_at: str | None = None,
    thumbnail_path: Path | None = None,
) -> tuple[str, str, str | None]:
    youtube = get_youtube_service(channel_key)

    def _do_insert(p_status: str, p_at: str | None) -> dict:
        status_body: dict[str, str] = {"privacyStatus": p_status}
        if p_at:
            status_body["privacyStatus"] = "private"
            status_body["publishAt"] = p_at

        body = {
            "snippet": {
                "title": title[:100],
                "description": description[:5000],
                "tags": tags,
                "categoryId": CATEGORY_IDS.get(channel_key, "22"),
            },
            "status": status_body,
        }
        media = MediaFileUpload(str(video_path), chunksize=-1, resumable=True)
        request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)
        resp = None
        while resp is None:
            status, resp = request.next_chunk()
            if status:
                print(f"Upload progress: {int(status.progress() * 100)}%", flush=True)
        return resp

    try:
        response = _do_insert(privacy_status, publish_at)
    except Exception as exc:
        err_str = str(exc)
        if "uploadLimitExceeded" in err_str or "quotaExceeded" in err_str:
            raise
        if publish_at or privacy_status == "public":
            print(f"Public/scheduled upload rejected ({exc}); falling back to private...", flush=True)
            response = _do_insert("private", None)
        else:
            raise

    video_id = response["id"]
    actual_privacy = response.get("status", {}).get("privacyStatus", privacy_status)
    actual_publish_at = response.get("status", {}).get("publishAt")
    print(f"Uploaded video ID: {video_id} (privacy={actual_privacy}, publishAt={actual_publish_at})", flush=True)

    if thumbnail_path and thumbnail_path.exists():
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(str(thumbnail_path)),
            ).execute()
            print(f"Uploaded thumbnail: {thumbnail_path}", flush=True)
        except Exception as exc:
            print(f"Warning: could not set custom thumbnail (enable Intermediate Features/phone verification): {exc}", flush=True)

    return video_id, actual_privacy, actual_publish_at


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload a video to YouTube via Data API v3.")
    parser.add_argument("--channel", choices=CATEGORY_IDS.keys(), required=True)
    parser.add_argument("--video", required=True, type=Path)
    parser.add_argument("--metadata", type=Path, help="Optional metadata.json file")
    parser.add_argument("--title", help="Video title (overrides metadata.json)")
    parser.add_argument("--description", help="Video description (overrides metadata.json)")
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    parser.add_argument("--publish-at", help="Optional ISO-8601 UTC timestamp, e.g. 2026-12-05T15:00:00Z")
    parser.add_argument("--thumbnail", type=Path, help="Optional thumbnail image path")
    args = parser.parse_args()

    meta = json.loads(args.metadata.read_text(encoding="utf-8")) if args.metadata else {}
    title = args.title or meta.get("title") or args.video.stem
    description = args.description or meta.get("description") or title
    tags = meta.get("tags", [])

    upload_video(
        channel_key=args.channel,
        video_path=args.video,
        title=title,
        description=description,
        tags=tags,
        privacy_status=args.privacy,
        publish_at=args.publish_at,
        thumbnail_path=args.thumbnail,
    )


if __name__ == "__main__":
    main()

"""
Upload the next N un-uploaded videos from both channels' videos/ folders,
respecting YouTube Data API daily quota (default max 6/day across project).
Tracks uploaded files in pipeline/uploaded_log.json to prevent duplicates.
"""

from __future__ import annotations

import argparse
import json
import smtplib
from email.message import EmailMessage
from pathlib import Path

from upload_youtube import upload_video

PIPELINE_DIR = Path(__file__).resolve().parent
BASE_DIR = PIPELINE_DIR.parent
LOG_PATH = PIPELINE_DIR / "uploaded_log.json"
EMAIL_CONFIG_PATH = PIPELINE_DIR / "email_config.json"


def load_log() -> dict[str, str]:
    if LOG_PATH.exists():
        return json.loads(LOG_PATH.read_text(encoding="utf-8"))
    return {}


def save_log(log: dict[str, str]) -> None:
    LOG_PATH.write_text(json.dumps(log, indent=2), encoding="utf-8")


def send_email_notification(uploaded_items: list[dict[str, str]]) -> None:
    if not uploaded_items or not EMAIL_CONFIG_PATH.exists():
        return
    cfg = json.loads(EMAIL_CONFIG_PATH.read_text(encoding="utf-8"))
    app_password = cfg.get("app_password", "").strip()
    if not app_password:
        print("Skipping email notification: app_password not set in pipeline/email_config.json.", flush=True)
        return

    sender = cfg["sender_email"]
    recipient = cfg["recipient_email"]

    lines = [
        "Hi Robert,",
        "",
        f"Your automated YouTube pipeline is uploading/has uploaded a new batch of {len(uploaded_items)} Shorts!",
        "Please open YouTube Studio and set these videos to Public (or Schedule them):",
        "",
    ]
    for item in uploaded_items:
        lines.append(
            f"- [{item['channel']}] {item['title']}\n"
            f"  YouTube Studio: https://studio.youtube.com/video/{item['video_id']}/edit"
        )
    lines.extend(["", "— Your YouTube Automation Pipeline"])

    msg = EmailMessage()
    msg["Subject"] = f"YouTube Batch Uploaded ({len(uploaded_items)} New Shorts) — Action Needed: Make Public"
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content("\n".join(lines))

    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(sender, app_password)
        smtp.send_message(msg)
    print(f"Email notification sent to {recipient}.", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Upload next batch of Shorts within daily API quota.")
    parser.add_argument("--per-channel", type=int, default=3, help="Max uploads per channel (3+3 = 6/day)")
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default="private")
    args = parser.parse_args()

    log = load_log()
    total_uploaded = 0
    uploaded_items: list[dict[str, str]] = []

    for channel_key in ["history-facts", "ai-news"]:
        vid_dir = BASE_DIR / channel_key / "videos"
        meta_files = sorted(vid_dir.glob("*.metadata.json"))
        count = 0

        for mf in meta_files:
            if count >= args.per_channel:
                break
            meta = json.loads(mf.read_text(encoding="utf-8"))
            raw_name = Path(meta["video_file"].replace("\\", "/")).name
            video_path = Path(meta["video_file"])
            if not video_path.exists():
                video_path = vid_dir / raw_name
            key = f"{channel_key}/{video_path.name}"
            if key in log or not video_path.exists():
                continue

            print(f"Uploading {key}...", flush=True)
            vid_id = upload_video(
                channel_key=channel_key,
                video_path=video_path,
                title=meta["title"],
                description=meta["description"],
                tags=meta.get("tags", []),
                privacy_status=args.privacy,
            )
            log[key] = vid_id
            save_log(log)
            uploaded_items.append(
                {
                    "channel": channel_key,
                    "title": meta["title"],
                    "video_id": vid_id,
                }
            )
            count += 1
            total_uploaded += 1

    if uploaded_items:
        send_email_notification(uploaded_items)
    print(f"Batch complete. Uploaded {total_uploaded} videos.", flush=True)


if __name__ == "__main__":
    main()

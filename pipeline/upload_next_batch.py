"""
Upload the next N un-uploaded videos from both channels' videos/ folders,
respecting YouTube Data API daily quota (default max 6/day across project).
Tracks uploaded files in pipeline/uploaded_log.json to prevent duplicates.
"""

from __future__ import annotations

import argparse
import datetime as dt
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

    needs_manual_publish = any(
        item["privacy"] == "private" and not item.get("publish_at")
        for item in uploaded_items
    )

    if needs_manual_publish:
        subject = f"YouTube Batch Uploaded ({len(uploaded_items)} Shorts) — Action Needed: Make Public"
        intro = (
            f"Your automated YouTube pipeline uploaded {len(uploaded_items)} Shorts, "
            "but YouTube kept them in Private mode (API restriction/flag). "
            "Please open YouTube Studio below to make them Public:"
        )
    else:
        subject = f"YouTube Batch Uploaded & Scheduled/Public ({len(uploaded_items)} Shorts)"
        intro = (
            f"Your automated YouTube pipeline uploaded {len(uploaded_items)} Shorts "
            "with staggered public/scheduled visibility:"
        )

    lines = ["Hi Robert,", "", intro, ""]
    for item in uploaded_items:
        sched_note = f" | Scheduled: {item['publish_at']}" if item.get("publish_at") else f" | Status: {item['privacy']}"
        lines.append(
            f"- [{item['channel']}] {item['title']}{sched_note}\n"
            f"  Open in YouTube Studio App: https://studio.youtube.com/video/{item['video_id']}/edit"
        )
    lines.extend([
        "",
        "Quick channel links (tap on mobile to open YouTube Studio):",
        "- The Fact Ledger: https://studio.youtube.com/channel/UCSbuLAj9f57Bz5MjEWP3AbA/videos/short",
        "- Neural Brief: https://studio.youtube.com/channel/UCyU7EhR7GgUgMKYyyT1gaOQ/videos/short",
        "- Anjani Tareekh: https://studio.youtube.com/channel/UCS3WkN8BHRBXhE0pbqB7uVQ/videos/short",
        "- AI Urdu Brief: https://studio.youtube.com/channel/UC-RPcc4QTAs54Usfd9x0ktA/videos/short",
        "- E0 to 616 & Beyond: https://studio.youtube.com/channel/UCz2dMXOfN2AWU-cVx1vkkkw/videos/short",
        "",
        "— Your YouTube Automation Pipeline",
    ])

    msg = EmailMessage()
    msg["Subject"] = subject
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
    parser.add_argument("--privacy", choices=["private", "unlisted", "public"], default="public")
    parser.add_argument("--stagger-hours", type=int, default=4, help="Hours apart to stagger scheduled posts (0 = immediate)")
    args = parser.parse_args()

    log = load_log()
    total_uploaded = 0
    uploaded_items: list[dict[str, str | None]] = []
    now_utc = dt.datetime.now(dt.timezone.utc)

    for channel_key in ["history-facts", "ai-news", "urdu-history", "urdu-ai", "multiverse"]:
        vid_dir = BASE_DIR / channel_key / "videos"
        if not vid_dir.exists():
            continue
        meta_files = sorted(vid_dir.glob("*.metadata.json"))
        # On Sundays, long_form.yml uploads both history-facts & ai-news; cap Shorts to 1 each to stay safely within 10k quota
        channel_limit = 1 if (now_utc.weekday() == 6 and channel_key in ("history-facts", "ai-news")) else args.per_channel
        count = 0

        for mf in meta_files:
            if count >= channel_limit:
                break
            meta = json.loads(mf.read_text(encoding="utf-8"))
            raw_name = Path(meta["video_file"].replace("\\", "/")).name
            video_path = Path(meta["video_file"])
            if not video_path.exists():
                video_path = vid_dir / raw_name
            key = f"{channel_key}/{video_path.name}"
            if key in log or not video_path.exists():
                continue

            publish_at = None
            if channel_key == "multiverse":
                # Sync with New Rockstars' US Pacific window (20:30 UTC, then +4.5h at 01:00 UTC next day)
                first_dt = now_utc.replace(hour=20, minute=30, second=0, microsecond=0)
                if first_dt <= now_utc:
                    first_dt += dt.timedelta(days=1)
                target_dt = first_dt if count == 0 else (first_dt + dt.timedelta(hours=4, minutes=30))
                publish_at = target_dt.strftime("%Y-%m-%dT%H:%M:%SZ")
            elif args.stagger_hours > 0 and count > 0:
                # Urdu channels target PKT/IST evening prime time (6:17 PM + 10:17 PM PKT = 4h gap)
                stagger = 4 if channel_key in ("urdu-history", "urdu-ai") else args.stagger_hours
                target_dt = now_utc + dt.timedelta(hours=stagger * count)
                publish_at = target_dt.strftime("%Y-%m-%dT%H:%M:%SZ")

            print(f"Uploading {key} (publish_at={publish_at or 'immediate'})...", flush=True)
            try:
                vid_id, actual_privacy, actual_publish_at = upload_video(
                    channel_key=channel_key,
                    video_path=video_path,
                    title=meta["title"],
                    description=meta["description"],
                    tags=meta.get("tags", []),
                    privacy_status=args.privacy,
                    publish_at=publish_at,
                )
            except FileNotFoundError as exc:
                print(f"Skipping {channel_key} (credentials not configured yet): {exc}", flush=True)
                break
            except Exception as exc:
                print(f"Stopping {channel_key} for today due to upload error: {exc}", flush=True)
                break
            log[key] = vid_id
            save_log(log)
            uploaded_items.append(
                {
                    "channel": channel_key,
                    "title": meta["title"],
                    "video_id": vid_id,
                    "privacy": actual_privacy,
                    "publish_at": actual_publish_at,
                }
            )
            count += 1
            total_uploaded += 1

    # Prune already-uploaded MP4s older than 2 days from git to prevent repository bloat
    cutoff = now_utc.timestamp() - 2 * 86400
    pruned = 0
    for channel_key in ["history-facts", "ai-news", "urdu-history", "urdu-ai", "multiverse"]:
        vid_dir = BASE_DIR / channel_key / "videos"
        if not vid_dir.exists():
            continue
        for mp4 in vid_dir.glob("*.mp4"):
            if f"{channel_key}/{mp4.name}" in log and mp4.stat().st_mtime < cutoff:
                mp4.unlink(missing_ok=True)
                pruned += 1
    if pruned:
        print(f"Pruned {pruned} old uploaded MP4s to keep repo lean.", flush=True)

    if uploaded_items:
        send_email_notification(uploaded_items)
    print(f"Batch complete. Uploaded {total_uploaded} videos.", flush=True)


if __name__ == "__main__":
    main()

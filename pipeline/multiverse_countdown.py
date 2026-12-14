"""
4-Day Road to Avengers: Doomsday Long-Form Countdown Uploader (Dec 15, 16, 17).
Renders the scheduled part from multiverse/storyboards/long_0*.json in a temp dir,
uploads it publicly with its custom thumbnail, updates uploaded_log.json, and emails
the YouTube Studio link.
"""

from __future__ import annotations

import asyncio
import datetime as dt
import tempfile
from pathlib import Path

from render_long import build_long
from upload_next_batch import load_log, save_log, send_email_notification
from upload_youtube import upload_video

PIPELINE_DIR = Path(__file__).resolve().parent
BASE_DIR = PIPELINE_DIR.parent

COUNTDOWN_PARTS = {
    "2026-12-15": {
        "storyboard": "multiverse/storyboards/long_02_mcu_recap_part2_multiverse_cracks.json",
        "log_key": "multiverse/long_02_mcu_recap_part2_multiverse_cracks.mp4",
        "title": "MCU Recap Before Avengers: Doomsday (Part 2) | Wanda, Spider-Man & Incursions",
        "description": (
            "Part 2 of our 4-day Road to Avengers: Doomsday countdown! How WandaVision, "
            "Spider-Man: No Way Home, Doctor Strange 2 Incursions, and The Marvels cracked Earth-616 open. "
            "Watch Part 3 tomorrow! #AvengersDoomsday #MCU #Marvel #ScarletWitch #SpiderMan"
        ),
        "tags": ["avengers doomsday", "mcu recap", "wandavision", "incursions", "doctor strange", "marvel"],
    },
    "2026-12-16": {
        "storyboard": "multiverse/storyboards/long_03_mcu_recap_part3_anchor_beings_f4.json",
        "log_key": "multiverse/long_03_mcu_recap_part3_anchor_beings_f4.mp4",
        "title": "MCU Recap Before Avengers: Doomsday (Part 3) | Anchor Beings & Fantastic Four",
        "description": (
            "Part 3 of our 4-day Road to Avengers: Doomsday countdown! How Deadpool & Wolverine's "
            "Anchor Being rule, The Void, and the Fantastic Four set up Doctor Doom. "
            "Watch Part 4 tomorrow! #AvengersDoomsday #FantasticFour #DeadpoolAndWolverine #MCU #Marvel"
        ),
        "tags": ["avengers doomsday", "anchor beings", "fantastic four", "deadpool and wolverine", "mcu recap"],
    },
    "2026-12-17": {
        "storyboard": "multiverse/storyboards/long_04_mcu_recap_part4_doctor_doom_predictions.json",
        "log_key": "multiverse/long_04_mcu_recap_part4_doctor_doom_predictions.mp4",
        "title": "MCU Recap Before Avengers: Doomsday (Part 4) | Who Is Doctor Doom? & Predictions",
        "description": (
            "Part 4 (Finale) of our Road to Avengers: Doomsday countdown! Victor Von Doom's "
            "comic-book origins, Secret Wars God Emperor Doom, and final predictions before tomorrow's release. "
            "#AvengersDoomsday #DoctorDoom #SecretWars #MCU #Marvel"
        ),
        "tags": ["avengers doomsday", "doctor doom", "secret wars", "rdj doctor doom", "mcu recap"],
    },
}


async def run() -> None:
    today = dt.datetime.now(dt.timezone.utc).date().isoformat()
    spec = COUNTDOWN_PARTS.get(today)
    if not spec:
        print(f"No multiverse countdown part scheduled for {today}.", flush=True)
        return

    log = load_log()
    if spec["log_key"] in log:
        print(f"Already uploaded {spec['log_key']} -> {log[spec['log_key']]}", flush=True)
        return

    sb_path = BASE_DIR / spec["storyboard"]
    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        out_mp4 = tmp_dir / Path(spec["log_key"]).name
        out_thumb = tmp_dir / f"{out_mp4.stem}_thumb.jpg"
        await build_long(sb_path, out_mp4, out_thumb)

        vid_id, actual_privacy, actual_publish_at = upload_video(
            channel_key="multiverse",
            video_path=out_mp4,
            title=spec["title"],
            description=spec["description"],
            tags=spec["tags"],
            privacy_status="public",
            thumbnail_path=out_thumb,
        )
        log[spec["log_key"]] = vid_id
        save_log(log)
        send_email_notification(
            [
                {
                    "channel": "multiverse",
                    "title": spec["title"],
                    "video_id": vid_id,
                    "privacy": actual_privacy,
                    "publish_at": actual_publish_at,
                }
            ]
        )


def main() -> None:
    asyncio.run(run())


if __name__ == "__main__":
    main()

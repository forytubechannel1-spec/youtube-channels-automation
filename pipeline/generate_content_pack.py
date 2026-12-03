"""
Automated content pack scaffolding for The Fact Ledger & Neural Brief.
Creates dated draft folders with script templates, metadata.json, and topic tracking.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

CHANNELS = {
    "history-facts": {
        "name": "The Fact Ledger",
        "handle": "@TheFactLedgerHistory",
        "channel_id": "UCSbuLAj9f57Bz5MjEWP3AbA",
        "default_tags": [
            "history facts",
            "untold history",
            "historical mysteries",
            "ancient history",
            "the fact ledger",
        ],
    },
    "ai-news": {
        "name": "Neural Brief",
        "handle": "@NeuralBrief-o1u",
        "channel_id": "UCyU7EhR7GgUgMKYyyT1gaOQ",
        "default_tags": [
            "ai news",
            "artificial intelligence",
            "ai tools",
            "ai agents",
            "neural brief",
        ],
    },
}


def create_draft_pack(channel_key: str, fmt: str, topic: str) -> Path:
    """Create a dated draft directory with script.md and metadata.json."""
    cfg = CHANNELS[channel_key]
    today = dt.date.today().isoformat()
    slug = "".join(c if c.isalnum() else "_" for c in topic.lower()).strip("_")[:40]
    draft_dir = BASE_DIR / channel_key / "drafts" / f"{today}_{fmt}_{slug}"
    draft_dir.mkdir(parents=True, exist_ok=True)

    is_short = fmt == "short"
    tags = cfg["default_tags"] + (["shorts"] if is_short else ["documentary", "explainer"])

    script_content = f"""# {topic}

- **Channel:** {cfg['name']} ({cfg['handle']})
- **Format:** {'YouTube Short (45-58s)' if is_short else 'Long-Form (8-10 min)'}
- **Date:** {today}

## Hook (0:00 - {'0:03' if is_short else '0:45'})
> [Write a curiosity-gap opening line here]

## Body
- [Point 1 + Visual cue]
- [Point 2 + Visual cue]
- [Point 3 + Visual cue]

## Call to Action
> Subscribe to {cfg['name']} for more.
"""
    (draft_dir / "script.md").write_text(script_content, encoding="utf-8")

    metadata = {
        "channel_id": cfg["channel_id"],
        "channel_name": cfg["name"],
        "format": fmt,
        "title": f"{topic} #shorts" if is_short else topic,
        "description": f"{topic}\n\nSubscribe to {cfg['name']} ({cfg['handle']}).",
        "tags": tags,
        "privacyStatus": "private",
        "video_file": "final_video.mp4",
        "thumbnail_file": "thumbnail.jpg",
    }
    (draft_dir / "metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    log_path = BASE_DIR / channel_key / "topics_log.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
    log.append({"date": today, "format": fmt, "topic": topic, "dir": str(draft_dir)})
    log_path.write_text(json.dumps(log, indent=2), encoding="utf-8")

    return draft_dir


def main() -> None:
    parser = argparse.ArgumentParser(description="Create a YouTube content draft pack.")
    parser.add_argument("--channel", choices=CHANNELS.keys(), required=True)
    parser.add_argument("--format", choices=["short", "long"], default="short")
    parser.add_argument("--topic", required=True)
    args = parser.parse_args()

    out_dir = create_draft_pack(args.channel, args.format, args.topic)
    print(f"Created draft pack at: {out_dir}")


if __name__ == "__main__":
    main()

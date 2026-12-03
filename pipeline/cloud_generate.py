"""
Cloud-ready YouTube Shorts generator using the Gemini API + render_short.py.
Generates and renders new Shorts whenever a channel's un-uploaded backlog drops
below 3 videos (up to 50+ total videos per channel).
"""

from __future__ import annotations

import asyncio
import datetime as dt
import json
import os
import urllib.request
from pathlib import Path

from render_short import build_short

PIPELINE_DIR = Path(__file__).resolve().parent
BASE_DIR = PIPELINE_DIR.parent
LOG_PATH = PIPELINE_DIR / "uploaded_log.json"

CHANNEL_CONFIG = {
    "history-facts": {
        "channel_title": "The Fact Ledger",
        "voice": "en-US-AndrewNeural",
        "accent_rgb": [212, 175, 55],
        "niche": "fascinating untold history, ancient civilizations, and surprising historical facts",
        "banner": "history-facts/assets/channel_banner.jpg",
        "default_tags": ["history facts", "untold history", "world history", "history", "shorts"],
    },
    "ai-news": {
        "channel_title": "Neural Brief",
        "voice": "en-US-ChristopherNeural",
        "accent_rgb": [0, 212, 255],
        "niche": "AI breakthroughs, AI agents, emerging tech, and practical AI concepts",
        "banner": "ai-news/assets/channel_banner.jpg",
        "default_tags": ["ai news", "artificial intelligence", "ai tools", "future tech", "shorts"],
    },
}


def call_gemini(api_key: str, prompt: str) -> dict:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=60) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)


async def generate_for_channel(api_key: str, channel_key: str, count: int = 3) -> int:
    cfg = CHANNEL_CONFIG[channel_key]
    vid_dir = BASE_DIR / channel_key / "videos"
    sb_dir = BASE_DIR / channel_key / "storyboards"
    vid_dir.mkdir(parents=True, exist_ok=True)
    sb_dir.mkdir(parents=True, exist_ok=True)

    topics_log_path = BASE_DIR / channel_key / "topics_log.json"
    existing_topics = json.loads(topics_log_path.read_text(encoding="utf-8")) if topics_log_path.exists() else []
    used_titles = [t.get("topic", "") for t in existing_topics] + [p.stem for p in vid_dir.glob("*.mp4")]

    prompt = (
        f"Generate {count} distinct, high-retention YouTube Shorts scripts for the channel '{cfg['channel_title']}' "
        f"about {cfg['niche']}.\n"
        f"Do NOT repeat any of these existing topics: {used_titles[-30:]}.\n"
        "Return strict JSON with key 'shorts' containing a list of objects, each with:\n"
        "- 'slug': short lowercase underscore slug (e.g. 'ancient_baghdad_battery')\n"
        "- 'title': catchy YouTube Short title under 85 chars ending with #shorts\n"
        "- 'description': 1-2 sentence description with 3 hashtags\n"
        "- 'segments': list of 4 objects, each with 'header' (2-4 uppercase words), "
        "'caption' (1 short punchy sentence <= 14 words), and 'narration' (1-2 spoken sentences, ~35-55s total across 4 segments, ending with Subscribe to "
        f"{cfg['channel_title']})."
    )

    result = call_gemini(api_key, prompt)
    shorts = result.get("shorts", [])
    today = dt.date.today().isoformat()
    banner_rel = str((BASE_DIR / cfg["banner"]).resolve())

    rendered = 0
    for idx, item in enumerate(shorts[:count]):
        slug = "".join(c if c.isalnum() or c == "_" else "_" for c in item["slug"].lower()).strip("_")[:40]
        stem = f"{today}_{idx+1:02d}_{slug}"
        sb_path = sb_dir / f"{stem}.json"
        mp4_path = vid_dir / f"{stem}.mp4"
        meta_path = vid_dir / f"{stem}.metadata.json"

        segments = []
        for s_idx, seg in enumerate(item["segments"][:4]):
            segments.append(
                {
                    "header": seg["header"],
                    "caption": seg["caption"],
                    "narration": seg["narration"],
                    "image": banner_rel if s_idx in (0, 3) else "",
                }
            )

        sb_path.write_text(
            json.dumps(
                {
                    "channel_title": cfg["channel_title"],
                    "voice": cfg["voice"],
                    "accent_rgb": cfg["accent_rgb"],
                    "segments": segments,
                },
                indent=2,
            ),
            encoding="utf-8",
        )
        meta_path.write_text(
            json.dumps(
                {
                    "channel_key": channel_key,
                    "title": item["title"],
                    "description": item["description"],
                    "tags": cfg["default_tags"],
                    "video_file": str(mp4_path),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        print(f"Rendering cloud Short: {channel_key}/{stem}.mp4", flush=True)
        await build_short(sb_path, mp4_path)
        existing_topics.append({"date": today, "format": "short", "topic": item["title"], "file": mp4_path.name})
        rendered += 1

    topics_log_path.write_text(json.dumps(existing_topics, indent=2), encoding="utf-8")
    return rendered


async def main() -> None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY not set; skipping cloud generation.", flush=True)
        return

    uploaded_log = json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else {}

    for channel_key in ["history-facts", "ai-news"]:
        vid_dir = BASE_DIR / channel_key / "videos"
        all_mp4s = list(vid_dir.glob("*.mp4"))
        unuploaded = [p for p in all_mp4s if f"{channel_key}/{p.name}" not in uploaded_log]
        print(f"[{channel_key}] total={len(all_mp4s)}, unuploaded={len(unuploaded)}", flush=True)

        if len(all_mp4s) < 50 and len(unuploaded) < 3:
            await generate_for_channel(api_key, channel_key, count=3)


if __name__ == "__main__":
    asyncio.run(main())

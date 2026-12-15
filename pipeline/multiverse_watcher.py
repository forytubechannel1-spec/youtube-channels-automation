"""
Watches New Rockstars, ScreenCrush, Heavy Spoilers, and ComicVerse RSS feeds.
When a new video drops, generates and publishes an original E0 to 616 & Beyond
Short on the same hot topic within ~30 minutes (max 2/day).
"""

from __future__ import annotations

import asyncio
import datetime as dt
import json
import os
import re
import tempfile
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

from cloud_generate import (
    CHANNEL_CONFIG,
    call_gemini,
    fetch_comic_image,
    fetch_pexels_video,
    fetch_pixabay_video,
    load_used_media,
    save_used_media,
)
from render_short import build_short
from upload_next_batch import load_log, save_log, send_email_notification
from upload_youtube import upload_video

PIPELINE_DIR = Path(__file__).resolve().parent
BASE_DIR = PIPELINE_DIR.parent
SEEN_PATH = BASE_DIR / "multiverse" / "seen_competitor_videos.json"

HANDLES = ["NewRockstars", "ScreenCrush", "heavyspoilers", "comicverseog"]
ATOM_NS = {"atom": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015", "media": "http://search.yahoo.com/mrss/"}


def resolve_channel_id(handle: str) -> str | None:
    try:
        req = urllib.request.Request(f"https://www.youtube.com/@{handle}", headers={"User-Agent": "Mozilla/5.0"})
        html = urllib.request.urlopen(req, timeout=15).read().decode("utf-8", errors="ignore")
        m = re.search(r"channel_id=(UC[a-zA-Z0-9_-]{22})", html) or re.search(r'"externalId":"(UC[a-zA-Z0-9_-]{22})"', html)
        return m.group(1) if m else None
    except Exception as exc:
        print(f"Could not resolve @{handle}: {exc}", flush=True)
        return None


def fetch_latest_rss_entries(channel_id: str) -> list[dict]:
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
    req = urllib.request.Request(url, headers={"User-Agent": "YouTubeAutomationBot/1.0"})
    xml_bytes = urllib.request.urlopen(req, timeout=15).read()
    root = ET.fromstring(xml_bytes)
    entries = []
    for entry in root.findall("atom:entry", ATOM_NS)[:5]:
        vid_el = entry.find("yt:videoId", ATOM_NS)
        title_el = entry.find("atom:title", ATOM_NS)
        pub_el = entry.find("atom:published", ATOM_NS)
        desc_el = entry.find("media:group/media:description", ATOM_NS)
        if vid_el is not None and title_el is not None and pub_el is not None:
            entries.append(
                {
                    "video_id": vid_el.text or "",
                    "title": title_el.text or "",
                    "published": pub_el.text or "",
                    "description": (desc_el.text or "")[:600] if desc_el is not None else "",
                }
            )
    return entries


def load_state() -> dict:
    if SEEN_PATH.exists():
        return json.loads(SEEN_PATH.read_text(encoding="utf-8"))
    return {"channel_ids": {}, "seen_ids": [], "daily_counts": {}}


def save_state(state: dict) -> None:
    SEEN_PATH.parent.mkdir(parents=True, exist_ok=True)
    SEEN_PATH.write_text(json.dumps(state, indent=2), encoding="utf-8")


async def react_to_video(api_key: str, handle: str, entry: dict) -> dict | None:
    cfg = CHANNEL_CONFIG["multiverse"]
    today = dt.date.today().isoformat()
    vid_dir = BASE_DIR / "multiverse" / "videos"
    sb_dir = BASE_DIR / "multiverse" / "storyboards"
    vid_dir.mkdir(parents=True, exist_ok=True)
    sb_dir.mkdir(parents=True, exist_ok=True)

    prompt = (
        f"A major pop-culture channel (@{handle}) just posted: '{entry['title']}'.\n"
        f"Context snippet: {entry['description']}\n\n"
        "Write 1 ORIGINAL, high-retention 45-second YouTube Short for 'E0 to 616 & Beyond' riding this exact trending topic.\n"
        "RULES: Do NOT copy their script or phrasing. Provide an original comic-book lore angle, hidden implication, or 'What This Means for Avengers: Doomsday / DCU' breakdown.\n"
        "Style: HIGH-ENERGY, fast-paced New Rockstars / ScreenCrush / Heavy Spoilers energy with punchy short sentences and exclamation marks!\n"
        "Return strict JSON with key 'shorts' containing a 1-element list with:\n"
        "- 'slug': short lowercase underscore slug\n"
        "- 'title': catchy YouTube Short title under 85 chars ending with #shorts\n"
        "- 'description': 1-2 sentence description with 3 hashtags\n"
        "- 'segments': list of 4 objects, each with 'header' (2-4 uppercase words), "
        "'broll_query' (2-3 word stock video query like 'red nebula', 'superhero city', 'comic book', 'dark portal'), "
        "'comic_query' (2-3 word license-free character/comic visual query like 'Doctor Doom cosplay', 'superhero comic', 'Superman comic'), "
        "'caption' (1 short punchy sentence <= 14 words), and 'narration' (1-2 spoken sentences; use ONLY standard commas, periods, '?', and '!'—never use em-dashes '—', ellipses '...', or hyphenated name-compounds; ending with a debate question and: "
        "'Please like, comment, and subscribe to get more info like this, and support the channel!')."
    )

    result = call_gemini(api_key, prompt)
    shorts = result.get("shorts", [])
    if not shorts:
        return None
    item = shorts[0]

    slug = "".join(c if c.isalnum() or c == "_" else "_" for c in item["slug"].lower()).strip("_")[:40]
    ts = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d_%H%M")
    stem = f"{ts}_{slug}"
    sb_path = sb_dir / f"{stem}.json"
    mp4_path = vid_dir / f"{stem}.mp4"
    meta_path = vid_dir / f"{stem}.metadata.json"

    banner_rel = str((BASE_DIR / cfg["banner"]).resolve())
    bg_music_path = BASE_DIR / "multiverse" / "assets" / "bg_music.mp3"
    pexels_key = os.environ.get("PEXELS_API_KEY", "").strip()
    pixabay_key = os.environ.get("PIXABAY_API_KEY", "").strip()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        segments = []
        used_comic_urls = load_used_media("multiverse")
        for s_idx, seg in enumerate(item["segments"][:4]):
            broll_path = None
            comic_path = None
            broll_q = seg.get("broll_query", "")
            comic_q = seg.get("comic_query", "")
            if s_idx in (1, 2) and (comic_q or broll_q):
                comic_out = tmp_dir / f"{stem}_comic_{s_idx}.jpg"
                comic_path = fetch_comic_image(comic_q or broll_q, comic_out, pixabay_key=pixabay_key, used_urls=used_comic_urls)
            if not comic_path and broll_q and (pexels_key or pixabay_key):
                clip_out = tmp_dir / f"{stem}_s{s_idx}.mp4"
                broll_path = (
                    fetch_pexels_video(pexels_key, broll_q, clip_out, used_urls=used_comic_urls)
                    or fetch_pixabay_video(pixabay_key, broll_q, clip_out, used_urls=used_comic_urls)
                )
            if not broll_path and not comic_path and (comic_q or broll_q):
                comic_out = tmp_dir / f"{stem}_comic_{s_idx}.jpg"
                comic_path = fetch_comic_image(comic_q or broll_q, comic_out, pixabay_key=pixabay_key, used_urls=used_comic_urls)
            img = str(comic_path) if comic_path else (banner_rel if s_idx in (0, 3) else "")
            seg_rate = "+14%" if s_idx == 0 else ("+6%" if s_idx in (1, 2) else cfg.get("rate", "+10%"))
            segments.append(
                {
                    "header": seg["header"],
                    "caption": seg["caption"],
                    "narration": seg["narration"],
                    "image": img,
                    "video": str(broll_path) if broll_path else "",
                    "rate": seg_rate,
                }
            )

        sb_payload = {
            "channel_title": cfg["channel_title"],
            "voice": cfg["voice"],
            "rate": cfg.get("rate", "+10%"),
            "pitch": cfg.get("pitch", "+0Hz"),
            "style": cfg.get("style", "comic"),
            "accent_rgb": cfg["accent_rgb"],
            "segments": segments,
        }
        if bg_music_path.exists():
            sb_payload["bg_music"] = str(bg_music_path.resolve())
        sb_path.write_text(json.dumps(sb_payload, indent=2), encoding="utf-8")

        meta_path.write_text(
            json.dumps(
                {
                    "channel_key": "multiverse",
                    "title": item["title"],
                    "description": item["description"],
                    "tags": cfg["default_tags"],
                    "video_file": str(mp4_path),
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        print(f"Rendering reactive Short: {mp4_path.name}", flush=True)
        await build_short(sb_path, mp4_path)

    vid_id, priv, p_at = upload_video(
        channel_key="multiverse",
        video_path=mp4_path,
        title=item["title"],
        description=item["description"],
        tags=cfg["default_tags"],
        privacy_status="public",
    )
    log = load_log()
    log[f"multiverse/{mp4_path.name}"] = vid_id
    save_log(log)
    save_used_media("multiverse", used_comic_urls)

    return {"channel": "multiverse", "title": item["title"], "video_id": vid_id, "privacy": priv, "publish_at": p_at}


async def main() -> None:
    state = load_state()
    first_seed = len(state["seen_ids"]) == 0

    for h in HANDLES:
        if h not in state["channel_ids"]:
            cid = resolve_channel_id(h)
            if cid:
                state["channel_ids"][h] = cid

    today = dt.date.today().isoformat()
    today_count = state["daily_counts"].get(today, 0)
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    now_utc = dt.datetime.now(dt.timezone.utc)
    uploaded_items: list[dict] = []

    for h, cid in state["channel_ids"].items():
        try:
            entries = fetch_latest_rss_entries(cid)
        except Exception as exc:
            print(f"RSS error for @{h}: {exc}", flush=True)
            continue

        for entry in entries:
            vid = entry["video_id"]
            if vid in state["seen_ids"]:
                continue

            if first_seed:
                state["seen_ids"].append(vid)
                continue

            # Track competitor upload hour (UTC) & format (short vs long) for timing optimization
            pub_dt = dt.datetime.fromisoformat(entry["published"].replace("Z", "+00:00"))
            patterns = state.setdefault("channel_patterns", {}).setdefault(h, [])
            is_short = "#short" in entry["title"].lower() or "#short" in entry.get("description", "").lower()
            patterns.append({"utc_hour": pub_dt.hour, "type": "short" if is_short else "long", "title": entry["title"][:60]})
            state["channel_patterns"][h] = patterns[-30:]

            # Prioritize Marvel/MCU/Doomsday always; only react to DC when it's a major movie/trailer/casting event
            topic_text = (entry["title"] + " " + entry.get("description", "")).lower()
            marvel_terms = (
                "marvel", "mcu", "avengers", "doomsday", "doom", "secret wars", "spider-man", "spiderman",
                "x-men", "xmen", "fantastic four", "loki", "wanda", "scarlet witch", "deadpool", "wolverine",
                "doctor strange", "thor", "captain america", "iron man", "multiverse", "battleworld",
            )
            dc_terms = ("dc ", "dcu", "superman", "batman", "justice league", "snyder", "latcham", "james gunn", "man of tomorrow")
            dc_major_event = ("trailer", "teaser", "release", "cast", "confirmed", "official", "man of tomorrow", "the batman")
            is_marvel = any(t in topic_text for t in marvel_terms)
            is_major_dc = any(t in topic_text for t in dc_terms) and any(e in topic_text for e in dc_major_event)
            if not (is_marvel or is_major_dc):
                state["seen_ids"].append(vid)
                continue

            age_hours = (now_utc - pub_dt).total_seconds() / 3600.0
            if age_hours <= 3.0 and today_count < 2 and api_key:
                print(f"New video detected from @{h}: {entry['title']} (age={age_hours:.2f}h)", flush=True)
                try:
                    res = await react_to_video(api_key, h, entry)
                except Exception as exc:
                    print(f"Warning: transient watcher error for {vid}, will retry next run: {exc}", flush=True)
                    continue
                if res:
                    uploaded_items.append(res)
                    today_count += 1
                    state["daily_counts"][today] = today_count
            state["seen_ids"].append(vid)

    # Keep seen_ids bounded to last 200
    state["seen_ids"] = state["seen_ids"][-200:]
    save_state(state)

    if uploaded_items:
        send_email_notification(uploaded_items)
    print(f"Watcher check complete. Seeded={first_seed}, Uploaded={len(uploaded_items)}", flush=True)


if __name__ == "__main__":
    asyncio.run(main())

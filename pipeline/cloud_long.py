"""
4x/week Cloud Long-Form Video Generator & Uploader for The Fact Ledger and Neural Brief:
- Runs on GitHub Actions (long_form.yml) without committing large MP4s to git.
- Alternates days: history-facts (Mon/Wed/Fri/Sun), ai-news (Tue/Thu/Sat/Sun).
- Generates an 8-chapter (~8-10 min) deep-dive script via Gemini, fetches landscape B-roll & art,
  renders 1920x1080 video + 1280x720 thumbnail via render_long.py, uploads publicly,
  updates uploaded_log.json, and emails YouTube Studio links.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import os
import tempfile
import urllib.parse
import urllib.request
from pathlib import Path

from cloud_generate import (
    BASE_DIR,
    CHANNEL_CONFIG,
    LOG_PATH,
    call_gemini,
    fetch_ai_news_context,
    fetch_history_context,
    fetch_met_art_image,
    fetch_pixabay_video,
    fetch_top_performing_videos,
    load_used_media,
    save_used_media,
)
from render_long import build_long
from upload_next_batch import load_log, save_log, send_email_notification
from upload_youtube import upload_video

# Monday=0 .. Sunday=6 -> 4x/week per channel
WEEKLY_SCHEDULE = {
    "history-facts": {0, 2, 4, 6},  # Mon, Wed, Fri, Sun
    "ai-news": {1, 3, 5, 6},        # Tue, Thu, Sat, Sun
}


def fetch_landscape_pexels_video(api_key: str, query: str, out_path: Path) -> Path | None:
    """Download a landscape HD stock video clip from Pexels Video API."""
    if not api_key or not query:
        return None
    q = urllib.parse.quote(query)
    url = f"https://api.pexels.com/videos/search?query={q}&orientation=landscape&per_page=3"
    try:
        req = urllib.request.Request(url, headers={"Authorization": api_key, "User-Agent": "YouTubeAutomationBot/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for vid in data.get("videos", []):
            files = sorted(vid.get("video_files", []), key=lambda f: f.get("width", 0), reverse=True)
            for vf in files:
                if vf.get("file_type") == "video/mp4" and 720 <= vf.get("width", 0) <= 1920:
                    vreq = urllib.request.Request(vf["link"], headers={"User-Agent": "YouTubeAutomationBot/1.0"})
                    with urllib.request.urlopen(vreq, timeout=30) as vr:
                        out_path.write_bytes(vr.read())
                    return out_path
    except Exception as exc:
        print(f"Warning: Pexels landscape fetch failed for '{query}': {exc}", flush=True)
    return None


async def generate_and_upload_long(api_key: str, channel_key: str) -> dict | None:
    cfg = CHANNEL_CONFIG[channel_key]
    today = dt.date.today().isoformat()
    sb_dir = BASE_DIR / channel_key / "storyboards"
    sb_dir.mkdir(parents=True, exist_ok=True)

    used_titles = []
    for p in sb_dir.glob("long_*.json"):
        used_titles.append(p.stem)

    if channel_key == "history-facts":
        live_context = fetch_history_context()
        angle = "BeyondTheOrigins-style ~10-14 min mystery documentary (archaeological anomalies, ancient engineering, lost cities). Title MUST capitalize final focal word like 'Ancient Civilizations Had Air Conditioning and Central HEATING' or 'This Civilization Burned Its Own Cities Every 80 YEARS'"
    elif channel_key == "urdu-history":
        live_context = fetch_history_context()
        angle = "deep-dive 'Story, Origin & Inquiry' documentary + non-political fact-debunking in calm dramatic Pakistani Urdu (ur-PK-AsadNeural) covering South Asian folklore, epics, Indus Valley, or historical mysteries (skip any government politics)"
    elif channel_key == "urdu-ai":
        live_context = fetch_ai_news_context()
        angle = "deep-dive AI & tech explainer in natural Pakistani Urdu (ur-PK-AsadNeural) with Roman Urdu titles/bullets"
    else:
        live_context = fetch_ai_news_context()
        angle = "Matt Wolfe (@mreflow)-style AI News & free AI tools roundup/deep-dive. Title MUST follow high-CTR templates like 'AI News: 5 Breakthroughs That Blew My Mind This Week' or 'Insane Free AI Tools Nobody Is Talking About'—never abstract titles"

    uploaded_log = load_log()
    top_videos = fetch_top_performing_videos(channel_key, uploaded_log, api_key)
    stats_block = "\n".join(f"- {v}" for v in top_videos) if top_videos else "- Focus on curiosity-driven storytelling."
    context_block = "\n".join(f"- {c}" for c in live_context[:10]) if live_context else "None"

    prompt = (
        f"Generate 1 comprehensive 8-chapter YouTube Long-Form video script (~8-10 minutes spoken) for '{cfg['channel_title']}' "
        f"focusing on: {angle}.\n"
        f"TOP PERFORMING VIDEOS ON THIS CHANNEL:\n{stats_block}\n\n"
        f"RECENT CONTEXT:\n{context_block}\n\n"
        f"Do NOT repeat these topics: {used_titles[-20:]}.\n"
        "Return strict JSON with keys:\n"
        "- 'slug': short lowercase underscore slug (e.g. 'lost_library_of_alexandria')\n"
        "- 'title': HIGH-CTR curiosity/listicle YouTube title under 85 chars (e.g. '7 Ancient Mysteries Science Still Cannot Explain' or '5 AI Tools That Replace Hours of Work'—never abstract academic titles; no #shorts)\n"
        "- 'description': 2-3 sentence engaging summary with 4 hashtags\n"
        "- 'tags': list of 6 relevant tags\n"
        "- 'thumbnail_title': 3-5 bold uppercase words for the thumbnail\n"
        "- 'thumbnail_subtitle': 4-6 words hook subtitle for the thumbnail\n"
        "- 'art_query': 2-3 word historical/tech visual query\n"
        "- 'chapters': list of 8 chapter objects, each with:\n"
        "  - 'chapter': e.g. 'CHAPTER 1: THE MYSTERY'\n"
        "  - 'headline': short punchy slide headline (<= 8 words)\n"
        "  - 'bullets': list of 2-3 concise bullet points (<= 10 words each)\n"
        "  - 'broll_query': 2-3 word widescreen stock video search query\n"
        "  - 'narration': 140-170 spoken words per chapter (~55-70s each). Use ONLY standard commas, periods, '?', and '!'—no em-dashes or ellipses. "
        "End Chapter 8 with: 'Please like, comment your thoughts below, and subscribe for more deep dives!'"
    )

    data = call_gemini(api_key, prompt)
    chapters_in = data.get("chapters", [])
    if not chapters_in:
        print(f"[{channel_key}] Gemini returned no chapters.", flush=True)
        return None

    slug = "".join(c if c.isalnum() or c == "_" else "_" for c in data["slug"].lower()).strip("_")[:40]
    stem = f"long_{today}_{slug}"
    sb_path = sb_dir / f"{stem}.json"
    bg_music_path = BASE_DIR / channel_key / "assets" / "bg_music.mp3"
    banner_path = (BASE_DIR / cfg["banner"]).resolve()
    pexels_key = os.environ.get("PEXELS_API_KEY", "").strip()
    pixabay_key = os.environ.get("PIXABAY_API_KEY", "").strip()

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        used_media = load_used_media(channel_key)
        art_path = None
        if channel_key == "history-facts" and data.get("art_query"):
            art_path = fetch_met_art_image(data["art_query"], tmp_dir / "art.jpg", used_urls=used_media)

        chapters_out = []
        for idx, ch in enumerate(chapters_in[:8]):
            broll_path = None
            broll_q = ch.get("broll_query", "")
            # Alternate B-roll video chapters (odd) and animated slide chapters (even) for high visual retention
            if idx % 2 == 1 and broll_q and (pexels_key or pixabay_key):
                clip_out = tmp_dir / f"broll_{idx}.mp4"
                broll_path = fetch_landscape_pexels_video(pexels_key, broll_q, clip_out) or fetch_pixabay_video(pixabay_key, broll_q, clip_out, used_urls=used_media)

            img_str = str(art_path) if (art_path and idx % 2 == 0) else (str(banner_path) if banner_path.exists() else "")
            chapters_out.append(
                {
                    "chapter": ch.get("chapter", f"CHAPTER {idx+1}"),
                    "headline": ch.get("headline", ""),
                    "bullets": ch.get("bullets", [])[:3],
                    "narration": ch["narration"],
                    "image": img_str,
                    "video": str(broll_path) if broll_path else "",
                }
            )

        sb_payload = {
            "channel_title": cfg["channel_title"],
            "voice": cfg["voice"],
            "rate": cfg.get("rate", "+8%"),
            "accent_rgb": cfg["accent_rgb"],
            "thumbnail_title": data.get("thumbnail_title", data["title"][:35]),
            "thumbnail_subtitle": data.get("thumbnail_subtitle", ""),
            "thumbnail_bg": str(art_path) if art_path else (str(banner_path) if banner_path.exists() else ""),
            "chapters": chapters_out,
        }
        if bg_music_path.exists():
            sb_payload["bg_music"] = str(bg_music_path.resolve())
        sb_path.write_text(json.dumps(sb_payload, indent=2), encoding="utf-8")

        out_mp4 = tmp_dir / f"{stem}.mp4"
        out_thumb = tmp_dir / f"{stem}_thumb.jpg"
        await build_long(sb_path, out_mp4, out_thumb)

        vid_id, actual_privacy, actual_publish_at = upload_video(
            channel_key=channel_key,
            video_path=out_mp4,
            title=data["title"],
            description=data.get("description", ""),
            tags=data.get("tags", cfg["default_tags"]),
            privacy_status="public",
            thumbnail_path=out_thumb,
        )
        uploaded_log[f"{channel_key}/{stem}.mp4"] = vid_id
        save_log(uploaded_log)
        save_used_media(channel_key, used_media)
        return {
            "channel": channel_key,
            "title": data["title"],
            "video_id": vid_id,
            "privacy": actual_privacy,
            "publish_at": actual_publish_at,
        }


async def run(target_channel: str | None = None) -> None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("Missing GEMINI_API_KEY; skipping Long-Form generation.", flush=True)
        return

    weekday = dt.datetime.now(dt.timezone.utc).weekday()
    channels = [target_channel] if target_channel else [k for k, days in WEEKLY_SCHEDULE.items() if weekday in days]

    # Cloud milestone check: auto-trigger Urdu Long-Form #1 once urdu-history or urdu-ai hits >= 15 uploaded Shorts
    if not target_channel:
        cur_log = load_log()
        for urdu_ch in ("urdu-history", "urdu-ai"):
            shorts_done = sum(1 for k in cur_log if k.startswith(f"{urdu_ch}/") and "long_" not in k)
            has_long = any(k.startswith(f"{urdu_ch}/long_") for k in cur_log)
            if shorts_done >= 15 and not has_long and urdu_ch not in channels:
                print(f"[{urdu_ch}] Reached {shorts_done} Shorts! Triggering Urdu Long-Form #1.", flush=True)
                channels.append(urdu_ch)

    if not channels:
        print(f"No Long-Form channels scheduled for weekday={weekday}.", flush=True)
        return

    uploaded = []
    for ch in channels:
        try:
            res = await generate_and_upload_long(api_key, ch)
            if res:
                uploaded.append(res)
        except Exception as exc:
            print(f"[{ch}] Long-Form generation/upload skipped after error: {exc}", flush=True)

    if uploaded:
        send_email_notification(uploaded)


def main() -> None:
    parser = argparse.ArgumentParser(description="4x/week Cloud Long-Form generator and uploader.")
    parser.add_argument("--channel", choices=["history-facts", "ai-news"], default=None)
    args = parser.parse_args()
    asyncio.run(run(args.channel))


if __name__ == "__main__":
    main()

"""
Cloud-ready YouTube Shorts generator using:
- Wikipedia "On This Day" + Met Museum public-domain art APIs (The Fact Ledger)
- Hacker News Algolia AI news API (Neural Brief)
- Gemini API (gemini-2.5-flash) for high-retention scripts
- render_short.py (edge-tts + Pillow + ffmpeg)
"""

from __future__ import annotations

import asyncio
import datetime as dt
import json
import os
import tempfile
import time
import urllib.parse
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
        "niche": "archaeological discoveries, lost civilizations, ancient engineering, unexplained mysteries, and bizarre historical facts",
        "banner": "history-facts/assets/channel_banner.jpg",
        "default_tags": ["history facts", "untold history", "ancient mysteries", "archaeology", "shorts"],
        "winning_style": "PROVEN @BeyondTheOrigins FORMULA: Use short 6-10 word declarative curiosity hooks (e.g. 'Ancient Egyptians Had Air Conditioning', 'A Whole City Fell Into the Desert Sand', 'The Civilization That Burned Its Own Cities')—avoid boring textbook phrasing.",
        "rate": "+8%",
    },
    "ai-news": {
        "channel_title": "Neural Brief",
        "voice": "en-US-AndrewNeural",
        "accent_rgb": [0, 212, 255],
        "niche": "AI breakthroughs, free AI tools, frontier models, robotics/future tech, and practical AI concepts",
        "banner": "ai-news/assets/channel_banner.jpg",
        "default_tags": ["ai news", "artificial intelligence", "free ai tools", "future tech", "shorts"],
        "winning_style": "PROVEN @mreflow (Matt Wolfe) FORMULA: Use FOMO/curiosity-gap hooks and consumer/free-tool angles (e.g. 'New AI Model Made for Your PHONE (No WiFi Needed!)', 'This Free AI Tool Replaces Hours of Work') with 1 instant everyday analogy—never sterile academic titles.",
        "rate": "+10%",
    },
    "urdu-history": {
        "channel_title": "Anjani Tareekh",
        "voice": "ur-PK-AsadNeural",
        "accent_rgb": [212, 175, 55],
        "niche": "South Asian & Pakistani/Indian history, folklore, historical horror & haunted forts, Indus Valley Civilization (Mohenjo-daro/Harappa), Mahabharat & Ramayana historical/cultural lore, arrival of Islam in the subcontinent, Mughal secrets, and non-political fact-debunking mysteries",
        "banner": "urdu-history/assets/channel_banner.jpg",
        "default_tags": ["urdu history", "anjani tareekh", "indus valley", "south asia history", "urdu horror", "shorts"],
        "winning_style": "PROVEN VIRAL FORMULA: Blend @thinksome_'s 'Story, Origin & Inquiry' mythic campfire storytelling (deliberate, suspenseful short clauses) with non-political @dhruvrathee-style fact-debunking ('Mystery -> Evidence -> Real Truth -> Inquiry'). NEVER include political criticism against any government. Rotate across folklore/haunted forts, Indus Valley & epics, arrival of Islam/Mughals, and factual South Asian comparisons.",
        "language": "Urdu",
        "rate": "-4%",
        "style": "mythic",
    },
    "urdu-ai": {
        "channel_title": "AI Urdu Brief",
        "voice": "ur-PK-AsadNeural",
        "accent_rgb": [0, 212, 255],
        "niche": "Practical free AI tools, ChatGPT/Gemini tricks, AI study & freelancing tips, and real-world tech breakthroughs explained simply in Urdu",
        "banner": "urdu-ai/assets/channel_banner.jpg",
        "default_tags": ["ai tools urdu", "chatgpt urdu", "free ai tools", "ai urdu", "shorts"],
        "winning_style": "PROVEN VIRAL FORMULA: Focus on useful, everyday AI tools and tricks Pakistani & Indian viewers actually search for (free AI apps, student/freelancer hacks, voice/video AI tricks)—avoid obscure ML developer jargon like quantization or KV cache.",
        "language": "Urdu",
    },
    "multiverse": {
        "channel_title": "E0 to 616 & Beyond",
        "voice": "en-US-AndrewNeural",
        "accent_rgb": [244, 63, 94],
        "niche": "Marvel MCU primary (85-90%: Avengers: Doomsday, Doctor Doom, Secret Wars, Earth-616, Fantastic Four, X-Men), plus occasional major DCU movie updates (10-15%: Earth-0, Superman, The Batman)",
        "banner": "multiverse/assets/channel_banner.jpg",
        "default_tags": ["mcu", "avengers doomsday", "doctor doom", "marvel", "secret wars", "easter eggs", "shorts"],
        "winning_style": "Use HIGH-ENERGY New Rockstars / ScreenCrush / Heavy Spoilers / ComicVerse breakdown pacing: punchy short sentences with exclamation marks for hype! Keep 85-90% of Shorts focused on Marvel MCU & Avengers: Doomsday, and only 10-15% on major DCU movie news. (1) 3s mind-blowing hidden-detail or comic-twist hook, (2) comic-book lore connection, (3) huge Avengers: Doomsday implication, (4) original commentary only—never copy any creator.",
        "rate": "+10%",
        "pitch": "+0Hz",
        "style": "comic",
    },
}


def fetch_json(url: str, timeout: int = 20) -> dict | None:
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "YouTubeAutomationBot/1.0"})
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception as exc:
        print(f"Warning: failed to fetch {url}: {exc}", flush=True)
        return None


def fetch_history_context() -> list[str]:
    """Pull real historical events for today's date from Wikipedia On This Day API."""
    now = dt.date.today()
    url = f"https://en.wikipedia.org/api/rest_v1/feed/onthisday/selected/{now.month:02d}/{now.day:02d}"
    data = fetch_json(url)
    if not data:
        return []
    events = []
    for item in data.get("selected", [])[:12]:
        year = item.get("year", "")
        text = item.get("text", "")
        if year and text:
            events.append(f"{year}: {text}")
    return events


def load_used_media(channel_key: str) -> set[str]:
    """Load previously used image/video URLs for a channel to avoid repeating thumbnails or B-roll."""
    p = BASE_DIR / channel_key / "used_media.json"
    if p.exists():
        try:
            return set(json.loads(p.read_text(encoding="utf-8")))
        except Exception:
            pass
    return set()


def save_used_media(channel_key: str, used: set[str]) -> None:
    p = BASE_DIR / channel_key / "used_media.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(json.dumps(sorted(used)[-500:], indent=2), encoding="utf-8")


def fetch_met_art_image(query: str, out_path: Path, used_urls: set[str] | None = None) -> Path | None:
    """Download a public-domain historical artwork image from The Met Museum API."""
    if used_urls is None:
        used_urls = set()
    q = urllib.parse.quote(query)
    search_data = fetch_json(f"https://collectionapi.metmuseum.org/public/collection/v1/search?hasImages=true&q={q}")
    if not search_data or not search_data.get("objectIDs"):
        return None
    for obj_id in search_data["objectIDs"][:8]:
        obj = fetch_json(f"https://collectionapi.metmuseum.org/public/collection/v1/objects/{obj_id}")
        img_url = (obj or {}).get("primaryImageSmall") or (obj or {}).get("primaryImage")
        if img_url and img_url not in used_urls and (obj or {}).get("isPublicDomain"):
            try:
                req = urllib.request.Request(img_url, headers={"User-Agent": "YouTubeAutomationBot/1.0"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    out_path.write_bytes(r.read())
                used_urls.add(img_url)
                return out_path
            except Exception:
                continue
    return None


def fetch_comic_image(
    query: str,
    out_path: Path,
    pixabay_key: str = "",
    used_urls: set[str] | None = None,
) -> Path | None:
    """Download a license-free (PD/CC) comic/character visual from Wikimedia Commons or Pixabay Illustrations."""
    if used_urls is None:
        used_urls = set()
    if query:
        q = urllib.parse.quote(query)
        wiki_url = (
            "https://commons.wikimedia.org/w/api.php?action=query&generator=search"
            f"&gsrnamespace=6&gsrsearch={q}&gsrlimit=12&prop=imageinfo"
            "&iiprop=url|extmetadata|mime&iiurlwidth=1080&format=json"
        )
        data = fetch_json(wiki_url)
        pages = ((data or {}).get("query") or {}).get("pages") or {}
        for page in pages.values():
            info_list = page.get("imageinfo") or []
            if not info_list:
                continue
            info = info_list[0]
            mime = info.get("mime", "")
            if not mime.startswith("image/") or mime == "image/svg+xml":
                continue
            lic = ((info.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "").lower()
            if not any(k in lic for k in ("public domain", "cc0", "cc by", "cc-by")):
                continue
            img_url = info.get("thumburl") or info.get("url")
            if not img_url or img_url in used_urls:
                continue
            try:
                req = urllib.request.Request(img_url, headers={"User-Agent": "YouTubeAutomationBot/1.0"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    out_path.write_bytes(r.read())
                used_urls.add(img_url)
                return out_path
            except Exception:
                continue

    if pixabay_key and query:
        q = urllib.parse.quote(query)
        px_url = f"https://pixabay.com/api/?key={pixabay_key}&q={q}&image_type=illustration&safesearch=true&per_page=10"
        data = fetch_json(px_url)
        for hit in (data or {}).get("hits", []):
            img_url = hit.get("largeImageURL") or hit.get("webformatURL")
            if not img_url or img_url in used_urls:
                continue
            try:
                req = urllib.request.Request(img_url, headers={"User-Agent": "YouTubeAutomationBot/1.0"})
                with urllib.request.urlopen(req, timeout=20) as r:
                    out_path.write_bytes(r.read())
                used_urls.add(img_url)
                return out_path
            except Exception:
                continue
    return None


def fetch_pexels_video(api_key: str, query: str, out_path: Path, used_urls: set[str] | None = None) -> Path | None:
    """Download a vertical HD stock video clip from Pexels Video API."""
    if not api_key:
        return None
    if used_urls is None:
        used_urls = set()
    q = urllib.parse.quote(query)
    url = f"https://api.pexels.com/videos/search?query={q}&orientation=portrait&per_page=8"
    try:
        req = urllib.request.Request(url, headers={"Authorization": api_key, "User-Agent": "YouTubeAutomationBot/1.0"})
        with urllib.request.urlopen(req, timeout=20) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        for vid in data.get("videos", []):
            vid_key = f"pexels:{vid.get('id')}"
            if vid_key in used_urls:
                continue
            files = sorted(vid.get("video_files", []), key=lambda f: f.get("width", 0))
            for vf in files:
                if vf.get("file_type") == "video/mp4" and 480 <= vf.get("width", 0) <= 1080:
                    vreq = urllib.request.Request(vf["link"], headers={"User-Agent": "YouTubeAutomationBot/1.0"})
                    with urllib.request.urlopen(vreq, timeout=30) as vr:
                        out_path.write_bytes(vr.read())
                    used_urls.add(vid_key)
                    return out_path
    except Exception as exc:
        print(f"Warning: Pexels video fetch failed for '{query}': {exc}", flush=True)
    return None


def fetch_pixabay_video(api_key: str, query: str, out_path: Path, used_urls: set[str] | None = None) -> Path | None:
    """Download a stock video clip from Pixabay Video API."""
    if not api_key:
        return None
    if used_urls is None:
        used_urls = set()
    q = urllib.parse.quote(query)
    url = f"https://pixabay.com/api/videos/?key={api_key}&q={q}&per_page=8"
    data = fetch_json(url)
    if not data:
        return None
    for hit in data.get("hits", []):
        vid_key = f"pixabay:{hit.get('id')}"
        vurl = (hit.get("videos", {}).get("medium") or {}).get("url")
        if vurl and vid_key not in used_urls:
            try:
                req = urllib.request.Request(vurl, headers={"User-Agent": "YouTubeAutomationBot/1.0"})
                with urllib.request.urlopen(req, timeout=30) as vr:
                    out_path.write_bytes(vr.read())
                used_urls.add(vid_key)
                return out_path
            except Exception:
                continue
    return None


def fetch_ai_news_context() -> list[str]:
    """Pull recent trending AI stories from Hacker News Algolia API."""
    url = "https://hn.algolia.com/api/v1/search_by_date?query=AI%20OR%20LLM%20OR%20OpenAI%20OR%20Gemini&tags=story&hitsPerPage=15"
    data = fetch_json(url)
    if not data:
        return []
    stories = []
    for hit in data.get("hits", []):
        title = hit.get("title", "").strip()
        if title:
            stories.append(title)
    return stories


def fetch_top_performing_videos(channel_key: str, uploaded_log: dict[str, str], api_key: str) -> list[str]:
    """Fetch public view counts from YouTube watch pages (no OAuth readonly scope needed)."""
    import re

    vid_items: list[tuple[str, str]] = []
    for key, vid_id in uploaded_log.items():
        if key.startswith(f"{channel_key}/"):
            vid_items.append((key.split("/", 1)[1], vid_id))
    if not vid_items:
        return []

    ranked: list[tuple[int, str]] = []
    for fname, vid_id in vid_items[-20:]:
        meta_path = BASE_DIR / channel_key / "videos" / f"{Path(fname).stem}.metadata.json"
        title = fname
        if meta_path.exists():
            try:
                title = json.loads(meta_path.read_text(encoding="utf-8")).get("title", fname)
            except Exception:
                pass
        try:
            req = urllib.request.Request(
                f"https://www.youtube.com/watch?v={vid_id}",
                headers={"User-Agent": "Mozilla/5.0"},
            )
            html = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", "ignore")
            m = re.search(r'"viewCount":"(\d+)"', html)
            views = int(m.group(1)) if m else 0
            ranked.append((views, title))
        except Exception:
            continue
    ranked.sort(reverse=True)
    return [f"{title} ({views} views)" for views, title in ranked[:5]]


def list_gemini_models(api_key: str) -> list[str]:
    """Return available Gemini text-generation model names, preferring flash models."""
    data = fetch_json(f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}")
    if not data:
        return ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]
    skip = ("embedding", "-tts", "-image", "robotics", "computer-use", "audio")
    candidates = []
    for m in data.get("models", []):
        if "generateContent" in m.get("supportedGenerationMethods", []):
            name = m.get("name", "").replace("models/", "")
            if "gemini" in name and not any(s in name for s in skip):
                candidates.append(name)
    # Prefer flash models first, then anything else
    flash = [c for c in candidates if "flash" in c and "lite" not in c]
    other = [c for c in candidates if c not in flash]
    return (flash + other) or ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-flash-latest"]


def _call_openai_compat_json(
    provider: str,
    endpoint: str,
    api_key: str,
    models: list[str],
    prompt: str,
) -> dict | None:
    """Call an OpenAI-compatible chat completions endpoint (Groq / OpenRouter) expecting strict JSON."""
    if not api_key:
        return None
    for model in models:
        body = {
            "model": model,
            "messages": [
                {"role": "system", "content": "Return strict valid JSON only. No markdown fences."},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
        }
        req = urllib.request.Request(
            endpoint,
            data=json.dumps(body).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "YouTubeAutomationBot/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=120) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            text = data["choices"][0]["message"]["content"].strip()
            if text.startswith("```"):
                text = text.split("\n", 1)[-1].rsplit("```", 1)[0].strip()
            print(f"Using {provider} backup model: {model}", flush=True)
            return json.loads(text)
        except Exception as exc:
            print(f"{provider} model {model} failed ({exc}), trying next...", flush=True)
    return None


def call_gemini(api_key: str, prompt: str) -> dict:
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"responseMimeType": "application/json"},
    }
    models = list_gemini_models(api_key)
    last_err: Exception | None = None
    for model in models[:8]:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}"
        for attempt in range(2):
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=120) as resp:
                    data = json.loads(resp.read().decode("utf-8"))
                print(f"Using Gemini model: {model}", flush=True)
                text = data["candidates"][0]["content"]["parts"][0]["text"]
                return json.loads(text)
            except Exception as exc:
                print(f"Model {model} attempt {attempt+1}/2 failed ({exc})", flush=True)
                last_err = exc
                if attempt == 0:
                    time.sleep(5)

    groq_res = _call_openai_compat_json(
        provider="Groq",
        endpoint="https://api.groq.com/openai/v1/chat/completions",
        api_key=os.environ.get("GROQ_API_KEY", "").strip(),
        models=["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
        prompt=prompt,
    )
    if groq_res is not None:
        return groq_res

    openrouter_res = _call_openai_compat_json(
        provider="OpenRouter",
        endpoint="https://openrouter.ai/api/v1/chat/completions",
        api_key=os.environ.get("OPENROUTER_API_KEY", "").strip(),
        models=[
            "meta-llama/llama-3.3-70b-instruct:free",
            "deepseek/deepseek-chat:free",
            "qwen/qwen-2.5-72b-instruct:free",
        ],
        prompt=prompt,
    )
    if openrouter_res is not None:
        return openrouter_res

    raise RuntimeError(f"All Gemini/Groq/OpenRouter models failed: {last_err}")


async def generate_for_channel(api_key: str, channel_key: str, count: int = 3) -> int:
    cfg = CHANNEL_CONFIG[channel_key]
    vid_dir = BASE_DIR / channel_key / "videos"
    sb_dir = BASE_DIR / channel_key / "storyboards"
    vid_dir.mkdir(parents=True, exist_ok=True)
    sb_dir.mkdir(parents=True, exist_ok=True)

    topics_log_path = BASE_DIR / channel_key / "topics_log.json"
    existing_topics = json.loads(topics_log_path.read_text(encoding="utf-8")) if topics_log_path.exists() else []
    used_titles = [t.get("topic", "") for t in existing_topics] + [p.stem for p in vid_dir.glob("*.mp4")]

    if channel_key in ("history-facts", "urdu-history"):
        live_context = fetch_history_context()
        context_label = "Real historical events from Wikipedia On This Day (use or inspire from these where interesting)"
    elif channel_key == "multiverse":
        live_context = []
        context_label = "Prioritize Avengers: Doomsday, Doctor Doom, Secret Wars, Fantastic Four, X-Men, and Earth-616 (~85-90%), with only occasional major DCU movie updates (~10-15%)"
    else:
        live_context = fetch_ai_news_context()
        context_label = "Recent trending AI & tech headlines from Hacker News (use or inspire from these where interesting)"

    context_block = "\n".join(f"- {c}" for c in live_context[:12]) if live_context else "None"

    uploaded_log = json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else {}
    top_videos = fetch_top_performing_videos(channel_key, uploaded_log, api_key)
    stats_block = (
        "\n".join(f"- {v}" for v in top_videos)
        if top_videos
        else "- Focus on high-curiosity mysteries, specific iconic civilizations/buzzwords, and quick 45s analogies."
    )

    winning_formula = (
        cfg.get("winning_style")
        or (
            "PROVEN VIRAL FORMULA: Use 'The Only People...', 'Lost Ancient Tech', or 'Bizarre Ancient Laws/Mysteries' hooks."
            if channel_key in ("history-facts", "urdu-history")
            else "PROVEN VIRAL FORMULA: Explain a hot AI buzzword in 45 seconds using one instant everyday analogy (e.g. 'USB-C for AI')."
        )
    )

    is_urdu = cfg.get("language") == "Urdu"
    lang_rules = (
        "LANGUAGE RULES (CRITICAL): Write 'narration' in natural conversational Pakistani Urdu using Arabic/Urdu script (for ur-PK-AsadNeural TTS), "
        "write 'caption' in crisp, easy-to-read Roman Urdu (Latin alphabet <= 14 words), "
        "and write 'title' and 'description' in Roman Urdu / English mix ending with #shorts #urdu. "
        "End narration with an engaging question in Urdu followed by: 'Video ko like, comment aur channel ko subscribe zaroor karein!'"
        if is_urdu
        else "End narration with a quick engaging question followed by: 'Please like, comment, and subscribe to get more info like this, and support the channel!'"
    )

    prompt = (
        f"Generate {count} distinct, high-retention YouTube Shorts scripts for the channel '{cfg['channel_title']}' "
        f"about {cfg['niche']}.\n"
        f"{winning_formula}\n"
        f"TOP PERFORMING VIDEOS ON THIS CHANNEL (replicate these winning angles, hooks, and keyword styles):\n{stats_block}\n\n"
        f"{context_label}:\n{context_block}\n\n"
        f"Do NOT repeat any of these existing topics: {used_titles[-30:]}.\n"
        "Return strict JSON with key 'shorts' containing a list of objects, each with:\n"
        "- 'slug': short lowercase underscore slug (e.g. 'ancient_baghdad_battery')\n"
        "- 'title': catchy YouTube Short title under 85 chars ending with #shorts\n"
        "- 'description': 1-2 sentence description with 3 hashtags\n"
        "- 'art_query': 2-3 word museum/historical search query for background art (e.g. 'ancient roman armor', 'astronomical clock')\n"
        "- 'segments': list of 4 objects, each with 'header' (2-4 uppercase words), "
        "'broll_query' (2-3 word stock video search query like 'burning fire', 'circuit board', 'ancient ruins'), "
        "'comic_query' (for multiverse/comic topics: 2-3 word character/comic visual query like 'superhero comic', 'Doctor Doom cosplay', 'Superman comic'; empty string otherwise), "
        "'caption' (1 short punchy sentence <= 14 words), and 'narration' (1-2 spoken sentences, ~35-55s total across 4 segments; use ONLY standard commas, periods, '?', and '!'—never use em-dashes '—', ellipses '...', or hyphenated name-compounds like 'Stark-level'). "
        f"{lang_rules}"
    )

    result = call_gemini(api_key, prompt)
    shorts = result.get("shorts", [])
    today = dt.date.today().isoformat()
    banner_rel = str((BASE_DIR / cfg["banner"]).resolve())
    bg_music_path = BASE_DIR / channel_key / "assets" / "bg_music.mp3"
    pexels_key = os.environ.get("PEXELS_API_KEY", "").strip()
    pixabay_key = os.environ.get("PIXABAY_API_KEY", "").strip()

    rendered = 0
    used_media = load_used_media(channel_key)
    with tempfile.TemporaryDirectory() as art_tmp:
        art_tmp_dir = Path(art_tmp)
        for idx, item in enumerate(shorts[:count]):
            slug = "".join(c if c.isalnum() or c == "_" else "_" for c in item["slug"].lower()).strip("_")[:40]
            stem = f"{today}_{idx+1:02d}_{slug}"
            sb_path = sb_dir / f"{stem}.json"
            mp4_path = vid_dir / f"{stem}.mp4"
            meta_path = vid_dir / f"{stem}.metadata.json"

            art_path = None
            if channel_key in ("history-facts", "urdu-history") and item.get("art_query"):
                art_path = fetch_met_art_image(item["art_query"], art_tmp_dir / f"{stem}.jpg", used_urls=used_media)

            segments = []
            for s_idx, seg in enumerate(item["segments"][:4]):
                broll_path = None
                comic_path = None
                broll_q = seg.get("broll_query", "")
                comic_q = seg.get("comic_query", "")
                if channel_key == "multiverse" and s_idx in (1, 2) and (comic_q or broll_q):
                    comic_out = art_tmp_dir / f"{stem}_comic_{s_idx}.jpg"
                    comic_path = fetch_comic_image(comic_q or broll_q, comic_out, pixabay_key=pixabay_key, used_urls=used_media)
                if not comic_path and broll_q and (pexels_key or pixabay_key):
                    clip_out = art_tmp_dir / f"{stem}_s{s_idx}.mp4"
                    broll_path = (
                        fetch_pexels_video(pexels_key, broll_q, clip_out, used_urls=used_media)
                        or fetch_pixabay_video(pixabay_key, broll_q, clip_out, used_urls=used_media)
                    )
                if channel_key == "multiverse" and not broll_path and not comic_path and (comic_q or broll_q):
                    comic_out = art_tmp_dir / f"{stem}_comic_{s_idx}.jpg"
                    comic_path = fetch_comic_image(comic_q or broll_q, comic_out, pixabay_key=pixabay_key, used_urls=used_media)

                img = ""
                if comic_path:
                    img = str(comic_path)
                elif s_idx in (0, 1) and art_path:
                    img = str(art_path)
                elif s_idx == 3:
                    img = banner_rel
                seg_rate = "+14%" if (channel_key == "multiverse" and s_idx == 0) else ("+6%" if (channel_key == "multiverse" and s_idx in (1, 2)) else cfg.get("rate", "+0%"))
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
                "rate": cfg.get("rate", "+0%"),
                "pitch": cfg.get("pitch", "+0Hz"),
                "style": cfg.get("style", "default"),
                "accent_rgb": cfg["accent_rgb"],
                "segments": segments,
            }
            if bg_music_path.exists():
                sb_payload["bg_music"] = str(bg_music_path.resolve())

            sb_path.write_text(json.dumps(sb_payload, indent=2), encoding="utf-8")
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
            try:
                await build_short(sb_path, mp4_path)
                existing_topics.append({"date": today, "format": "short", "topic": item["title"], "file": mp4_path.name})
                rendered += 1
            except Exception as exc:
                print(f"Warning: failed rendering {channel_key}/{stem}.mp4 ({exc}); skipping.", flush=True)
                mp4_path.unlink(missing_ok=True)
                meta_path.unlink(missing_ok=True)

    topics_log_path.write_text(json.dumps(existing_topics, indent=2), encoding="utf-8")
    save_used_media(channel_key, used_media)
    return rendered


async def main() -> None:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY not set; skipping cloud generation.", flush=True)
        return

    uploaded_log = json.loads(LOG_PATH.read_text(encoding="utf-8")) if LOG_PATH.exists() else {}

    for channel_key in ["history-facts", "ai-news", "urdu-history", "urdu-ai", "multiverse"]:
        vid_dir = BASE_DIR / channel_key / "videos"
        all_mp4s = list(vid_dir.glob("*.mp4"))
        unuploaded = [p for p in all_mp4s if f"{channel_key}/{p.name}" not in uploaded_log]
        print(f"[{channel_key}] total={len(all_mp4s)}, unuploaded={len(unuploaded)}", flush=True)

        if len(unuploaded) < 3:
            try:
                await generate_for_channel(api_key, channel_key, count=3)
            except Exception as exc:
                print(f"Warning: generation failed for {channel_key} ({exc}); continuing.", flush=True)


if __name__ == "__main__":
    asyncio.run(main())

"""
Render the first 6 Urdu Shorts (3 for Anjani Tareekh, 3 for AI Urdu Brief)
using ur-PK-AsadNeural voiceover and Roman Urdu captions.
"""

from __future__ import annotations

import asyncio
import datetime as dt
import json
from pathlib import Path

from render_short import build_short

BASE_DIR = Path(__file__).resolve().parent.parent
URDU_HIST_BANNER = str((BASE_DIR / "urdu-history/assets/channel_banner.jpg").resolve())
URDU_AI_BANNER = str((BASE_DIR / "urdu-ai/assets/channel_banner.jpg").resolve())

URDU_HISTORY_BATCH = [
    {
        "slug": "urdu_short_01_sparta_gravestones",
        "title": "Sparta Mein Sirf In 2 Logon Ki Qabar Par Naam Likha Jata Tha #urdu #history #shorts",
        "description": "Qadeem Sparta mein aam logon ko qabar par naam likhne ki ijazat nahi thi. #anjanitareekh #sparta #urdu #shorts",
        "tags": ["urdu history", "sparta", "anjani tareekh", "history facts urdu", "shorts"],
        "segments": [
            ("SPARTA KA QANOON", "Qadeem Sparta mein har kisi ki qabar par naam nahi likha jata tha.", "قدیم اسپارٹا میں عام لوگوں، حتیٰ کہ بادشاہوں کی قبروں پر بھی نام نہیں لکھا جاتا تھا۔", URDU_HIST_BANNER),
            ("SIRF DO LOG", "Sirf jang mein shaheed sipahi aur bacha paida karte waqt wafat pane wali maa.", "اسپارٹا کے قانون کے مطابق صرف دو لوگوں کی قبر پر نام لکھنے کی اجازت تھی: جنگ میں مرنے والا سپاہی، اور بچے کی پیدائش کے دوران وفات پانے والی ماں۔", ""),
            ("IS KI WAJAH", "Sparta dono ko shehar ke liye sab se bari qurbani samajhta tha.", "کیونکہ اسپارٹا دونوں کو شہر کے دفاع کے لیے سب سے بڑی قربانی سمجھتا تھا۔", ""),
            ("LIKE & SUBSCRIBE", "Video ko like, comment aur Anjani Tareekh ko subscribe zaroor karein!", "آپ کو یہ تاریخی حقیقت کیسی لگی؟ ویڈیو کو لائک، کمنٹ اور انجانی تاریخ کو سبسکرائب ضرور کریں۔", URDU_HIST_BANNER),
        ],
    },
    {
        "slug": "urdu_short_02_baghdad_battery",
        "title": "2,000 Saal Purani Mitti Ki Handi Jo Bijli Banati Thi? #urdu #mystery #shorts",
        "description": "Baghdad Battery ke naam se mashhoor 2,000 saal purani cheez ka raaz kya hai? #baghdad #history #urdu #shorts",
        "tags": ["baghdad battery", "urdu history", "anjani tareekh", "mystery urdu", "shorts"],
        "segments": [
            ("QADEEM TECH", "1936 mein Baghdad ke qareeb 2,000 saal purani mitti ki handi mili.", "انیس سو چھتیس میں بغداد کے قریب مزدوروں کو دو ہزار سال پرانی مitti کی ایک عجیب ہانڈی ملی۔", URDU_HIST_BANNER),
            ("HAIRAAN KUN TEST", "Is mein tanbay ka cylinder aur lohe ki rod thi—jo sirke se 1 volt bijli banati hai.", "اس کے اندر تانبے کا سلنڈر اور لوہے کی سلاخ تھی۔ سائنسدانوں نے جب اس میں سرکہ ڈالا تو اس نے تقریباً ایک وولٹ بجلی پیدا کی۔", ""),
            ("ASAL RAAZ", "Kuch mahireen kehte hain yeh zewarat par sona charhane ke kaam aati thi.", "کچھ ماہرین کا ماننا ہے کہ یہ زیورات پر سونا چڑھانے کے کام آتی تھی، جبکہ کچھ اسے محض تحریریں محفوظ رکھنے کا برتن کہتے ہیں۔", ""),
            ("LIKE & SUBSCRIBE", "Aap kya samajhte hain? Like, comment aur subscribe zaroor karein!", "آپ کے خیال میں یہ واقعی بیٹری تھی؟ ویڈیو کو لائک، کمنٹ اور سبسکرائب ضرور کریں۔", URDU_HIST_BANNER),
        ],
    },
    {
        "slug": "urdu_short_03_cleopatra_timeline",
        "title": "Cleopatra Pyramids Se Zyada iPhone Ke Qareeb Thi! #urdu #history #facts #shorts",
        "description": "Misr ki tareekh aap ke khayal se kahin zyada purani hai! #cleopatra #pyramids #urdu #shorts",
        "tags": ["cleopatra", "pyramids", "urdu history", "anjani tareekh", "shorts"],
        "segments": [
            ("WAQT KA JADU", "Cleopatra Pyramids se zyada iPhone ke zamane ke qareeb thi!", "کیا آپ جانتے ہیں کہ ملکہ قلوپطرہ، اہرامِ مصر کے بننے سے زیادہ آئی فون کی ایجاد کے قریب تھی؟", URDU_HIST_BANNER),
            ("GREAT PYRAMID", "Great Pyramid of Giza taqreeban 2560 BC mein bana tha.", "اہرامِ مصر تقریباً دو ہزار پانچ سو ساٹھ قبل مسیح میں تعمیر ہوئے تھے، یعنی آج سے ساڑھے چار ہزار سال پہلے۔", ""),
            ("CLEOPATRA", "Cleopatra 30 BC mein hukumat karti thi—2,500 saal baad!", "جبکہ قلوپطرہ نے تیس قبل مسیح میں حکومت کی، یعنی اہرام بننے کے تقریباً ڈھائی ہزار سال بعد۔", ""),
            ("LIKE & SUBSCRIBE", "iPhone aur Cleopatra mein sirf 2,037 saal ka farq tha! Like & subscribe karein.", "اور قلوپطرہ سے پہلے آئی فون تک صرف دو ہزار سینتیس سال کا فرق ہے۔ مزید معلومات کے لیے لائک، کمنٹ اور سبسکرائب کریں۔", URDU_HIST_BANNER),
        ],
    },
]

URDU_AI_BATCH = [
    {
        "slug": "urdu_short_01_mcp_explained",
        "title": "MCP Kya Hai? AI Ka USB-C 45 Seconds Mein Samjhein! #ai #mcp #urdu #shorts",
        "description": "Model Context Protocol (MCP) AI agents ko har app aur tool se asani se jorta hai. #aiurdubrief #urdu #shorts",
        "tags": ["mcp", "ai urdu", "ai agents", "ai urdu brief", "shorts"],
        "segments": [
            ("AI KA USB-C", "Aaj kal har koi MCP ki baat kar raha hai—aakhir yeh hai kya?", "آج کل ٹیک کی دنیا میں ہر کوئی ایم سی پی یعنی ماڈل کانٹیکسٹ پروٹوکول کی بات کر رہا ہے۔", URDU_AI_BANNER),
            ("PURANA MASLA", "Pehle har AI app ko har tool se jorne ke liye alag code likhna parta tha.", "پہلے کسی بھی اے آئی ماڈل کو آپ کے گوگل ڈرائیو، گٹ ہب یا ڈیٹا بیس سے جوڑنے کے لیے الگ الگ کسٹم کوڈ لکھنا پڑتا تھا۔", ""),
            ("MCP KA HAL", "MCP bilkul USB-C ki tarah ek universal plug hai har AI agent ke liye.", "ایم سی پی بالکل یو ایس بی سی کی طرح ایک یونیورسل پلگ ہے۔ ایک بار سرور بنائیں اور ہر اے آئی ایجنٹ اسے آسانی سے استعمال کر سکتا ہے۔", ""),
            ("LIKE & SUBSCRIBE", "AI ki har nayi update ke liye like, comment aur subscribe zaroor karein!", "اے آئی کی ہر نئی اپڈیٹ آسان اردو میں جاننے کے لیے ویڈیو کو لائک، کمنٹ اور سبسکرائب ضرور کریں۔", URDU_AI_BANNER),
        ],
    },
    {
        "slug": "urdu_short_02_lora_explained",
        "title": "LoRA Kya Hai? Apne Laptop Par Giant AI Model Kaise Customize Karein #ai #lora #urdu #shorts",
        "description": "Low-Rank Adaptation (LoRA) se aap kam memory mein apna AI model train kar sakte hain. #aiurdu #shorts",
        "tags": ["lora", "ai urdu", "machine learning urdu", "ai urdu brief", "shorts"],
        "segments": [
            ("APNA AI MODEL", "Bina supercomputer ke giant AI model ko customize kaise karein?", "بڑے اے آئی ماڈل کو شروع سے ٹرین کرنے میں کروڑوں لگتے ہیں، تو پھر لوگ اپنے لیپ ٹاپ پر انہیں کسٹمائز کیسے کر لیتے ہیں؟", URDU_AI_BANNER),
            ("LORA KA RAAZ", "LoRA asal model ko freeze kar ke sirf chote adapter layers train karta hai.", "اس کا راز ہے لورا یعنی لو رینک ایڈاپٹیشن۔ یہ پورے ماڈل کو چھیڑنے کے بجائے اسے فریز کر کے صرف چھوٹے ایڈاپٹر ٹرین کرتا ہے۔", ""),
            ("CHOTA SIZE", "Yeh adapters aksar 100 MB se bhi kam hote hain aur seconds mein swap ho jate hain.", "یہ ایڈاپٹرز اکثر سو ایم بی سے بھی کم ہوتے ہیں اور آپ کوڈنگ، آرٹ یا اردو کے لیے الگ الگ ایڈاپٹر پلگ کر سکتے ہیں۔", ""),
            ("LIKE & SUBSCRIBE", "Kya aap apna AI model banana chahenge? Like, comment aur subscribe karein!", "کیا آپ بھی اپنا اے آئی ماڈل بنانا چاہیں گے؟ کمنٹ میں بتائیں اور چینل کو سبسکرائب ضرور کریں۔", URDU_AI_BANNER),
        ],
    },
    {
        "slug": "urdu_short_03_moe_explained",
        "title": "Mixture of Experts: Top AI Models Apna Poora Dimagh Kyun Nahi Chalate? #ai #moe #urdu #shorts",
        "description": "MoE architecture har sawal ke liye sirf chand mahir sub-networks use karta hai. #aiurdubrief #shorts",
        "tags": ["moe", "mixture of experts", "ai urdu", "ai urdu brief", "shorts"],
        "segments": [
            ("SMART AI", "Top AI models har lafz par apna poora dimagh kyun nahi chalate?", "جب آپ کسی بڑے اے آئی ماڈل سے سوال پوچھتے ہیں تو وہ ہر لفظ پر اپنا پورا نیورل نیٹ ورک استعمال نہیں کرتا۔", URDU_AI_BANNER),
            ("EXPERTS TEAM", "MoE mein ek model ko kayi chote specialist hisson mein baant diya jata hai.", "مکسچر آف ایکسپرٹس میں ایک بڑے ماڈل کو کئی چھوٹے ماہر حصوں میں تقسیم کر دیا جاتا ہے، جیسے کوڈنگ، میتھ یا زبان کا ماہر۔", ""),
            ("ROUTER KA KAAM", "Ek router har sawal ke liye sirf 2 ya 4 best experts ko active karta hai.", "ایک اسمارٹ راؤٹر سوال دیکھ کر صرف دو یا چار متعلقہ ایکسپرٹس کو جگاتا ہے اور باقی کو آرام کرنے دیتا ہے۔", ""),
            ("LIKE & SUBSCRIBE", "Is se speed tez aur kharcha kam hota hai! Like, comment & subscribe karein.", "اسی وجہ سے بڑے ماڈلز تیز اور سستے چلتے ہیں۔ مزید ویڈیوز کے لیے لائک، کمنٹ اور سبسکرائب کریں۔", URDU_AI_BANNER),
        ],
    },
]


async def run_batch() -> None:
    sem = asyncio.Semaphore(3)
    today = dt.date.today().isoformat()
    tasks = []

    async def process_one(channel_key: str, channel_title: str, voice: str, accent: list[int], item: dict) -> None:
        async with sem:
            sb_dir = BASE_DIR / channel_key / "storyboards"
            vid_dir = BASE_DIR / channel_key / "videos"
            sb_dir.mkdir(parents=True, exist_ok=True)
            vid_dir.mkdir(parents=True, exist_ok=True)

            sb_path = sb_dir / f"{item['slug']}.json"
            mp4_path = vid_dir / f"{item['slug']}.mp4"
            meta_path = vid_dir / f"{item['slug']}.metadata.json"

            sb_path.write_text(
                json.dumps(
                    {
                        "channel_title": channel_title,
                        "voice": voice,
                        "accent_rgb": accent,
                        "segments": [
                            {"header": h, "caption": c, "narration": n, "image": img}
                            for h, c, n, img in item["segments"]
                        ],
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            meta_path.write_text(
                json.dumps(
                    {
                        "channel_key": channel_key,
                        "title": item["title"],
                        "description": item["description"],
                        "tags": item["tags"],
                        "video_file": str(mp4_path),
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            if not mp4_path.exists():
                print(f"Rendering {channel_key}/{item['slug']}...", flush=True)
                await build_short(sb_path, mp4_path)
                print(f"Done: {mp4_path.name}", flush=True)

    for item in URDU_HISTORY_BATCH:
        tasks.append(process_one("urdu-history", "Anjani Tareekh", "ur-PK-AsadNeural", [212, 175, 55], item))
    for item in URDU_AI_BATCH:
        tasks.append(process_one("urdu-ai", "AI Urdu Brief", "ur-PK-AsadNeural", [0, 212, 255], item))

    await asyncio.gather(*tasks)

    for channel_key, batch in [("urdu-history", URDU_HISTORY_BATCH), ("urdu-ai", URDU_AI_BATCH)]:
        log_path = BASE_DIR / channel_key / "topics_log.json"
        log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
        existing = {entry.get("topic") for entry in log}
        for item in batch:
            if item["title"] not in existing:
                log.append({"date": today, "format": "short", "topic": item["title"], "file": f"{item['slug']}.mp4"})
        log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")

    print("URDU BATCH 1 COMPLETE (6 SHORTS RENDERED)!", flush=True)


if __name__ == "__main__":
    asyncio.run(run_batch())

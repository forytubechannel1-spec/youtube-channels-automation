"""
Batch 6: Create storyboards, metadata.json, and render 10 more YouTube Shorts (5 per channel).
"""

from __future__ import annotations

import asyncio
import datetime as dt
import json
from pathlib import Path

from render_short import build_short

BASE_DIR = Path(__file__).resolve().parent.parent
HIST_BANNER = str((BASE_DIR / "history-facts/assets/channel_banner.jpg").resolve())
AI_BANNER = str((BASE_DIR / "ai-news/assets/channel_banner.jpg").resolve())

HISTORY_BATCH = [
    {
        "slug": "short_31_ancient_roman_urine_tax",
        "title": "Why Ancient Rome Taxed Urine (And Why It Was Valuable) #history #rome #shorts",
        "description": "Emperor Vespasian taxed urine collected from public toilets for Roman laundries. #rome #history #shorts",
        "tags": ["ancient rome", "vespasian", "weird history", "history facts", "shorts"],
        "segments": [
            ("WEIRD TAX", "Ancient Rome actually taxed urine—and it was big business.", "In ancient Rome, Emperor Vespasian introduced a tax on something nobody expected: urine collected from public latrines.", HIST_BANNER),
            ("WHY URINE?", "Ammonia in aged urine was used to bleach wool and tan leather.", "Roman fullers—the dry cleaners of the ancient world—needed ammonia from aged urine to wash tunics bright white and soften leather.", ""),
            ("MONEY DOESN'T SMELL", "When his son complained, Vespasian held a coin to his nose.", "Legend says his son Titus complained about the gross tax, so Vespasian held a gold coin to Titus's nose and said: money doesn't smell.", ""),
            ("THE LEGACY", "Public urinals in France and Italy are still nicknamed after Vespasian.", "Even today, public street urinals in parts of Europe are still named after him. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_32_voynich_manuscript",
        "title": "The 600-Year-Old Book Nobody on Earth Can Read #history #mystery #shorts",
        "description": "The Voynich Manuscript is written in an unknown script with bizarre plant drawings. #voynich #mystery #history #shorts",
        "tags": ["voynich manuscript", "unsolved mystery", "medieval book", "history facts", "shorts"],
        "segments": [
            ("UNREADABLE BOOK", "There's a 600-year-old book that top codebreakers still can't translate.", "Carbon-dated to the early 1400s, the Voynich Manuscript is filled with looping handwriting that no linguist or cryptographer has ever cracked.", HIST_BANNER),
            ("STRANGE ART", "Its pages show bizarre plants, zodiac charts, and tiny bathing figures.", "Alongside the unknown alphabet are detailed drawings of plants that don't exist on Earth, astronomical diagrams, and mysterious recipes.", ""),
            ("WW2 CODEBREAKERS", "Even World War II codebreakers and modern AI couldn't decode it.", "World War Two codebreakers, medieval scholars, and even modern AI models have all tried—and failed—to read a single page.", ""),
            ("STILL A MYSTERY", "Whether it's a lost language, a cipher, or an elaborate hoax remains unknown.", "Is it a lost language, an unbreakable cipher, or a medieval hoax? Nobody knows yet. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_33_albert_einstein_president",
        "title": "The Time Albert Einstein Was Offered the Presidency of a Country #history #einstein #shorts",
        "description": "In 1952, Israel's prime minister offered Albert Einstein the presidency. #einstein #history #facts #shorts",
        "tags": ["albert einstein", "history facts", "science history", "world history", "shorts"],
        "segments": [
            ("SURPRISE OFFER", "In 1952, Albert Einstein was asked to become president of a country.", "Most people know Albert Einstein as the greatest physicist of the 20th century—but he was almost a head of state too.", HIST_BANNER),
            ("THE LETTER", "Israel's prime minister offered him the presidency after Chaim Weizmann died.", "In 1952, after Israel's first president passed away, Prime Minister David Ben-Gurion officially offered the role to Einstein.", ""),
            ("HIS REPLY", "Einstein politely declined, saying he lacked the people skills for politics.", "Deeply moved, Einstein politely said no—explaining that he had spent his life dealing with equations, not politics and people.", ""),
            ("FAMOUS QUOTE", "He joked that politics is for the moment, while equations are for eternity.", "He once remarked that equations are for eternity—sticking to physics instead. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_34_hannibal_elephants_alps",
        "title": "How Hannibal Marched War Elephants Over the Freezing Alps #history #rome #shorts",
        "description": "In 218 BC, Carthaginian general Hannibal crossed the Alps to surprise Rome. #hannibal #rome #history #shorts",
        "tags": ["hannibal", "carthage", "ancient rome", "war elephants", "shorts"],
        "segments": [
            ("IMPOSSIBLE MARCH", "In 218 BC, a general marched war elephants over the snowy Alps.", "Rome thought the towering, freezing Alps made Italy impossible to invade from the north—until Hannibal proved them wrong.", HIST_BANNER),
            ("THE ARMY", "Hannibal led tens of thousands of soldiers, horses, and 37 elephants.", "Carthaginian general Hannibal set out with tens of thousands of troops, cavalry, and thirty-seven African war elephants.", ""),
            ("FIRE & VINEGAR", "When boulders blocked the trail, soldiers cracked rock with fire and vinegar.", "Facing sheer ice, rockslides, and mountain ambushes, his engineers heated boulders with bonfires and poured sour wine to crack the path.", ""),
            ("SHOCKING ROME", "Though half his army was lost, he stunned Rome on its own soil.", "He lost nearly half his forces in the snow, yet stunned Rome with years of victories. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_35_ancient_ketchup_medicine",
        "title": "When Ketchup Was Sold as Medicine in the 1830s #history #foodhistory #shorts",
        "description": "Before it topped fries, tomato ketchup was marketed as Dr. Miles's pills for digestion. #ketchup #history #shorts",
        "tags": ["ketchup history", "food history", "weird history", "history facts", "shorts"],
        "segments": [
            ("MEDICAL SAUCE", "In the 1830s, tomato ketchup was sold in pharmacies as medicine.", "Next time you dip fries in ketchup, remember: in 1834, Americans bought it as a cure for an upset stomach.", HIST_BANNER),
            ("DR. BENNETT", "A physician named John Cook Bennett claimed tomatoes cured indigestion.", "Doctor John Cook Bennett published papers praising tomatoes—and soon entrepreneurs turned tomato ketchup into concentrated medicinal pills.", ""),
            ("PILL WARS", "Rival companies fought 'tomato pill wars' in newspapers.", "Copycats flooded drugstores with fake 'extract of tomato' pills, sparking wild newspaper ads until the craze collapsed around 1850.", ""),
            ("CONDIMENT ERA", "Decades later, Henry Heinz popularized the sweet tomato ketchup we know.", "Only decades later did sweet, vinegar-rich ketchup become the burger staple we know today. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
]

AI_BATCH = [
    {
        "slug": "short_31_kv_cache_explained",
        "title": "The Hidden Trick That Stops AI From Re-Reading Your Whole Chat #ai #llm #shorts",
        "description": "KV caching saves previous token math so chatbots stay fast in long conversations. #kvcache #ai #shorts",
        "tags": ["kv cache", "llm inference", "ai engineering", "ai news", "shorts"],
        "segments": [
            ("CHAT SPEED", "Why doesn't an AI slow to a crawl on message #20 of a long chat?", "Every time you send a new message in a long AI chat, why doesn't the model take ten times longer to reply?", AI_BANNER),
            ("KV CACHE", "The secret is KV Caching—saving past attention math in memory.", "The trick is called KV Caching. When the AI reads your earlier messages, it saves its Key and Value attention matrices in GPU memory.", ""),
            ("NO RE-WORK", "On the next word, it only computes the new token and reuses the cache.", "So when it generates the next word, it only computes math for that one new token and reuses everything already cached.", ""),
            ("THE TRADEOFF", "That's why long chats use lots of GPU memory—and why prompt caching saves money.", "That cache eats GPU memory fast, which is why APIs charge less for cached prompts. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_32_diffusion_models_explained",
        "title": "How AI Image Generators Turn Random Static Into Art #ai #diffusion #shorts",
        "description": "Diffusion models learn to remove noise step-by-step until a crisp image appears. #diffusion #aiart #shorts",
        "tags": ["diffusion models", "ai art", "generative ai", "machine learning", "shorts"],
        "segments": [
            ("STATIC TO ART", "How does an AI turn pure TV static into a photorealistic image?", "When you type a prompt into an AI image generator, it doesn't paint from left to right—it starts with pure random static.", AI_BANNER),
            ("FORWARD NOISE", "During training, AI watches millions of photos get blurred into noise.", "During training, engineers take real photos and gradually add static until nothing is recognizable, teaching the model to reverse each step.", ""),
            ("DENOISING", "At generation time, it removes noise in 20 to 50 guided steps.", "When you enter a prompt, the model predicts and subtracts tiny amounts of noise over dozens of steps—sculpting your image out of static.", ""),
            ("BEYOND IMAGES", "The same math now powers AI video, 3D assets, and even protein design.", "Diffusion now powers AI video, music, and medical protein design too. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_33_function_calling_tools",
        "title": "How AI Actually Clicks Buttons and Runs Code (Tool Calling) #ai #aiagents #shorts",
        "description": "Structured tool calling turns language models from talkers into doers. #toolcalling #ai #shorts",
        "tags": ["tool calling", "function calling", "ai agents", "ai news", "shorts"],
        "segments": [
            ("TALKING TO DOING", "An AI is just text—so how does it check weather or edit your files?", "A language model only outputs text—so how on Earth does an AI agent search the web, run Python, or send an email?", AI_BANNER),
            ("JSON SCHEMAS", "The AI outputs a structured JSON request naming a tool and arguments.", "The secret is tool calling. Instead of answering you directly, the model outputs a tiny structured JSON command—like get_weather city Tokyo.", ""),
            ("THE RUNNER", "Your app runs that real function and feeds the result back to the AI.", "The host app executes that real code safely, gets the live result, and passes it right back into the AI's context.", ""),
            ("AGENT SUPERPOWER", "Looping tool calls is what turns a chatbot into an autonomous agent.", "Repeating that loop is what makes modern AI agents work. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_34_system_prompts_explained",
        "title": "The Secret Instruction Every AI App Hides Before Your Chat #ai #prompting #shorts",
        "description": "System prompts set an AI's role, rules, tone, and boundaries before you type a word. #systemprompt #ai #shorts",
        "tags": ["system prompt", "prompt engineering", "llm", "ai tips", "shorts"],
        "segments": [
            ("HIDDEN RULES", "Before you type 'hi,' every AI app already gave the model secret instructions.", "When you open a coding assistant or customer support bot, you're never starting with a blank slate.", AI_BANNER),
            ("SYSTEM PROMPT", "Developers put a hidden 'system prompt' at the very top of the conversation.", "At the very top of the context sits a hidden system prompt—defining the AI's persona, formatting rules, and safety boundaries.", ""),
            ("HOW TO USE IT", "Writing your own custom instructions gives you way better answers.", "When you set Custom Instructions in ChatGPT or Gemini, you're writing your own system prompt so you don't repeat preferences.", ""),
            ("PRO HABIT", "Specify audience, tone, and output format once—save hours later.", "Define your role, format, and rules once in a system prompt. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_35_ai_watermarking_c2pa",
        "title": "How Tech Companies Are Watermarking AI Videos & Photos (C2PA) #ai #deepfakes #shorts",
        "description": "Cryptographic content credentials track whether media came from a camera or AI. #c2pa #aivideo #shorts",
        "tags": ["c2pa", "ai watermarking", "deepfakes", "ai news", "shorts"],
        "segments": [
            ("REAL OR AI?", "As AI video gets hyper-realistic, how will we tell what's real?", "AI images and videos are getting so realistic that human eyes can barely spot the difference anymore.", AI_BANNER),
            ("C2PA CREDENTIALS", "Cameras and AI tools are adding tamper-evident cryptographic metadata.", "Instead of relying on visible watermarks that can be cropped out, major tech firms are adopting C2PA—cryptographic Content Credentials.", ""),
            ("INVISIBLE SIGNALS", "Audio and pixel watermarks like SynthID survive compression and screenshots.", "Alongside metadata, invisible pixel and audio watermarks embed patterns that survive cropping, compression, and screenshots.", ""),
            ("DIGITAL TRUST", "Provenance labels are becoming standard across YouTube and social apps.", "Verifying where media came from is becoming essential online. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
]


async def run_batch() -> None:
    sem = asyncio.Semaphore(4)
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
                ),
                encoding="utf-8",
            )

            if not mp4_path.exists():
                print(f"Rendering {channel_key}/{item['slug']}...", flush=True)
                await build_short(sb_path, mp4_path)
                print(f"Done: {mp4_path.name}", flush=True)

    for item in HISTORY_BATCH:
        tasks.append(process_one("history-facts", "The Fact Ledger", "en-US-AndrewNeural", [212, 175, 55], item))
    for item in AI_BATCH:
        tasks.append(process_one("ai-news", "Neural Brief", "en-US-ChristopherNeural", [0, 212, 255], item))

    await asyncio.gather(*tasks)

    for channel_key, batch in [("history-facts", HISTORY_BATCH), ("ai-news", AI_BATCH)]:
        log_path = BASE_DIR / channel_key / "topics_log.json"
        log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
        existing = {entry.get("topic") for entry in log}
        for item in batch:
            if item["title"] not in existing:
                log.append({"date": today, "format": "short", "topic": item["title"], "file": f"{item['slug']}.mp4"})
        log_path.write_text(json.dumps(log, indent=2), encoding="utf-8")

    print("BATCH 6 COMPLETE (10 SHORTS RENDERED)!", flush=True)


if __name__ == "__main__":
    asyncio.run(run_batch())

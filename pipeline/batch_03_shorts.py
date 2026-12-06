"""
Batch 3: Create storyboards, metadata.json, and render 10 more YouTube Shorts (5 per channel).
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
        "slug": "short_16_greek_fire",
        "title": "The Lost Ancient Superweapon That Burned on Water #history #byzantine #shorts",
        "description": "Byzantine Greek Fire was so secret its exact recipe is still unknown today. #greekfire #history #shorts",
        "tags": ["greek fire", "byzantine empire", "ancient weapons", "history facts", "shorts"],
        "segments": [
            ("LOST WEAPON", "The Byzantine Empire had a weapon that burned even on water.", "For centuries, the Byzantine Empire guarded a terrifying secret weapon called Greek Fire—flames that burned right on top of ocean water.", HIST_BANNER),
            ("HOW IT WORKED", "Ships sprayed pressurized liquid fire from bronze tubes.", "Mounted on warships, pressurized bronze siphons blasted a sticky liquid that ignited on contact and resisted normal water.", ""),
            ("STATE SECRET", "The recipe was split among families so no one person knew it all.", "To keep enemies from copying it, the empire kept the formula a strict state secret, dividing steps among different specialists.", ""),
            ("STILL LOST", "When the empire fell, the exact formula vanished forever.", "When the empire declined, the exact recipe vanished—and historians still haven't replicated it with 100 percent certainty. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_17_year_without_summer",
        "title": "1816: The Year Earth Had No Summer #history #climate #facts #shorts",
        "description": "A massive volcanic eruption in Indonesia caused snow in June across Europe and America. #1816 #history #shorts",
        "tags": ["year without summer", "1816", "tambora", "world history", "shorts"],
        "segments": [
            ("FROZEN JUNE", "In 1816, snow fell in June and lakes froze in July.", "In the summer of 1816, frost killed crops across North America and snow fell in Europe in the middle of June.", HIST_BANNER),
            ("THE CAUSE", "A year earlier, Mount Tambora erupted in Indonesia.", "The culprit was half a world away: in 1815, Mount Tambora in Indonesia erupted in the largest volcanic explosion in recorded history.", ""),
            ("GLOBAL ASH", "Volcanic ash blocked sunlight and dropped global temperatures.", "Massive clouds of ash and sulfur circled the globe, dimming the sun and triggering severe food shortages.", ""),
            ("SURPRISING ART", "Trapped indoors by storms, Mary Shelley wrote Frankenstein.", "Even literature changed: stuck indoors during that gloomy summer in Switzerland, Mary Shelley wrote Frankenstein. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_18_spartan_eulogy",
        "title": "The Only People Who Got Gravestones in Ancient Sparta #history #sparta #shorts",
        "description": "Spartan law reserved marked graves for just two kinds of citizens. #sparta #ancientgreece #history #shorts",
        "tags": ["sparta", "ancient greece", "spartans", "history facts", "shorts"],
        "segments": [
            ("SPARTAN LAW", "In ancient Sparta, almost nobody was allowed a marked gravestone.", "In ancient Sparta, even kings rarely got elaborate monuments—almost every grave was completely unmarked.", HIST_BANNER),
            ("ONLY TWO GROUPS", "Only soldiers who died in battle and women who died in childbirth.", "According to ancient accounts, Spartan law allowed engraved names for only two groups: men killed in battle, and women who died in childbirth.", ""),
            ("WHY BOTH?", "Spartans viewed both as sacrificing their lives for the city.", "To Sparta, both risked everything to give the city its next generation of defenders.", ""),
            ("HARSH HONOR", "It shows how deeply duty shaped every part of Spartan life.", "That rare honor reveals just how fiercely duty shaped Spartan society. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_19_eiffel_tower_summer",
        "title": "Why the Eiffel Tower Grows Taller Every Summer #history #paris #facts #shorts",
        "description": "Thermal expansion makes the Eiffel Tower up to 15 cm taller in summer heat. #eiffeltower #science #history #shorts",
        "tags": ["eiffel tower", "paris history", "science facts", "history facts", "shorts"],
        "segments": [
            ("GROWING TOWER", "The Eiffel Tower actually grows up to 6 inches taller in summer.", "Believe it or not, the Eiffel Tower isn't always the same height—it grows up to fifteen centimeters taller every summer.", HIST_BANNER),
            ("IRON EXPANSION", "Built in 1889 from puddle iron, it expands in hot weather.", "Completed in 1889 out of over eighteen thousand iron pieces, the metal expands when heated by the summer sun.", ""),
            ("IT LEANS TOO", "The sun even makes the top tilt slightly away from the heat.", "Because one side heats up faster than the shaded side, the tip even leans slightly away from the sun during the day.", ""),
            ("WINTER SHRINK", "When winter cold returns, it shrinks right back down.", "Once winter temperatures return, the iron contracts back to normal. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_20_mansa_musa_gold",
        "title": "The Richest Person in History Who Accidentally Crashed Egypt's Economy #history #africa #shorts",
        "description": "Mansa Musa gave away so much gold on his 1324 pilgrimage that prices spiked for a decade. #mansamusa #history #shorts",
        "tags": ["mansa musa", "richest person", "mali empire", "history facts", "shorts"],
        "segments": [
            ("UNMATCHED WEALTH", "The richest person in history once crashed a country's economy by being generous.", "In 1324, Mansa Musa—ruler of the Mali Empire—traveled across the Sahara with a caravan of tens of thousands of people.", HIST_BANNER),
            ("RIVER OF GOLD", "Caravans carried tons of pure gold across North Africa.", "His entourage carried tons of pure gold, and wherever he stopped, he handed it out freely to the poor and built mosques.", ""),
            ("CAIRO CRASH", "In Cairo, he spent so much gold that its value collapsed.", "In Cairo, he flooded the market with so much gold that its value plummeted—and prices stayed inflated for over a decade.", ""),
            ("LEGACY", "He even tried borrowing gold back to fix the local economy.", "On his return trip, he actually borrowed gold back at high interest to help stabilize Cairo's market. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
]

AI_BATCH = [
    {
        "slug": "short_16_lora_fine_tuning",
        "title": "How LoRA Lets You Customize Giant AI Models on a Laptop #ai #lora #shorts",
        "description": "Low-Rank Adaptation freezes the base model and trains tiny adapter weights. #lora #finetuning #ai #shorts",
        "tags": ["lora", "fine tuning", "ai engineering", "llm", "shorts"],
        "segments": [
            ("CUSTOM AI", "How do developers customize a 70-billion-parameter AI without a supercomputer?", "Training a giant AI model from scratch costs millions—so how do indie developers customize one on a single GPU?", AI_BANNER),
            ("THE SECRET", "LoRA freezes the main model and trains tiny adapter layers.", "The trick is called LoRA, or Low-Rank Adaptation. Instead of updating billions of weights, it freezes the base model.", ""),
            ("TINY ADAPTERS", "Adapters are often under 100 MB and snap on like cartridges.", "It only trains tiny mathematical adapter matrices alongside the model—often smaller than a single video file.", ""),
            ("PLUG & PLAY", "You can swap LoRA adapters for coding, art styles, or tone in seconds.", "That means one base model can wear dozens of specialized hats in seconds. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_17_quantization_4bit",
        "title": "What 4-Bit Quantization Does to AI Models (Explained Simply) #ai #localai #shorts",
        "description": "Shrinking AI weights from 16-bit to 4-bit cuts memory by 4x. #quantization #ai #shorts",
        "tags": ["quantization", "local ai", "llm", "ai news", "shorts"],
        "segments": [
            ("SHRINKING AI", "How can a massive AI model shrink 4x smaller and still stay smart?", "Ever wonder how a huge AI model that needed a server rack suddenly runs on a gaming laptop?", AI_BANNER),
            ("PRECISION", "Standard weights use 16-bit decimals—quantization rounds them to 4-bit.", "Normally, each number inside an AI uses 16 or 32 bits of precision. Four-bit quantization rounds those numbers into compact buckets.", ""),
            ("THE PAYOFF", "Memory usage drops up to 75% with minimal accuracy loss.", "That cuts VRAM usage by roughly seventy-five percent and speeds up token generation—while keeping most of the intelligence intact.", ""),
            ("LOCAL POWER", "Quantization is why local AI runs on everyday hardware today.", "Without quantization, running strong open-weight models at home would be impossible. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_18_mixture_of_experts",
        "title": "Mixture of Experts (MoE): Why Top AI Models Don't Use Their Whole Brain #ai #moe #shorts",
        "description": "MoE models route each token to only a few specialized sub-networks. #moe #ai #llm #shorts",
        "tags": ["mixture of experts", "moe", "ai architecture", "ai news", "shorts"],
        "segments": [
            ("SMART ROUTING", "Today's biggest AI models only use a fraction of their brain per word.", "When you ask a frontier AI a question, it doesn't actually wake up its entire neural network for every word.", AI_BANNER),
            ("EXPERTS", "Mixture of Experts splits the model into specialized sub-networks.", "Using Mixture of Experts—or MoE—the model is divided into dozens of smaller specialist sub-networks.", ""),
            ("THE ROUTER", "A router picks just 2 or 4 experts for each token.", "A lightweight router looks at each token and sends it to only the top two or four experts needed—skipping the rest.", ""),
            ("FAST & HUGE", "You get giant-model knowledge at small-model speed.", "That gives you massive knowledge capacity while running fast and cheap. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_19_ai_hallucination_citations",
        "title": "3 Ways to Stop AI From Lying to You #ai #aitips #ainews #shorts",
        "description": "Simple prompting and tool habits that cut AI hallucinations dramatically. #aitips #ai #shorts",
        "tags": ["ai tips", "hallucinations", "prompt engineering", "ai news", "shorts"],
        "segments": [
            ("STOP LIES", "AI still makes things up—here are 3 fast ways to stop it.", "Even the smartest AI models still hallucinate facts occasionally—here are three habits that cut errors fast.", AI_BANNER),
            ("TIP 1 & 2", "Give it your source text, and tell it 'say I don't know if unsure.'", "First, paste or attach your real source documents. Second, explicitly tell the model: if it's not in the text, say you don't know.", ""),
            ("TIP 3", "Use web-grounded search or code execution to verify claims.", "Third, use tools—let the AI run Python for math or search live sources for current facts instead of guessing from memory.", ""),
            ("TRUST BUT VERIFY", "Grounding + tool verification turns AI into a reliable partner.", "Grounding and verification turn AI from a guesser into a real assistant. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_20_ai_robotics_foundation",
        "title": "Why Humanoid Robots Suddenly Got Smarter in 2026 #ai #robotics #shorts",
        "description": "Vision-language-action models are teaching robots general skills instead of rigid code. #robotics #ai #shorts",
        "tags": ["robotics", "humanoid robots", "vla", "ai news", "shorts"],
        "segments": [
            ("ROBOT LEAP", "Why are humanoid robots suddenly folding laundry and sorting boxes?", "For decades, robots could only repeat one rigid factory motion over and over—until AI changed the rules.", AI_BANNER),
            ("VLA MODELS", "Vision-Language-Action models connect sight and speech directly to motion.", "New Vision-Language-Action models let a robot see a messy table, understand a spoken request, and plan hand movements directly.", ""),
            ("SIMULATION", "Robots practice millions of hours in physics simulators overnight.", "Instead of programming every joint by hand, engineers train robots across millions of virtual hours in physics simulators.", ""),
            ("NEXT FRONTIER", "Physical AI is moving from labs into real warehouses and homes.", "Physical AI is finally stepping out of the lab. Subscribe to Neural Brief.", AI_BANNER),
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

    print("BATCH 3 COMPLETE (10 SHORTS RENDERED)!", flush=True)


if __name__ == "__main__":
    asyncio.run(run_batch())

"""
Batch 5: Create storyboards, metadata.json, and render 10 more YouTube Shorts (5 per channel).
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
        "slug": "short_26_roman_fast_food",
        "title": "Ancient Romans Had Drive-Thru Style Fast Food Counters #history #rome #shorts",
        "description": "Pompeii excavations uncovered dozens of colorful street-food thermopolia. #pompeii #rome #history #shorts",
        "tags": ["ancient rome", "pompeii", "thermopolium", "history facts", "shorts"],
        "segments": [
            ("ANCIENT FAST FOOD", "Ancient Romans didn't cook at home—they ate at street-food counters.", "If you walked through ancient Pompeii, you wouldn't just find temples and villas—you'd find fast food on almost every corner.", HIST_BANNER),
            ("THERMOPOLIA", "Called 'thermopolia,' they had clay jars built right into stone counters.", "Called thermopolia, these bustling shops had large clay pots sunk into marble counters to keep hot stews and spiced wine ready to serve.", ""),
            ("NO KITCHENS", "Most working-class Roman apartments didn't even have kitchens.", "Most city apartments had no kitchens at all, so grabbing hot lentils, salted fish, or roasted duck on the street was daily life.", ""),
            ("FROZEN IN TIME", "Archaeologists even found painted menus and leftovers in Pompeii.", "In Pompeii, volcanic ash preserved painted counter menus and actual food scraps inside the jars. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_27_first_alarm_clock_plato",
        "title": "How Plato Built the World's First Alarm Clock 2,400 Years Ago #history #greece #shorts",
        "description": "The philosopher Plato used a clever water clock that whistled like a kettle. #plato #history #shorts",
        "tags": ["plato", "alarm clock", "ancient greece", "inventions", "shorts"],
        "segments": [
            ("ANCIENT ALARM", "Over 2,400 years ago, the philosopher Plato built a water-powered alarm clock.", "Before smartphones or mechanical bells, the Greek philosopher Plato had a clever way to wake his students on time.", HIST_BANNER),
            ("WATER PRESSURE", "Water dripped slowly from a top vessel into a sealed lower chamber.", "Water dripped steadily through the night from an upper jar into a lower sealed container.", ""),
            ("THE WHISTLE", "When the water filled up, trapped air blasted through a whistle.", "Once the water hit a certain level at dawn, it forced trapped air out through a small whistle—making a loud whistling sound.", ""),
            ("EARLY RISER", "Engineers still admire its simple physics today.", "It was essentially a kettle-whistle alarm powered only by gravity and water. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_28_great_molasses_flood",
        "title": "The 1919 Disaster Where a Wave of Molasses Flooded Boston #history #weirdhistory #shorts",
        "description": "A 2.3-million-gallon tank burst in 1919, sending a 25-foot wave through Boston. #boston #history #shorts",
        "tags": ["boston molasses flood", "1919", "weird history", "history facts", "shorts"],
        "segments": [
            ("STICKY DISASTER", "In 1919, a 25-foot wave of molasses tore through downtown Boston.", "It sounds like a cartoon, yet on January 15, 1919, a giant steel tank in Boston burst—releasing over two million gallons of molasses.", HIST_BANNER),
            ("35 MPH WAVE", "The dark syrupy wave rushed at 35 miles per hour, crushing buildings.", "Moving at thirty-five miles per hour, the heavy wave snapped steel elevated-train pillars and swept houses off their foundations.", ""),
            ("WHY IT HAPPENED", "The tank was poorly built and warmed up on an unseasonably mild day.", "Investigators later found the tank was rushed during World War One with steel too thin to hold the fermenting syrup.", ""),
            ("LINGERING SCENT", "Locals claimed you could still smell molasses on hot summer days for decades.", "Cleanup took weeks using seawater—and locals said the streets smelled sweet on hot days for decades. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_29_ancient_egypt_toothpaste",
        "title": "What Ancient Egyptians Used as Toothpaste (5,000 Years Ago) #history #egypt #shorts",
        "description": "An ancient papyrus recipe mixed rock salt, mint, iris flowers, and pepper. #egypt #history #shorts",
        "tags": ["ancient egypt", "toothpaste history", "history facts", "daily life", "shorts"],
        "segments": [
            ("ANCIENT HYGIENE", "Ancient Egyptians invented breath-freshening toothpaste 5,000 years ago.", "Long before modern mint tubes, ancient Egyptians were mixing their own toothpowder from crushed minerals and herbs.", HIST_BANNER),
            ("THE RECIPE", "A surviving papyrus lists rock salt, dried iris flowers, mint, and pepper.", "A fourth-century papyrus describes a recipe using rock salt, mint, dried iris flowers, and grains of pepper.", ""),
            ("THE DOWNSIDE", "Sand in their bread and harsh powders wore down tooth enamel.", "While it freshened breath, stone-ground flour left grit in bread that—mixed with abrasive salt—wore down teeth fast.", ""),
            ("MODERN STUDY", "Dentists who recreated the formula said it actually cleaned surprisingly well.", "Modern dentists who tested the ancient formula noted it cleaned teeth effectively—even if it stung a bit. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_30_operation_mincemeat",
        "title": "How One Fake Spy Fooled Hitler in World War II #history #ww2 #shorts",
        "description": "Operation Mincemeat used a briefcase of fake letters to mislead German intelligence. #ww2 #espionage #shorts",
        "tags": ["operation mincemeat", "ww2 history", "espionage", "history facts", "shorts"],
        "segments": [
            ("GENIUS DECEPTION", "In 1943, the Allies fooled the Axis using a fictional British officer.", "In 1943, British intelligence pulled off one of the boldest deceptions in military history—called Operation Mincemeat.", HIST_BANNER),
            ("THE BRIEFCASE", "They planted fake invasion plans on a body washed ashore in Spain.", "They created a complete fake identity—Major William Martin—complete with love letters, theater stubs, and a chained briefcase.", ""),
            ("THE BAIT", "German spies copied the fake letters saying Allies would invade Greece.", "When the body washed ashore in Spain, Axis agents photographed the secret letters claiming Allies would skip Sicily and hit Greece.", ""),
            ("THE PAYOFF", "Axis forces shifted troops away from Sicily right before the real landing.", "Axis commanders moved troops away from Sicily—saving thousands of Allied lives when the real invasion began. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
]

AI_BATCH = [
    {
        "slug": "short_26_transformer_attention",
        "title": "The 'Attention' Mechanism That Sparked the Entire AI Boom #ai #transformers #shorts",
        "description": "Self-attention lets AI connect words across whole paragraphs at once. #transformers #llm #ai #shorts",
        "tags": ["transformer", "self attention", "ai explained", "deep learning", "shorts"],
        "segments": [
            ("2017 BREAKTHROUGH", "Almost every modern AI model runs on one 2017 idea: Attention.", "Before 2017, AI read sentences one word at a time and forgot the beginning by the end.", AI_BANNER),
            ("SELF-ATTENTION", "Transformers look at every word in a sentence simultaneously.", "Then came the Transformer architecture. Its secret weapon—self-attention—compares every word in a prompt to every other word at once.", ""),
            ("CONTEXT LINK", "It knows 'it' refers to 'the trophy' or 'the suitcase' based on meaning.", "That's how the model instantly knows whether the word bank means a river edge or a financial building.", ""),
            ("PARALLEL SPEED", "Parallel processing let labs scale models to trillions of words.", "Because GPUs can compute attention in parallel, AI exploded into the chatbots and agents we use today. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_27_ai_temperature_setting",
        "title": "What 'Temperature' Actually Does in AI Models #ai #prompting #shorts",
        "description": "Low temperature makes AI factual and steady; high temperature makes it creative. #ai #aitips #shorts",
        "tags": ["temperature", "ai settings", "prompt engineering", "llm", "shorts"],
        "segments": [
            ("HIDDEN DIAL", "There's a single AI setting that controls creativity vs accuracy.", "If you've ever used an AI playground or API, you've seen a slider called temperature—usually between zero and two.", AI_BANNER),
            ("PROBABILITY", "AI predicts a probability list for the next word—not just one answer.", "At every word, an AI calculates probabilities for thousands of possible next tokens.", ""),
            ("LOW VS HIGH", "Temperature 0 picks the safest word; higher values take wilder risks.", "At temperature zero, it almost always picks the top, safest choice—great for coding and facts. Turn it up, and it samples surprising words for brainstorming.", ""),
            ("PRO TIP", "Use low temperature for code and data, medium for writing.", "Tune temperature to match your task instead of leaving it on default. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_28_ai_data_centers_energy",
        "title": "Why AI Companies Are Buying Nuclear & Solar Power Plants #ai #energy #shorts",
        "description": "Training and running giant AI clusters requires gigawatts of clean power. #ai #datacenter #tech #shorts",
        "tags": ["ai energy", "data centers", "nuclear power", "ai news", "shorts"],
        "segments": [
            ("POWER HUNGRY", "Why are tech giants signing giant power deals just to run AI?", "Training and running frontier AI models takes so much electricity that tech companies are locking in entire power plants.", AI_BANNER),
            ("GPU CLUSTERS", "Tens of thousands of GPUs running 24/7 generate massive heat.", "A single large AI data center packs tens of thousands of specialized chips running nonstop—requiring megawatts of power and liquid cooling.", ""),
            ("CLEAN BASELOAD", "Nuclear, geothermal, and solar-plus-battery deals are surging.", "Because AI clusters run day and night, tech firms are investing heavily in nuclear restarts, geothermal, and battery-backed renewables.", ""),
            ("EFFICIENCY RACE", "Smaller, faster chips and models are cutting energy per query too.", "At the same time, smarter chips and quantization are slashing energy per answer. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_29_ai_voice_agents_realtime",
        "title": "How Real-Time Voice AI Responds Without Awkward Pauses #ai #voiceai #shorts",
        "description": "Streaming audio-to-audio models cut latency below 300 milliseconds. #voiceai #ainews #shorts",
        "tags": ["voice ai", "real time ai", "multimodal", "ai news", "shorts"],
        "segments": [
            ("ZERO LAG", "How do new voice AIs interrupt and reply in under 300 milliseconds?", "Old voice assistants made you wait two full seconds after speaking—so what changed?", AI_BANNER),
            ("OLD PIPELINE", "Old assistants chained speech-to-text, an LLM, and text-to-speech.", "Previously, your voice had to be transcribed to text, processed by a language model, and then converted back to audio—three separate delays.", ""),
            ("NATIVE AUDIO", "New streaming models listen and speak audio tokens directly.", "Native audio models skip text in the middle. They stream audio in and audio out continuously, picking up tone and interruptions naturally.", ""),
            ("EVERYDAY USE", "Customer support, language tutors, and hands-free assistants are transforming.", "That sub-second speed makes voice AI feel like a real conversation. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_30_ai_open_evals_leaderboard",
        "title": "How Blind Head-to-Head Battles Rank the Best AI Models #ai #ainews #shorts",
        "description": "Crowdsourced blind A/B testing reveals which AI models humans actually prefer. #ai #llm #shorts",
        "tags": ["chatbot arena", "ai rankings", "llm evals", "ai news", "shorts"],
        "segments": [
            ("BLIND TASTE TEST", "How do researchers figure out which AI model is actually the best?", "With new AI models launching every week, marketing charts can get confusing—so researchers use blind head-to-head battles.", AI_BANNER),
            ("HOW IT WORKS", "You type one prompt, get two anonymous answers, and vote.", "In blind arenas, you type one prompt and see two replies side by side from mystery models—then vote on which one is better.", ""),
            ("ELO RATINGS", "Just like chess, winning against tough models boosts a model's Elo score.", "Only after you vote are the model names revealed, updating a chess-style Elo rating across hundreds of thousands of real prompts.", ""),
            ("HONEST SIGNAL", "Real human preference beats cherry-picked demos every time.", "Blind testing keeps everyone honest about what actually works. Subscribe to Neural Brief.", AI_BANNER),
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

    print("BATCH 5 COMPLETE (10 SHORTS RENDERED)!", flush=True)


if __name__ == "__main__":
    asyncio.run(run_batch())

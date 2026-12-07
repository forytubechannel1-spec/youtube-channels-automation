"""
Batch 4: Create storyboards, metadata.json, and render 10 more YouTube Shorts (5 per channel).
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
        "slug": "short_21_alexander_gordian_knot",
        "title": "How Alexander the Great Solved an 'Impossible' Puzzle #history #facts #shorts",
        "description": "When no one could untie the Gordian Knot, Alexander used his sword. #alexander #history #shorts",
        "tags": ["alexander the great", "gordian knot", "ancient history", "history facts", "shorts"],
        "segments": [
            ("IMPOSSIBLE KNOT", "An ancient prophecy said whoever untied the Gordian Knot would rule Asia.", "In 333 BC, Alexander the Great reached a city with a legendary wagon tied by an impossible knot—the Gordian Knot.", HIST_BANNER),
            ("THE PROPHECY", "For centuries, kings and scholars tried—and failed—to find the ends.", "Prophecy promised that whoever untied it would conquer all of Asia, yet no one could even find where the rope began or ended.", ""),
            ("THE SHORTCUT", "Alexander studied it for a moment, drew his sword, and sliced it in half.", "Legend says Alexander stared at the tangled rope, drew his sword, and sliced it clean through—or pulled out the central pin.", ""),
            ("THE LESSON", "Sometimes winning means changing how you look at the problem.", "He didn't follow the rules of the puzzle—and went on to build a massive empire. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_22_medieval_animal_trials",
        "title": "In Medieval Europe, Animals Could Be Put on Trial in Court #history #weirdhistory #shorts",
        "description": "Pigs, rats, and beetles were assigned real defense lawyers in medieval courts. #medieval #history #shorts",
        "tags": ["medieval history", "animal trials", "weird history", "history facts", "shorts"],
        "segments": [
            ("BIZARRE LAW", "In medieval Europe, animals could be sued and given real defense lawyers.", "Believe it or not, between the 13th and 18th centuries, European courts regularly put animals on trial.", HIST_BANNER),
            ("THE DEFENDANTS", "Pigs, cows, and even swarms of beetles were summoned to court.", "Farm pigs accused of hurting people, or rats and weevils destroying crops, received official court summonses.", ""),
            ("REAL LAWYERS", "A famous lawyer once defended rats by arguing the roads were too dangerous.", "In 1522, French lawyer Bartholomew Chassenée defended local rats by arguing they couldn't attend court safely because of cats along the roads.", ""),
            ("STRANGE JUSTICE", "Courts treated animal trials with total legal seriousness.", "Judges demanded strict legal procedure even for pests. Subscribe to The Fact Ledger for more weird history.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_23_ancient_olympics_nude",
        "title": "Why Ancient Greek Olympians Competed Completely Naked #history #olympics #shorts",
        "description": "The word 'gymnasium' literally comes from the Greek word for naked. #olympics #greece #history #shorts",
        "tags": ["ancient olympics", "ancient greece", "olympics history", "history facts", "shorts"],
        "segments": [
            ("OLYMPIC FACT", "Ancient Greek Olympians didn't wear jerseys—they competed completely naked.", "At the first ancient Olympic Games in 776 BC, athletes wore loincloths—until one runner's slipped off mid-race.", HIST_BANNER),
            ("THE ORIGIN", "The word 'gymnasium' comes from 'gymnos,' meaning naked.", "Soon after, competing nude became standard—and that's why the word gymnasium comes from the Greek word gymnos, meaning naked.", ""),
            ("FAIR PLAY", "No clothes meant no hidden weapons and equal footing for every athlete.", "Historians say it also prevented anyone from hiding weapons or disguising their identity, while celebrating athletic form.", ""),
            ("ONLY AT FIRST", "Modern Olympics brought clothes back in 1896.", "When the modern Olympics launched in 1896, uniforms returned—thankfully for TV viewers. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_24_napoleon_height_myth",
        "title": "Was Napoleon Actually Short? The Truth Behind the Myth #history #napoleon #shorts",
        "description": "French inches and British cartoons created history's most famous height myth. #napoleon #history #shorts",
        "tags": ["napoleon", "history myths", "french history", "history facts", "shorts"],
        "segments": [
            ("HEIGHT MYTH", "Napoleon wasn't actually short—he was average height for his time.", "Everyone pictures Napoleon Bonaparte as tiny, yet at around five foot six, he was actually average—or slightly above average—for a Frenchman in 1800.", HIST_BANNER),
            ("FRENCH INCHES", "His height was recorded as 5'2 in French inches—which equals ~5'6 today.", "French inches were longer than British inches. His autopsy read five-foot-two in French units, which translates to roughly five-foot-six.", ""),
            ("THE NICKNAME", "His tall Imperial Guard made him look small by comparison.", "He also surrounded himself with towering Imperial Guards, earning the affectionate nickname Le Petit Caporal.", ""),
            ("PROPAGANDA", "British cartoonists turned the confusion into mocking propaganda.", "British cartoonists ran with the joke, and the myth stuck for two centuries. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_25_ancient_maya_chocolate",
        "title": "When Chocolate Was Literally Used as Money #history #chocolate #shorts",
        "description": "In ancient Mesoamerica, cacao beans could buy food, clothes, and even wages. #maya #aztec #history #shorts",
        "tags": ["chocolate history", "aztecs", "maya", "history facts", "shorts"],
        "segments": [
            ("SWEET MONEY", "For centuries in Mesoamerica, chocolate literally grew on trees as cash.", "Long before chocolate bars existed, cacao beans were so valuable in ancient Mesoamerica that people used them as money.", HIST_BANNER),
            ("PRICE LIST", "Aztec records show 100 cacao beans could buy a turkey or daily wages.", "Historical records show you could buy a fresh avocado for three cacao beans, or a whole turkey for one hundred.", ""),
            ("COUNTERFEITS", "People even made fake cacao beans out of clay and wax.", "Cacao was so trusted as currency that counterfeiters hollowed out bean shells and stuffed them with mud or wax.", ""),
            ("ROYAL DRINK", "Rulers drank it bitter and spiced—not sweet.", "Back then it was served bitter, frothy, and spiced with chili—not sugar. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
]

AI_BATCH = [
    {
        "slug": "short_21_ai_embeddings_explained",
        "title": "How AI Turns Words Into Coordinates (Embeddings Explained) #ai #embeddings #shorts",
        "description": "Vector embeddings let AI measure meaning instead of just matching keywords. #embeddings #ai #shorts",
        "tags": ["embeddings", "vector database", "ai explained", "machine learning", "shorts"],
        "segments": [
            ("WORD MATH", "How does AI know 'king minus man plus woman' equals 'queen'?", "How does an AI know that puppy and dog are close in meaning, even though they share zero letters?", AI_BANNER),
            ("EMBEDDINGS", "Embeddings turn words and sentences into lists of numbers called vectors.", "The secret is embeddings. AI converts words, images, and paragraphs into coordinates on a giant multi-dimensional map.", ""),
            ("MEANING MAP", "Similar ideas sit close together—different ideas sit far apart.", "On that map, coffee and espresso sit right next to each other, while bicycle sits miles away.", ""),
            ("SEARCH MAGIC", "That's how AI search finds answers by meaning, not exact words.", "That math powers semantic search, recommendations, and RAG systems. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_22_tokens_explained",
        "title": "Why AI Doesn't Read Words—It Reads Tokens #ai #llm #ainews #shorts",
        "description": "Tokenization explains why AI struggles to count letters in a word. #tokens #llm #ai #shorts",
        "tags": ["tokens", "tokenization", "llm", "ai explained", "shorts"],
        "segments": [
            ("THE LETTER TRICK", "Why do some AI models struggle to count the R's in 'strawberry'?", "Ever wonder why an AI can write complex Python code, yet sometimes fail to count the letters in strawberry?", AI_BANNER),
            ("TOKENS", "AI models don't see individual letters—they see chunks called tokens.", "Before reading your prompt, an AI chops text into numeric chunks called tokens—roughly three-quarters of a word each.", ""),
            ("CHUNK BLINDNESS", "To the model, 'strawberry' might just be two numbers.", "Because the model sees token IDs instead of individual characters, it has to guess spelling from patterns unless it uses tools.", ""),
            ("COST & SPEED", "Tokens are also how AI APIs measure speed and pricing.", "Understanding tokens explains both AI quirks and API pricing. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_23_ai_speculative_decoding",
        "title": "The Clever Trick That Makes AI Answer 2x Faster #ai #speed #ainews #shorts",
        "description": "Speculative decoding pairs a tiny draft model with a giant verifier model. #ai #inference #shorts",
        "tags": ["speculative decoding", "ai speed", "llm inference", "ai news", "shorts"],
        "segments": [
            ("2X FASTER AI", "How are AI labs making giant models type twice as fast without losing smarts?", "Generating one word at a time from a giant AI model is slow—so engineers invented speculative decoding.", AI_BANNER),
            ("DRAFT & VERIFY", "A tiny fast model guesses the next 5 words—the big model checks them at once.", "A tiny, super-fast draft model guesses the next five tokens, and the giant model verifies all five in a single pass.", ""),
            ("ZERO QUALITY LOSS", "If the big model agrees, all 5 words appear instantly.", "Whenever the big model agrees, you get five tokens for the price of one step—with mathematically identical quality.", ""),
            ("SILENT SPEEDUP", "You've probably already felt this speedup in modern chatbots.", "It's one of the smartest speed tricks behind modern AI. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_24_rlhf_vs_rlaif",
        "title": "How AI Learns Good Manners (RLHF Explained in 45s) #ai #rlhf #shorts",
        "description": "Reinforcement Learning from Human Feedback shapes raw text predictors into helpful assistants. #rlhf #ai #shorts",
        "tags": ["rlhf", "ai alignment", "machine learning", "ai news", "shorts"],
        "segments": [
            ("RAW VS HELPFUL", "A raw AI trained on the internet doesn't know how to be an assistant.", "When an AI finishes pre-training on internet text, it's great at predicting words—but terrible at following instructions.", AI_BANNER),
            ("HUMAN FEEDBACK", "Human trainers rank two answers and reward the safer, clearer one.", "That's where RLHF comes in: Reinforcement Learning from Human Feedback. Trainers compare two AI replies and pick the better one.", ""),
            ("REWARD MODEL", "A reward model learns human preferences and guides thousands of updates.", "A reward model learns those preferences and trains the AI to be helpful, clear, and honest.", ""),
            ("THE TRANSFORMATION", "RLHF is what turned raw predictors into ChatGPT and Gemini.", "It's the bridge between autocomplete and a real assistant. Subscribe to Neural Brief.", AI_BANNER),
        ],
    },
    {
        "slug": "short_25_ai_agents_memory",
        "title": "Why Memory Is the Missing Piece for Personal AI Assistants #ai #aiagents #shorts",
        "description": "Episodic and semantic memory let AI agents remember your preferences across weeks. #aimemory #aiagents #shorts",
        "tags": ["ai memory", "ai agents", "personal ai", "ai news", "shorts"],
        "segments": [
            ("GOLDFISH AI", "Most AI chats forget everything about you the moment you open a new tab.", "Right now, most AI tools have amnesia—every new chat starts from scratch.", AI_BANNER),
            ("THREE MEMORIES", "Next-gen agents use working, episodic, and long-term memory.", "Modern AI agents are adding three layers: short-term context, episodic logs of past tasks, and long-term user preferences.", ""),
            ("WHY IT CLICKS", "An AI that remembers your style saves you from repeating prompts.", "When an agent remembers your tone, file paths, and schedule, it stops feeling like a tool and starts acting like a teammate.", ""),
            ("CONTROL MATTERS", "The best systems let you view, edit, and delete what they remember.", "With transparent memory controls, personal AI is leveling up fast. Subscribe to Neural Brief.", AI_BANNER),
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

    print("BATCH 4 COMPLETE (10 SHORTS RENDERED)!", flush=True)


if __name__ == "__main__":
    asyncio.run(run_batch())

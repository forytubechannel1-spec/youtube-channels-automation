"""
Batch-create storyboards, metadata.json, and render 18 YouTube Shorts (9 per channel).
"""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from render_short import build_short

BASE_DIR = Path(__file__).resolve().parent.parent

HIST_IMG_1 = r"C:\Users\Robert Albert\.gemini\antigravity\brain\f7da2986-174b-4893-8b5e-07fd9b5ae1f6\alexandria_scene1_hook_1796323723648.jpg"
HIST_IMG_2 = r"C:\Users\Robert Albert\.gemini\antigravity\brain\f7da2986-174b-4893-8b5e-07fd9b5ae1f6\alexandria_scene2_fire_1796323732472.jpg"
HIST_BANNER = r"C:\Users\Robert Albert\.gemini\antigravity\scratch\youtube-channels\history-facts\assets\channel_banner.jpg"

AI_IMG_1 = r"C:\Users\Robert Albert\.gemini\antigravity\brain\f7da2986-174b-4893-8b5e-07fd9b5ae1f6\scene_1_hook_ai_agent_vs_chatbot_1796323722010.jpg"
AI_BANNER = r"C:\Users\Robert Albert\.gemini\antigravity\scratch\youtube-channels\ai-news\assets\channel_banner.jpg"

HISTORY_SHORTS = [
    {
        "slug": "short_02_cleopatra_timeline",
        "title": "Cleopatra Lived Closer to the iPhone Than the Pyramids #history #facts #shorts",
        "description": "The timeline of ancient Egypt is way older than most people realize. #history #cleopatra #pyramids #shorts",
        "tags": ["cleopatra", "pyramids", "ancient egypt", "history facts", "shorts"],
        "segments": [
            ("TIMELINE SHOCK", "Cleopatra lived closer to the iPhone than to the Great Pyramids.", "Cleopatra lived closer in time to the invention of the iPhone than to the building of the Great Pyramid of Giza.", HIST_IMG_1),
            ("THE PYRAMIDS", "The Great Pyramid was built around 2560 BC.", "The Great Pyramid was completed around 2560 BC, over four thousand five hundred years ago.", ""),
            ("CLEOPATRA", "Cleopatra ruled Egypt around 30 BC—2,500 years later.", "Cleopatra ruled Egypt around 30 BC. That is roughly two thousand five hundred years after the pyramids were built.", HIST_IMG_2),
            ("MODERN DAY", "From Cleopatra to the first iPhone in 2007 was only ~2,037 years.", "From Cleopatra to the first iPhone in 2007 was only two thousand thirty-seven years. Subscribe to The Fact Ledger for more mind-bending history.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_03_antikythera_computer",
        "title": "The 2,000-Year-Old Ancient Greek Computer #history #mystery #shorts",
        "description": "Divers found a bronze gear-driven computer from 100 BC. #history #antikythera #ancienttech #shorts",
        "tags": ["antikythera mechanism", "ancient technology", "greek history", "history facts", "shorts"],
        "segments": [
            ("LOST TECH", "In 1901, divers found a 2,000-year-old analog computer.", "In 1901, sponge divers off a Greek island pulled up a corroded lump of bronze that rewrote history.", HIST_IMG_1),
            ("THE GEARS", "The Antikythera Mechanism had at least 30 precision bronze gears.", "Known as the Antikythera Mechanism, it contained at least thirty interlocking bronze gears built around 100 BC.", ""),
            ("WHAT IT DID", "It predicted eclipses, moon phases, and Olympic Games dates.", "By turning a hand crank, ancient astronomers could predict solar eclipses, moon phases, and even the dates of the Olympic Games.", HIST_IMG_2),
            ("THE MYSTERY", "Nothing that complex appeared again for over 1,000 years.", "Nothing this mechanically complex appeared again for over a thousand years. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_04_napoleon_rabbits",
        "title": "The Time Napoleon Was Defeated by Rabbits #history #weirdhistory #shorts",
        "description": "Napoleon Bonaparte once lost a battle to a swarm of hungry rabbits. #history #napoleon #facts #shorts",
        "tags": ["napoleon", "weird history", "history facts", "funny history", "shorts"],
        "segments": [
            ("WEIRD HISTORY", "Napoleon conquered empires—but lost a battle to rabbits.", "Napoleon Bonaparte conquered half of Europe, yet one of his most humiliating defeats came from a swarm of rabbits.", HIST_IMG_2),
            ("THE HUNT", "In 1807, his chief of staff gathered hundreds of rabbits for a celebration hunt.", "In 1807, after signing a peace treaty, his chief of staff gathered hundreds—maybe thousands—of rabbits for a celebratory hunt.", ""),
            ("THE TWIST", "They used tame farm rabbits that charged straight at Napoleon.", "Instead of running away, the tame farm rabbits saw Napoleon as the guy bringing food—and charged straight at his legs.", HIST_IMG_1),
            ("THE RETREAT", "Napoleon had to retreat to his carriage as they swarmed him.", "Overwhelmed, the French emperor literally had to retreat to his carriage. Subscribe to The Fact Ledger for more strange history.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_05_oxford_older_than_aztecs",
        "title": "Oxford University Is Older Than the Aztec Empire #history #facts #shorts",
        "description": "Teaching at Oxford began centuries before Tenochtitlan was founded. #oxford #aztecs #history #shorts",
        "tags": ["oxford university", "aztec empire", "history timeline", "history facts", "shorts"],
        "segments": [
            ("TIMELINE TWIST", "Oxford University is older than the Aztec Empire.", "Oxford University was already teaching students more than two hundred years before the Aztec Empire even existed.", HIST_IMG_1),
            ("OXFORD 1096", "Teaching at Oxford began around 1096 AD.", "Historians trace teaching at Oxford back to 1096, and it grew rapidly in the 1100s.", ""),
            ("AZTECS 1428", "The Aztec Triple Alliance didn't form until 1428.", "Meanwhile, the Aztec capital Tenochtitlan was founded in 1325, and the Aztec Empire formed in 1428.", HIST_IMG_2),
            ("PERSPECTIVE", "History overlaps in ways we rarely picture.", "History overlaps in ways we rarely picture. Subscribe to The Fact Ledger for more surprising timelines.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_06_roman_concrete",
        "title": "Why Roman Concrete Lasts 2,000 Years (And Ours Crumbles) #history #rome #shorts",
        "description": "Scientists finally cracked the secret behind self-healing Roman concrete. #rome #engineering #history #shorts",
        "tags": ["roman concrete", "ancient rome", "engineering history", "history facts", "shorts"],
        "segments": [
            ("ANCIENT SECRET", "Roman harbors still stand after 2,000 years of ocean waves.", "Modern concrete starts crumbling within decades, yet Roman sea walls have survived two thousand years of pounding waves.", HIST_IMG_2),
            ("THE INGREDIENTS", "Romans mixed volcanic ash with hot quicklime.", "Scientists recently discovered Romans didn't just use volcanic ash—they used hot mixing with quicklime.", ""),
            ("SELF-HEALING", "Tiny lime clasts react with water to seal new cracks automatically.", "That left tiny white lime pockets inside the concrete. When cracks form and water enters, the lime reacts and seals the crack itself.", HIST_IMG_1),
            ("LOST & FOUND", "Ancient engineers solved durability before modern chemistry existed.", "Ancient engineers built self-healing concrete two millennia ago. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_07_shortest_war",
        "title": "The Shortest War in History Lasted 38 Minutes #history #facts #shorts",
        "description": "The Anglo-Zanzibar War of 1896 ended before lunch. #history #war #facts #shorts",
        "tags": ["shortest war", "anglo zanzibar war", "history facts", "world history", "shorts"],
        "segments": [
            ("38 MINUTES", "The shortest war in recorded history lasted under 40 minutes.", "Most wars drag on for years, but the shortest war in recorded history was over in about thirty-eight minutes.", HIST_IMG_2),
            ("AUGUST 1896", "In 1896, a succession dispute broke out in Zanzibar.", "On August 27, 1896, a new Sultan took power in Zanzibar without British approval, and refused to step down.", ""),
            ("THE ULTIMATUM", "British warships opened fire at 9:02 AM.", "When the 9:00 AM ultimatum expired, British warships opened fire at 9:02. By 9:40 AM, the palace flag was lowered.", HIST_IMG_1),
            ("RECORD BOOK", "It remains the shortest war ever fought between two nations.", "By 9:40 AM it was all over. Subscribe to The Fact Ledger for more unbelievable history.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_08_dancing_plague_1518",
        "title": "The 1518 Dancing Plague That Mystified Europe #history #mystery #shorts",
        "description": "Hundreds of people danced uncontrollably for weeks in Strasbourg. #history #mystery #dancingplague #shorts",
        "tags": ["dancing plague", "1518", "historical mystery", "weird history", "shorts"],
        "segments": [
            ("STRANGE MYSTERY", "In 1518, hundreds of people couldn't stop dancing for weeks.", "In July 1518, a woman in Strasbourg stepped into the street and began dancing—and she couldn't stop.", HIST_IMG_1),
            ("IT SPREAD", "Within a month, around 400 people joined in.", "Within days dozens joined her, and within a month around four hundred people were dancing nonstop, some until they collapsed.", ""),
            ("THEORIES", "Historians blame mass psychogenic illness or toxic ergot mold.", "City leaders even hired musicians thinking it would help, which only made it worse. Modern scholars point to stress-induced mass hysteria.", HIST_IMG_2),
            ("UNSOLVED", "Five centuries later, it's still one of history's weirdest events.", "Five hundred years later, it remains one of history's strangest episodes. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_09_vikings_in_america",
        "title": "Vikings Reached North America 500 Years Before Columbus #history #vikings #shorts",
        "description": "Norse explorers built a settlement in Newfoundland around 1000 AD. #vikings #history #columbus #shorts",
        "tags": ["vikings", "leif erikson", "north america", "history facts", "shorts"],
        "segments": [
            ("BEFORE COLUMBUS", "Vikings reached North America 500 years before Columbus.", "Christopher Columbus wasn't the first European to reach North America—Norse explorers beat him by nearly five centuries.", HIST_IMG_2),
            ("LEIF ERIKSON", "Around 1000 AD, Leif Erikson sailed west from Greenland.", "Around the year 1000 AD, Leif Erikson sailed from Greenland and landed in a region he called Vinland.", ""),
            ("THE PROOF", "In 1960, archaeologists found a Norse settlement in Newfoundland.", "For centuries people thought it was just a legend—until 1960, when archaeologists uncovered a real Norse site at L'Anse aux Meadows in Canada.", HIST_IMG_1),
            ("THE RECORD", "Tree-ring dating proved Vikings were there in 1021 AD.", "Tree-ring analysis even proved Vikings were cutting wood there in 1021 AD. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
    {
        "slug": "short_10_julius_caesar_pirates",
        "title": "When Julius Caesar Was Kidnapped by Pirates (And Mocked Them) #history #rome #shorts",
        "description": "Young Julius Caesar demanded his kidnappers ask for a higher ransom. #caesar #rome #history #shorts",
        "tags": ["julius caesar", "pirates", "ancient rome", "history facts", "shorts"],
        "segments": [
            ("BOLD PRISONER", "When pirates kidnapped Julius Caesar, he insulted their ransom.", "At age twenty-five, Julius Caesar was kidnapped by Cilician pirates—and he acted like he owned the ship.", HIST_IMG_2),
            ("HIGHER RANSOM", "He told them 20 talents of silver was insulting—ask for 50.", "When they demanded twenty talents of silver, Caesar laughed and told them he was worth at least fifty.", ""),
            ("THE PROMISE", "He joked he would come back and crucify all of them.", "He wrote poetry, bossed them around, and casually promised that once freed, he would hunt them down and crucify them.", HIST_IMG_1),
            ("NO JOKE", "They laughed—until he actually came back and did it.", "They thought he was joking. As soon as his ransom was paid, Caesar raised a fleet, captured them, and kept his word. Subscribe to The Fact Ledger.", HIST_BANNER),
        ],
    },
]

AI_SHORTS = [
    {
        "slug": "short_02_context_windows",
        "title": "Why AI Context Windows Matter More Than You Think #ai #ainews #shorts",
        "description": "Context length is changing how AI reads entire codebases and books. #ai #llm #tech #shorts",
        "tags": ["context window", "ai news", "llm", "artificial intelligence", "shorts"],
        "segments": [
            ("MEMORY LIMIT", "Why can one AI forget your prompt while another reads a whole book?", "Ever wonder why one AI forgets what you said ten minutes ago while another can analyze an entire codebase?", AI_IMG_1),
            ("CONTEXT WINDOW", "The secret is the context window—AI's working memory.", "That limit is called the context window. Think of it as the AI's short-term desk space measured in tokens.", ""),
            ("WHY IT MATTERS", "Millions of tokens let models reason across huge projects at once.", "Today's frontier models hold hundreds of thousands—even millions—of tokens, letting them cross-reference whole repositories and documents.", AI_BANNER),
            ("THE TAKEAWAY", "Bigger context means fewer hallucinations and smarter workflows.", "More working memory means fewer mistakes and way smarter workflows. Subscribe to Neural Brief.", AI_IMG_1),
        ],
    },
    {
        "slug": "short_03_open_weights_vs_closed",
        "title": "Open-Weight AI vs Closed Models: What's the Difference? #ai #opensource #shorts",
        "description": "Can you run frontier-class AI locally on your own hardware? #ai #opensource #ainews #shorts",
        "tags": ["open source ai", "open weights", "ai news", "local ai", "shorts"],
        "segments": [
            ("OPEN VS CLOSED", "Why are tech giants giving away billion-dollar AI weights?", "You've probably heard about open-weight AI models—but what does that actually mean for you?", AI_IMG_1),
            ("CLOSED MODELS", "Closed models run only on a company's cloud servers.", "Closed models live behind an API. You send a prompt to their servers and pay per token.", ""),
            ("OPEN WEIGHTS", "Open-weight models can be downloaded and run privately on your own GPU.", "Open-weight models let developers download the model weights, customize them, and run them privately with zero data leaving your machine.", AI_BANNER),
            ("THE SHIFT", "Competition is making both cloud and local AI faster and cheaper.", "That competition is pushing prices down and intelligence up for everyone. Subscribe to Neural Brief.", AI_IMG_1),
        ],
    },
    {
        "slug": "short_04_reasoning_models",
        "title": "How 'Thinking' AI Models Actually Work #ai #ainews #tech #shorts",
        "description": "Test-time compute lets AI pause and verify its own steps before answering. #ai #reasoning #shorts",
        "tags": ["reasoning models", "test time compute", "ai news", "artificial intelligence", "shorts"],
        "segments": [
            ("THINKING AI", "Why do newer AI models pause to 'think' before answering?", "Older AI models answered instantly—even when they were wrong. Newer reasoning models pause first.", AI_IMG_1),
            ("TEST-TIME COMPUTE", "They generate hidden chain-of-thought steps to test ideas.", "This is called test-time compute. Before replying to you, the model writes out private reasoning steps, checks for errors, and backtracks.", ""),
            ("WHERE IT SHINES", "Math, coding, debugging, and multi-step planning jump in accuracy.", "On hard math, coding, and logic puzzles, letting a model think for ten seconds beats guessing in half a second.", AI_BANNER),
            ("THE FUTURE", "Smarter answers come from thinking longer, not just bigger training.", "AI isn't just getting bigger—it's learning to double-check itself. Subscribe to Neural Brief.", AI_IMG_1),
        ],
    },
    {
        "slug": "short_05_mcp_explained",
        "title": "MCP Explained in 45 Seconds (USB-C for AI) #ai #mcp #ainews #shorts",
        "description": "Model Context Protocol gives AI agents a universal plug for tools and data. #mcp #aiagents #shorts",
        "tags": ["mcp", "model context protocol", "ai agents", "ai tools", "shorts"],
        "segments": [
            ("USB-C FOR AI", "Everyone in AI is talking about MCP—here's what it actually is.", "If you build with AI agents, you've probably heard of MCP, or Model Context Protocol.", AI_IMG_1),
            ("THE PROBLEM", "Before MCP, every AI app needed custom glue code for every tool.", "Previously, connecting an AI model to Slack, GitHub, or your database meant writing custom integrations for every single app.", ""),
            ("THE SOLUTION", "MCP is one standard protocol so any agent can plug into any tool.", "MCP acts like USB-C for AI. Build one MCP server for a tool, and any compatible AI agent can discover and use it safely.", AI_BANNER),
            ("WHY IT MATTERS", "Standardized tool access is making AI agents way more capable.", "Universal plugs are turning isolated chatbots into connected assistants. Subscribe to Neural Brief.", AI_IMG_1),
        ],
    },
    {
        "slug": "short_06_multimodal_ai",
        "title": "Why Native Multimodal AI Changes Everything #ai #ainews #shorts",
        "description": "Modern AI doesn't just read text—it sees video, hears audio, and speaks natively. #multimodal #ai #shorts",
        "tags": ["multimodal ai", "ai news", "vision ai", "future tech", "shorts"],
        "segments": [
            ("BEYOND TEXT", "AI isn't just reading text anymore—it's watching and listening.", "First-generation AI only understood text. Native multimodal AI processes text, images, audio, and video together.", AI_IMG_1),
            ("HOW IT USED TO WORK", "Old systems stitched separate speech, vision, and text models together.", "Old pipelines had to transcribe audio to text, send it to a language model, and send it to a separate voice synthesizer—slow and clunky.", ""),
            ("NATIVE MULTIMODAL", "One unified model understands tone, visuals, and context directly.", "Native multimodal models see your screen, hear tone of voice, and respond in real time from a single neural network.", AI_BANNER),
            ("WHAT'S NEXT", "Real-time voice and vision assistants are becoming everyday tools.", "Real-time voice and vision assistants are here. Subscribe to Neural Brief for daily AI updates.", AI_IMG_1),
        ],
    },
    {
        "slug": "short_07_synthetic_data",
        "title": "Is AI Running Out of Human Data? (Synthetic Data Explained) #ai #ainews #shorts",
        "description": "How AI labs use synthetic data and self-play to keep improving. #syntheticdata #ai #shorts",
        "tags": ["synthetic data", "ai training", "ai news", "machine learning", "shorts"],
        "segments": [
            ("DATA WALL", "Are AI labs actually running out of internet text to train on?", "AI models have already read most of the public internet—so how do labs keep making them smarter?", AI_IMG_1),
            ("SYNTHETIC DATA", "Labs generate verified synthetic problems and solutions.", "The answer is synthetic data: generating millions of coding, math, and reasoning problems and automatically verifying which answers work.", ""),
            ("QUALITY CHECK", "Verifiers filter out hallucinations so only clean logic trains the next model.", "Instead of training on messy random web pages, models learn from step-by-step verified solutions.", AI_BANNER),
            ("THE RESULT", "Self-play and verification keep scaling AI intelligence.", "Verified synthetic data is breaking through the data wall. Subscribe to Neural Brief.", AI_IMG_1),
        ],
    },
    {
        "slug": "short_08_ai_coding_assistants",
        "title": "How AI Coding Went From Autocomplete to Autonomous #ai #coding #ainews #shorts",
        "description": "Software engineering is shifting from typing syntax to directing AI agents. #aicoding #dev #shorts",
        "tags": ["ai coding", "software engineering", "ai agents", "ai news", "shorts"],
        "segments": [
            ("CODING SHIFT", "AI coding just jumped from autocomplete to autonomous debugging.", "Two years ago, AI coding meant finishing the next line of code. Today it's completely different.", AI_IMG_1),
            ("AGENTIC CODING", "Modern coding agents read entire repos, run tests, and fix bugs.", "Agentic coding tools can search your whole codebase, edit multiple files, run your test suite, and fix failing errors on their own.", ""),
            ("YOUR NEW ROLE", "Developers focus on architecture, edge cases, and code review.", "That shifts the developer's job from typing boilerplate to architecture, security, and reviewing the final diff.", AI_BANNER),
            ("STAY SHARP", "Small teams can now ship software faster than ever before.", "Small teams are shipping faster than ever. Subscribe to Neural Brief.", AI_IMG_1),
        ],
    },
    {
        "slug": "short_09_edge_ai_on_device",
        "title": "Why AI Is Moving From the Cloud Straight to Your Phone #ai #edgeai #shorts",
        "description": "On-device NPUs let AI run offline with zero latency and full privacy. #edgeai #ai #shorts",
        "tags": ["edge ai", "on device ai", "npu", "ai news", "shorts"],
        "segments": [
            ("ON-DEVICE AI", "Why are phone and laptop makers putting AI chips in everything?", "Cloud AI is powerful, but sending every photo and voice note to a remote server has limits.", AI_IMG_1),
            ("THE NPU", "Dedicated Neural Processing Units run compact models locally.", "Modern phones and laptops now include dedicated NPUs built to run compact AI models right on your device.", ""),
            ("THE BENEFITS", "Zero internet needed, instant speed, and your data stays private.", "That means instant responses with zero cloud delay, offline reliability, and total privacy for your personal files.", AI_BANNER),
            ("HYBRID FUTURE", "Small tasks run locally—heavy reasoning taps the cloud.", "The future is hybrid: fast local AI on your device, backed by giant cloud models when needed. Subscribe to Neural Brief.", AI_IMG_1),
        ],
    },
    {
        "slug": "short_10_ai_video_generation",
        "title": "How AI Video Models Learned Physics #ai #aivideo #ainews #shorts",
        "description": "World models are turning text prompts into physically coherent video. #aivideo #worldmodels #shorts",
        "tags": ["ai video", "world models", "generative ai", "ai news", "shorts"],
        "segments": [
            ("AI VIDEO LEAP", "Remember when AI video couldn't even render fingers or gravity?", "Just a couple years ago, AI-generated video looked like a surreal fever dream.", AI_IMG_1),
            ("WORLD MODELS", "Newer video models learn 3D space, lighting, and object permanence.", "Today's world models learn how light bounces, how water splashes, and how objects stay consistent when the camera moves.", ""),
            ("CREATOR IMPACT", "Solo creators can now prototype scenes that once needed a studio.", "For filmmakers, educators, and creators, that means prototyping entire scenes from a laptop.", AI_BANNER),
            ("DISCLOSURE", "As AI video gets realistic, transparency and watermarking matter more.", "With realism rising fast, labeling synthetic media is key. Subscribe to Neural Brief.", AI_IMG_1),
        ],
    },
]


async def render_all() -> None:
    sem = asyncio.Semaphore(4)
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

            storyboard = {
                "channel_title": channel_title,
                "voice": voice,
                "accent_rgb": accent,
                "segments": [
                    {
                        "header": hdr,
                        "caption": cap,
                        "narration": nar,
                        "image": img,
                    }
                    for hdr, cap, nar, img in item["segments"]
                ],
            }
            sb_path.write_text(json.dumps(storyboard, indent=2), encoding="utf-8")

            metadata = {
                "channel_key": channel_key,
                "title": item["title"],
                "description": item["description"],
                "tags": item["tags"],
                "video_file": str(mp4_path),
            }
            meta_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")

            if not mp4_path.exists():
                print(f"Rendering {channel_key}/{item['slug']}...", flush=True)
                await build_short(sb_path, mp4_path)
                print(f"Done: {mp4_path.name}", flush=True)

    for item in HISTORY_SHORTS:
        tasks.append(process_one("history-facts", "The Fact Ledger", "en-US-AndrewNeural", [212, 175, 55], item))
    for item in AI_SHORTS:
        tasks.append(process_one("ai-news", "Neural Brief", "en-US-ChristopherNeural", [0, 212, 255], item))

    await asyncio.gather(*tasks)
    print("ALL 18 SHORTS RENDERED!", flush=True)


if __name__ == "__main__":
    asyncio.run(render_all())

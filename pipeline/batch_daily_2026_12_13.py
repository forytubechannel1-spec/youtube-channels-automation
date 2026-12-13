"""
Daily batch: Generate 5 fresh Shorts per channel (25 total) with bg_music.mp3,
winning topic formulas, and the like/comment/subscribe CTA.
"""

from __future__ import annotations

import asyncio
import datetime as dt
import json
from pathlib import Path

from render_short import build_short

BASE_DIR = Path(__file__).resolve().parent.parent

CHANNELS = {
    "history-facts": {
        "title": "The Fact Ledger",
        "voice": "en-US-AndrewNeural",
        "rate": "+0%",
        "accent": [212, 175, 55],
        "banner": str((BASE_DIR / "history-facts/assets/channel_banner.jpg").resolve()),
        "bg_music": str((BASE_DIR / "history-facts/assets/bg_music.mp3").resolve()),
        "tags": ["history facts", "untold history", "world history", "shorts"],
        "items": [
            ("short_36_sparta_iron_money", "Why Spartans Were Banned From Owning Gold or Silver #history #sparta #shorts", "In ancient Sparta, possessing gold or silver was illegal—so they used heavy iron bars. #sparta #history #shorts", [
                ("SPARTAN LAW", "In ancient Sparta, owning gold or silver was strictly illegal.", "In ancient Sparta, keeping gold or silver coins at home wasn't just frowned upon—it was against the law.", True),
                ("HEAVY IRON", "Instead of coins, Spartans used giant, heavy iron bars called obols.", "To stop greed and bribery, Spartan law forced citizens to use massive iron rods dipped in vinegar so they were useless for blacksmiths.", False),
                ("NO BRIBES", "You literally needed a wagon and oxen just to carry a small fortune.", "You literally needed a cart and a pair of oxen just to move a modest sum of money—making theft and bribery almost impossible.", False),
                ("LIKE & SUBSCRIBE", "Smart rule or too extreme? Comment below and please like, comment, and subscribe!", "Smart way to stop corruption or way too extreme? Comment below, and please like, comment, and subscribe to support the channel!", True),
            ]),
            ("short_37_caligula_war_on_sea", "The Roman Emperor Who Declared War on the Ocean #history #rome #shorts", "Emperor Caligula ordered Roman soldiers to stab the sea and collect seashells as war loot. #rome #history #shorts", [
                ("BIZARRE HISTORY", "A Roman Emperor once marched an army to the beach and declared war on the sea.", "Around 40 AD, Roman Emperor Caligula marched legions to the English Channel—and never actually crossed it.", True),
                ("THE ORDER", "Instead of invading Britain, he ordered soldiers to stab the waves.", "Instead of launching ships, ancient historians write that he ordered his troops to stab the ocean with spears and fire catapults at the water.", False),
                ("THE LOOT", "He declared victory over Neptune and collected seashells as 'spoils of war.'", "Then he ordered his bewildered soldiers to fill their helmets with seashells, calling them spoils conquered from the sea god Neptune.", False),
                ("LIKE & SUBSCRIBE", "Was he mad or mocking his troops? Comment below and please like, comment, and subscribe!", "Was Caligula truly losing it, or humiliating mutinous troops? Share your theory, and please like, comment, and subscribe to support the channel!", True),
            ]),
            ("short_38_roanoke_lost_colony", "The Entire Colony That Vanished Without a Trace in 1590 #history #mystery #shorts", "Over 115 English settlers on Roanoke Island disappeared leaving only one carved word. #roanoke #mystery #shorts", [
                ("VANISHED COLONY", "In 1590, an entire town of 115 people disappeared overnight.", "When Governor John White returned to Roanoke Island in 1590 with supplies, every single settler was gone.", True),
                ("ONE CLUE", "There were no signs of battle—just the word 'CROATOAN' carved in a post.", "There were no bodies and no signs of a fight. The only clue left behind was the word CROATOAN carved into a wooden post.", False),
                ("THE MYSTERY", "Storms forced ships back before they could search nearby Croatoan Island.", "Hurricanes forced White's ships back to England before he could check nearby Croatoan Island, where friendly Native tribes lived.", False),
                ("LIKE & SUBSCRIBE", "Where do you think they went? Comment below and please like, comment, and subscribe!", "Did they assimilate into local tribes or perish at sea? Comment your theory, and please like, comment, and subscribe to support the channel!", True),
            ]),
            ("short_39_ancient_pirate_queen", "The Female Pirate Who Commanded 1,800 Ships and Defeated Empires #history #pirates #shorts", "Zheng Yi Sao ruled the South China Sea with 70,000 pirates—and retired rich. #pirates #history #shorts", [
                ("PIRATE LEGEND", "Forget Blackbeard—history's strongest pirate commanded 1,800 ships.", "In the early 1800s, the most powerful pirate in history wasn't a man—it was a former Cantonese woman named Zheng Yi Sao.", True),
                ("THE FLEET", "Her Red Flag Fleet grew to 70,000 pirates with strict military rules.", "She commanded seventy thousand sailors under a strict code: stealing from allies or harming villagers meant instant execution.", False),
                ("UNDEFEATED", "Imperial navies couldn't stop her—so the government offered full amnesty.", "After defeating Qing, Portuguese, and British patrols, the empire gave up fighting and offered her fleet a full pardon in 1810.", False),
                ("LIKE & SUBSCRIBE", "She kept her loot and retired peacefully! Please like, comment, and subscribe!", "She kept her fortune and retired peacefully at age thirty-five. Please like, comment, and subscribe to get more info like this, and support the channel!", True),
            ]),
            ("short_40_london_beer_flood_1814", "The 1814 Disaster Where a Tsunami of Beer Flooded London #history #weirdhistory #shorts", "Over 300,000 gallons of porter burst from a London brewery vat in 1814. #london #history #shorts", [
                ("STRANGE DISASTER", "In 1814, a 15-foot wave of beer tore through central London.", "On October 17, 1814, a massive wooden vat inside a London brewery snapped its iron hoops—unleashing a tidal wave of beer.", True),
                ("THE FLOOD", "Over 300,000 gallons of dark porter smashed brick walls and flooded basements.", "More than three hundred thousand gallons burst out at once, knocking down neighboring brewery walls and flooding nearby streets.", False),
                ("THE VERDICT", "A jury ruled the bizarre catastrophe an 'Act of God.'", "Thankfully, tragedies like this led to stricter industrial tank safety laws, while the courts officially ruled the flood an Act of God.", False),
                ("LIKE & SUBSCRIBE", "Ever heard of a beer tsunami? Please like, comment, and subscribe!", "Have you ever heard of a weirder historical disaster? Comment below, and please like, comment, and subscribe to support the channel!", True),
            ]),
        ],
    },
    "ai-news": {
        "title": "Neural Brief",
        "voice": "en-US-ChristopherNeural",
        "rate": "+0%",
        "accent": [0, 212, 255],
        "banner": str((BASE_DIR / "ai-news/assets/channel_banner.jpg").resolve()),
        "bg_music": str((BASE_DIR / "ai-news/assets/bg_music.mp3").resolve()),
        "tags": ["ai news", "artificial intelligence", "ai explained", "shorts"],
        "items": [
            ("short_36_a2a_protocol_explained", "A2A Explained in 45s (How AI Agents Talk to Each Other) #ai #a2a #shorts", "Agent-to-Agent (A2A) protocol lets different AI agents collaborate like teammates. #a2a #aiagents #shorts", [
                ("AGENTS TEAM UP", "MCP connects AI to tools—A2A connects AI agents to each other.", "If MCP is USB-C for AI tools, then A2A—Agent-to-Agent protocol—is the group chat where different AI agents hire each other.", True),
                ("THE PROBLEM", "A coding agent, research agent, and travel agent couldn't easily collaborate.", "Until recently, an AI built by one company had no standard way to delegate a sub-task to a specialist agent built by another.", False),
                ("THE SOLUTION", "A2A lets agents publish 'Agent Cards' and hand off tasks securely.", "With A2A, agents advertise their skills via an Agent Card, negotiate tasks, and stream updates back across platforms.", False),
                ("LIKE & SUBSCRIBE", "Would you let AI agents coordinate your calendar? Please like, comment, and subscribe!", "Would you trust a team of AI agents to coordinate your work? Comment below, and please like, comment, and subscribe to support the channel!", True),
            ]),
            ("short_37_vibe_coding_explained", "What Is 'Vibe Coding'? (Explained in 45 Seconds) #ai #coding #shorts", "Instead of writing syntax line-by-line, developers describe goals and test AI diffs. #vibecoding #ai #shorts", [
                ("NEW CODING ERA", "Everyone is talking about 'vibe coding'—here's what it actually means.", "You've probably seen the phrase vibe coding everywhere—where people build whole apps without typing syntax manually.", True),
                ("HOW IT WORKS", "You describe the outcome in plain English and let AI agents edit and test.", "Instead of writing every loop by hand, you act like a product director: describe features, run the app, and paste errors back to the agent.", False),
                ("THE CATCH", "Shipping fast is easy—keeping security and architecture clean still matters.", "While prototypes take minutes, reviewing code quality, security, and edge cases is still what separates hobby demos from real software.", False),
                ("LIKE & SUBSCRIBE", "Have you tried building an app with AI yet? Please like, comment, and subscribe!", "Have you tried building an app with AI yet? Tell us in the comments, and please like, comment, and subscribe to support the channel!", True),
            ]),
            ("short_38_computer_use_agents", "How 'Computer Use' AI Agents Actually Click Your Screen #ai #aiagents #shorts", "Vision-based computer use agents read pixels and move the mouse just like humans. #computeruse #ai #shorts", [
                ("AI TAKES THE MOUSE", "New AI agents don't need APIs—they literally look at your screen and click.", "For years, AI automation broke whenever a website didn't offer an API. Computer Use agents skip APIs completely.", True),
                ("PIXEL TO CLICK", "The model takes a screenshot, finds the button coordinates, and types.", "The agent takes a screenshot, spots the exact pixel coordinates of a button or form field, moves the cursor, and types like a human.", False),
                ("WHY IT'S HUGE", "Legacy enterprise tools, spreadsheets, and browsers all become automatable.", "That means decades-old desktop apps and complex web dashboards can now be automated without custom integrations.", False),
                ("LIKE & SUBSCRIBE", "Would you let an AI control your mouse? Please like, comment, and subscribe!", "Would you let an AI agent control your mouse and browser? Comment below, and please like, comment, and subscribe to support the channel!", True),
            ]),
            ("short_39_prompt_caching_explained", "Prompt Caching: The Trick That Cuts AI Costs by Up to 90% #ai #llm #shorts", "Prompt caching reuses repeated system instructions and docs instead of re-reading them. #promptcaching #ai #shorts", [
                ("90% CHEAPER AI", "Sending the same giant codebase to AI every turn wastes time and money.", "Every time you ask a follow-up question about a 50-page PDF, why should the AI re-read all 50 pages from scratch?", True),
                ("THE CACHE", "Prompt caching saves the processed prefix in memory across requests.", "With prompt caching, the provider saves the math for your static instructions and reference files in fast memory.", False),
                ("DOUBLE WIN", "Latency drops dramatically and cached input tokens cost up to 90% less.", "On your next query, the model skips straight to your new question—cutting response times and slashing token bills by up to ninety percent.", False),
                ("LIKE & SUBSCRIBE", "Smart engineering beats brute force! Please like, comment, and subscribe!", "Which AI cost-saving trick helped you most? Comment below, and please like, comment, and subscribe to support the channel!", True),
            ]),
            ("short_40_vector_databases_explained", "Vector Databases Explained in 45 Seconds (AI's Long-Term Memory) #ai #vectordb #shorts", "Vector databases store meaning as coordinates so AI finds relevant facts in milliseconds. #ai #rag #shorts", [
                ("AI MEMORY", "How does an AI search 10 million documents in 20 milliseconds?", "Keyword search fails if you say 'car' and the document says 'automobile'—that's why AI uses vector databases.", True),
                ("MEANING SEARCH", "Each paragraph becomes a coordinate vector; similar meanings sit nearby.", "An embedding model turns every chunk of text into a coordinate vector, placing related ideas close together in math space.", False),
                ("FAST LOOKUP", "Vector indexes find nearest neighbors instantly to feed your LLM.", "When you ask a question, the database grabs the closest matching paragraphs in milliseconds and hands them to the AI.", False),
                ("LIKE & SUBSCRIBE", "That's how RAG stays accurate! Please like, comment, and subscribe!", "Want a deep dive on building your own RAG assistant? Comment below, and please like, comment, and subscribe to support the channel!", True),
            ]),
        ],
    },
    "urdu-history": {
        "title": "Anjani Tareekh",
        "voice": "ur-PK-AsadNeural",
        "rate": "+0%",
        "accent": [212, 175, 55],
        "banner": str((BASE_DIR / "urdu-history/assets/channel_banner.jpg").resolve()),
        "bg_music": str((BASE_DIR / "urdu-history/assets/bg_music.mp3").resolve()),
        "tags": ["urdu history", "anjani tareekh", "history facts urdu", "shorts"],
        "items": [
            ("urdu_short_04_roman_concrete", "Roman Concrete 2,000 Saal Kaise Tikta Hai? #urdu #rome #shorts", "Qadeem Romi engineers ne self-healing concrete kaise banaya? #anjaniTareekh #urdu #shorts", [
                ("QADEEM RAAZ", "Aaj ka concrete kuch saalon mein toot jata hai, magar Roman concrete 2,000 saal se qaim hai.", "جدید سیمنٹ کچھ دہائیوں میں ٹوٹنے لگتا ہے، مگر قدیم روم کی بندرگاہیں دو ہزار سال سے سمندر کی لہروں کا مقابلہ کر رہی ہیں۔", True),
                ("KHUFIA FORMULA", "Romi engineers ne volcanic ash ke sath garam quicklime mix kiya.", "سائنسدانوں نے دریافت کیا کہ رومیوں نے آتش فشاں کی راکھ کے ساتھ گرم چونا یعنی کوئیک لائم ملایا تھا۔", False),
                ("SELF HEALING", "Jab darar parti hai to pani milte hi lime khud usey bhar deta hai!", "جب اس کنکریٹ میں دراڑ پڑتی ہے اور پانی اندر جاتا ہے تو چونے کے ذرات ردعمل کر کے دراڑ کو خود بخود بھر دیتے ہیں۔", False),
                ("LIKE & SUBSCRIBE", "Kya purane log zyada samajhdar thay? Like, comment aur subscribe zaroor karein!", "آپ کے خیال میں قدیم انجینئرز کتنے ذہین تھے؟ ویڈیو کو لائک، کمنٹ اور چینل کو سبسکرائب ضرور کریں۔", True),
            ]),
            ("urdu_short_05_shortest_war", "Tareekh Ki Sab Se Choti Jang Sirf 38 Minute Chali! #urdu #history #shorts", "1896 ki Anglo-Zanzibar jang nashta se lunch tak khatam ho gayi thi. #urdu #shorts", [
                ("38 MINUTE JANG", "Duniya ki sab se choti jang sirf 38 minute mein khatam ho gayi thi!", "عام طور پر جنگیں سالوں چلتی ہیں، مگر تاریخ کی سب سے مختصر جنگ صرف اڑتیس منٹ میں ختم ہو گئی۔", True),
                ("1896 ZANZIBAR", "1896 mein Zanzibar ke naye Sultan ne Bartania ki baat manne se inkar kiya.", "ستائیس اگست اٹھارہ سو چھیانوے کو زنجبار کے نئے سلطان نے برطانوی منظوری کے بغیر تخت سنبھال لیا۔", False),
                ("9:02 SE 9:40", "Subah 9:02 par golabari shuru hui aur 9:40 par jhanda utar gaya.", "برطانوی بحری جہازوں نے صبح نو بج کر دو منٹ پر فائرنگ شروع کی اور نو بج کر چالیس منٹ پر محل کا جھنڈا اتار لیا گیا۔", False),
                ("LIKE & SUBSCRIBE", "Aisi anjani tareekh ke liye like, comment aur subscribe zaroor karein!", "ایسی ہی حیرت انگیز تاریخ جاننے کے لیے ویڈیو کو لائک، کمنٹ اور سبسکرائب ضرور کریں۔", True),
            ]),
            ("urdu_short_06_vikings_america", "Columbus Se 500 Saal Pehle Vikings America Pohnch Gaye Thay! #urdu #vikings #shorts", "Leif Erikson ne 1000 AD ke qareeb Canada mein basti basayi thi. #urdu #shorts", [
                ("COLUMBUS SE PEHLE", "America pohnchne wale pehle European Columbus nahi, Vikings thay!", "کرسٹوفر کولمبس سے تقریباً پانچ سو سال پہلے ہی وائیکنگز شمالی امریکہ پہنچ چکے تھے۔", True),
                ("LEIF ERIKSON", "1000 AD mein Leif Erikson Greenland se maghrib ki taraf nikla.", "سنہ ایک ہزار عیسوی کے قریب لیف ایرکسن گرین لینڈ سے سفر کرتے ہوئے کینیڈا کے ساحل پر پہنچے۔", False),
                ("ASAL SABOOT", "1960 mein Canada ke Newfoundland mein asli Viking basti daryaft hui.", "صدیوں تک لوگ اسے کہانی سمجھتے رہے، مگر انیس سو ساٹھ میں کینیڈا سے وائیکنگز کی اصل بستی کے آثار مل گئے۔", False),
                ("LIKE & SUBSCRIBE", "Kya aap ko yeh baat pata thi? Like, comment aur subscribe zaroor karein!", "کیا آپ کو یہ حقیقت پہلے معلوم تھی؟ کمنٹ میں بتائیں اور چینل کو سبسکرائب ضرور کریں۔", True),
            ]),
            ("urdu_short_07_sparta_iron_money", "Sparta Mein Sona Chandi Rakhna Jurm Kyun Tha? #urdu #sparta #shorts", "Qadeem Sparta mein log bhari lohe ki rods se kharidari karte thay. #urdu #shorts", [
                ("AJEEB QANOON", "Qadeem Sparta mein sona ya chandi rakhna qanoonan jurm tha!", "قدیم اسپارٹا میں گھر پر سونا یا چاندی رکھنا قانوناً جرم تھا۔", True),
                ("LOHAY KE SIKKAY", "Sikkay ki jagah bhari lohay ki rods istemal hoti thin.", "رشوت اور لالچ ختم کرنے کے لیے اسپارٹا میں وزنی لوہے کی سلاخیں کرنسی کے طور پر چلتی تھیں۔", False),
                ("CHORI NA MUMKIN", "Thode se paison ke liye bhi bail-gari ki zaroorat parti thi!", "تھوڑی سی رقم اٹھانے کے لیے بھی بیل گاڑی کی ضرورت پڑتی تھی، جس سے چوری تقریباً ناممکن ہو گئی۔", False),
                ("LIKE & SUBSCRIBE", "Acha qanoon tha ya zyada sakht? Like, comment aur subscribe karein!", "آپ کے خیال میں یہ قانون اچھا تھا یا بہت سخت؟ لائک، کمنٹ اور سبسکرائب ضرور کریں۔", True),
            ]),
            ("urdu_short_08_mansa_musa_gold", "Tareekh Ka Sab Se Ameer Insaan Jis Ne Misr Ki Economy Gira Di! #urdu #history #shorts", "Mali ke badshah Mansa Musa ne 1324 mein itna sona banta ke qeematein hil gayin. #urdu #shorts", [
                ("SAB SE AMEER", "Tareekh ke sab se ameer insaan ne sakhaawat se ek mulk ki economy gira di!", "تاریخ کے امیر ترین انسان منسا موسیٰ نے اپنی سخاوت سے پورے مصر کی معیشت ہلا کر رکھ دی۔", True),
                ("SONAY KA QAFILA", "1324 mein Mali ke badshah ke sath hazaron log aur tonon sona tha.", "تیرہ سو چوبیس میں مالی کے بادشاہ منسا موسیٰ ہزاروں افراد اور ٹنوں خالص سونے کے ساتھ سفر پر نکلے۔", False),
                ("QAHIRA MEIN ASAR", "Cairo mein itna sona banta ke sonay ki qadar 10 saal tak giri rahi.", "قاہرہ میں انہوں نے اتنا سونا بانٹا کہ سونے کی قیمت گر گئی اور دس سال تک مہنگائی برقرار رہی۔", False),
                ("LIKE & SUBSCRIBE", "Aisi dilchasp kahaniyon ke liye like, comment aur subscribe karein!", "ایسی ہی دلچسپ کہانیوں کے لیے ویڈیو کو لائک، کمنٹ اور سبسکرائب ضرور کریں۔", True),
            ]),
        ],
    },
    "urdu-ai": {
        "title": "AI Urdu Brief",
        "voice": "ur-PK-AsadNeural",
        "rate": "+0%",
        "accent": [0, 212, 255],
        "banner": str((BASE_DIR / "urdu-ai/assets/channel_banner.jpg").resolve()),
        "bg_music": str((BASE_DIR / "urdu-ai/assets/bg_music.mp3").resolve()),
        "tags": ["ai urdu", "ai urdu brief", "artificial intelligence urdu", "shorts"],
        "items": [
            ("urdu_short_04_rag_explained", "RAG Kya Hai? AI Ko Jhoot Bolne Se Kaise Roka Jata Hai #ai #rag #urdu #shorts", "Retrieval-Augmented Generation AI ko aap ke asli documents se jawab dene par majboor karta hai. #urdu #shorts", [
                ("AI KA JHOOT", "Kabhi kabhi AI itne yaqeen se ghalat jawab kyun deta hai?", "کبھی آپ نے سوچا ہے کہ اے آئی بعض اوقات پورے اعتماد کے ساتھ غلط بات کیوں کہہ دیتا ہے؟", True),
                ("RAG KA HAL", "RAG ka matlab hai AI ko jawab dene se pehle aap ki files parhana.", "اس کا حل ہے آر اے جی، یعنی ریٹریول آگمینٹڈ جنریشن۔ اس میں اے آئی اندازہ لگانے کے بجائے پہلے آپ کے اصلی دستاویزات پڑھتا ہے۔", False),
                ("ASAL FAIDA", "Company chatbots aur legal tools isi wajah se accurate rehte hain.", "پہلے یہ صحیح پیراگراف ڈھونڈتا ہے اور پھر اسی کی بنیاد پر درست جواب تیار کرتا ہے۔", False),
                ("LIKE & SUBSCRIBE", "Kya aap RAG use karte hain? Like, comment aur subscribe zaroor karein!", "کیا آپ اس ٹیکنالوجی کے بارے میں مزید جاننا چاہیں گے؟ لائک، کمنٹ اور سبسکرائب ضرور کریں۔", True),
            ]),
            ("urdu_short_05_ai_agents_vs_chatbots", "AI Agents Aur Simple Chatbots Mein Kya Farq Hai? #ai #aiagents #urdu #shorts", "Chatbots sirf baat karte hain, jabke AI agents khud kaam poora karte hain. #urdu #shorts", [
                ("CHATBOT VS AGENT", "Simple chatbots purane ho chuke hain—ab AI agents ka zamana hai!", "سادہ چیٹ بوٹس اب پرانے ہو چکے ہیں، اب دنیا اے آئی ایجنٹس کی طرف جا رہی ہے۔", True),
                ("ASAL FARQ", "Chatbot sirf jawab deta hai—AI agent tools use kar ke kaam khatam karta hai.", "چیٹ بوٹ آپ کے سوال کا جواب دے کر رک جاتا ہے، مگر اے آئی ایجنٹ کو آپ صرف مقصد بتاتے ہیں اور وہ خود قدم بہ قدم کام پورا کرتا ہے۔", False),
                ("MISAL", "Email likhne ke bajaye agent poori research aur follow-up schedule khud karta hai.", "یعنی ای میل لکھوانے کے بجائے آپ اسے تحقیق کرنے، کوڈ چلانے اور شیڈول بنانے کا کام سونپ سکتے ہیں۔", False),
                ("LIKE & SUBSCRIBE", "Apne kaam ka konsa hissa AI ko denge? Like, comment aur subscribe karein!", "آپ اپنے کام کا کون سا حصہ اے آئی ایجنٹ کو دینا چاہیں گے؟ کمنٹ میں بتائیں اور سبسکرائب کریں۔", True),
            ]),
            ("urdu_short_06_tokens_explained", "AI Words Nahi Parhta—Tokens Parhta Hai! (45s Explained) #ai #llm #urdu #shorts", "Tokenization samajhne se pata chalta hai ke AI spelling mein ghalti kyun karta hai. #urdu #shorts", [
                ("AI KI KHAMI", "AI mushkil code likh leta hai magar kabhi lafz ke letters ginne mein ghalti kyun karta hai?", "بڑا اے آئی ماڈل مشکل کوڈ تو لکھ لیتا ہے مگر کبھی ایک عام لفظ کے حروف گننے میں غلطی کیوں کر دیتا ہے؟", True),
                ("TOKENS KYA HAIN", "AI text ko letters mein nahi balke chote number chunks yaani tokens mein dekhta hai.", "کیونکہ اے آئی الفاظ یا حروف نہیں پڑھتا، وہ ٹیکسٹ کو چھوٹے ٹکڑوں میں کاٹ کر نمبرز یعنی ٹوکنز کی شکل میں دیکھتا ہے۔", False),
                ("QEEMAT AUR SPEED", "API ki qeematein aur speed bhi tokens par hi depend karti hain.", "اور اسی وجہ سے اے آئی اے پی آئی کی قیمت اور رفتار بھی ٹوکنز کی گنتی پر منحصر ہوتی ہے۔", False),
                ("LIKE & SUBSCRIBE", "Tech ko asaan Urdu mein samajhne ke liye like, comment aur subscribe karein!", "ٹیکنالوجی کو آسان اردو میں سمجھنے کے لیے ویڈیو کو لائک، کمنٹ اور سبسکرائب ضرور کریں۔", True),
            ]),
            ("urdu_short_07_quantization_4bit", "4-Bit Quantization Se Giant AI Laptop Par Kaise Chalta Hai? #ai #localai #urdu #shorts", "AI model ke numbers ko chota kar ke memory 4 guna kam ki ja sakti hai. #urdu #shorts", [
                ("CHOTA MAGAR TEZ", "Server wala giant AI model aap ke laptop par kaise chal sakta hai?", "وہ بڑا اے آئی ماڈل جسے چلانے کے لیے مہنگے سرورز چاہیے تھے، آخر عام لیپ ٹاپ پر کیسے چل جاتا ہے؟", True),
                ("4-BIT MAGIC", "Quantization 16-bit numbers ko round kar ke 4-bit mein badal deta hai.", "اس کا راز ہے کوانٹائزیشن۔ یہ ماڈل کے بھاری اعشاری نمبرز کو سولہ بٹ سے چار بٹ میں سکیڑ دیتا ہے۔", False),
                ("75% BACHAT", "Is se RAM/VRAM 75% kam lagti hai aur speed tez ho jati hai.", "اس سے میموری کا استعمال تقریباً پچھتر فیصد کم ہو جاتا ہے اور ذہانت بھی برقرار رہتی ہے۔", False),
                ("LIKE & SUBSCRIBE", "Kya aap local AI run karna chahenge? Like, comment aur subscribe karein!", "کیا آپ اپنے کمپیوٹر پر لوکل اے آئی چلانا چاہیں گے؟ لائک، کمنٹ اور سبسکرائب ضرور کریں۔", True),
            ]),
            ("urdu_short_08_vibe_coding_urdu", "Vibe Coding Kya Hai? Bina Syntax Yaad Kiye App Banayein #ai #coding #urdu #shorts", "AI coding agents ke sath sirf English/Urdu mein samjha kar software banayein. #urdu #shorts", [
                ("NAYA TREND", "Aaj kal developers coding nahi, 'Vibe Coding' kar rahe hain!", "آج کل ٹیک کی دنیا میں ہر طرف وائب کوڈنگ کا چرچا ہے—جہاں لوگ خود کوڈ لکھے بغیر ایپس بنا رہے ہیں۔", True),
                ("KAISE KAAM KARTA HAI", "Aap AI ko asaan zubaan mein idea batate hain aur woh code likh kar test karta hai.", "اس میں آپ صرف آسان زبان میں بتاتے ہیں کہ ایپ کیسی ہونی چاہیے، اور اے آئی ایجنٹ خود کوڈ لکھ کر ٹیسٹ کرتا ہے۔", False),
                ("EK ZARORI BAAT", "Prototype jaldi banta hai magar security aur logic check karna ab bhi zaroori hai.", "البتہ بڑی ایپ بنانے کے لیے سیکیورٹی اور کوڈ کا جائزہ لینا پھر بھی بہت ضروری رہتا ہے۔", False),
                ("LIKE & SUBSCRIBE", "Kya aap apni pehli AI app banayenge? Like, comment aur subscribe karein!", "کیا آپ اے آئی کی مدد سے اپنی پہلی ایپ بنانا چاہیں گے؟ کمنٹ میں بتائیں اور سبسکرائب کریں۔", True),
            ]),
        ],
    },
    "multiverse": {
        "title": "E0 to 616 & Beyond",
        "voice": "en-US-AndrewNeural",
        "rate": "+10%",
        "accent": [244, 63, 94],
        "banner": str((BASE_DIR / "multiverse/assets/channel_banner.jpg").resolve()),
        "bg_music": str((BASE_DIR / "multiverse/assets/bg_music.mp3").resolve()),
        "tags": ["mcu", "avengers doomsday", "dcu", "marvel", "dc", "shorts"],
        "items": [
            ("mcu_short_01_doom_comic_secret", "The Secret Comic Truth About Doctor Doom Before Avengers: Doomsday #mcu #doomsday #shorts", "In the comics, Doctor Doom isn't just a villain—he once became a god in Secret Wars. #avengersdoomsday #marvel #shorts", [
                ("DOOMSDAY LORE", "Before Avengers: Doomsday drops, you need to know this comic truth about Doctor Doom.", "Everyone knows Robert Downey Junior is returning as Doctor Doom, yet most casual fans don't realize how dangerous Victor Von Doom really is.", True),
                ("MAGIC + TECH", "In Earth-616 comics, Doom rivals Tony Stark in tech and Doctor Strange in magic.", "Unlike normal villains, Doom combines Tony Stark-level genius engineering with sorcery strong enough to challenge Doctor Strange.", False),
                ("SECRET WARS", "In 2015's Secret Wars, Doom saved fragments of dying universes as God Emperor.", "When the multiverse collapsed in Secret Wars, Doom actually stole cosmic power, stitched dying Earths into Battleworld, and ruled as God Emperor.", False),
                ("LIKE & SUBSCRIBE", "Is Doom a villain or anti-hero in Doomsday? Please like, comment, and subscribe!", "Do you think Doom will be pure evil or think he's saving the multiverse? Comment below, and please like, comment, and subscribe!", True),
            ]),
            ("mcu_short_02_incursions_explained", "How 'Incursions' Will Destroy the MCU Before Secret Wars #mcu #secretwars #shorts", "When two Earths collide in the multiverse, only one universe can survive. #incursions #marvel #shorts", [
                ("MULTIVERSE RULE", "Marvel already warned us how Earth-616 ends—and almost nobody noticed.", "Back in Doctor Strange 2, Marvel dropped one word that quietly set up all of Avengers: Doomsday—Incursions.", True),
                ("THE COLLISION", "An Incursion happens when two universes smash together at their Earths.", "In the comics, an Incursion pulls two separate universes together until their Earths are about to collide—destroying both realities.", False),
                ("THE BRUTAL CHOICE", "The only way to save your universe is to destroy the other Earth first.", "The terrifying catch? Either both universes die in eight hours, or one hero team has to destroy the other Earth to survive.", False),
                ("LIKE & SUBSCRIBE", "Which Earth survives Doomsday? Please like, comment, and subscribe!", "Which Marvel universe do you think falls first in Doomsday? Drop your theory below, and please like, comment, and subscribe!", True),
            ]),
            ("mcu_short_03_dcu_earth_0_reset", "How James Gunn's DCU Reboot Actually Works (Earth-0 Explained) #dcu #dc #shorts", "Why some characters carried over from the DCEU while Superman starts fresh. #dcu #superman #shorts", [
                ("DCU REBOOT", "Confused about what's canon in James Gunn's new DCU? Here's the 40-second fix.", "If you're confused why some DC actors stayed while Superman rebooted, look at how DC Comics handles resets.", True),
                ("CLEAN SLATE", "DCU Chapter 1: Gods and Monsters starts with Superman and Creature Commandos.", "Everything moving forward—starting with Creature Commandos and Superman—lives in the new main DCU continuity.", False),
                ("ELSEWORLDS", "Standalones like Matt Reeves' The Batman stay separate under 'Elseworlds.'", "Meanwhile, standalone stories like Matt Reeves' The Batman sit safely in their own Elseworlds pocket without messing up the main timeline.", False),
                ("LIKE & SUBSCRIBE", "Excited for the new DCU or miss the old slate? Please like, comment, and subscribe!", "Are you hyped for DCU Chapter 1 or do you miss the old universe? Comment below, and please like, comment, and subscribe!", True),
            ]),
            ("mcu_short_04_anchor_beings_secret", "The Hidden Problem With MCU 'Anchor Beings' After Deadpool & Wolverine #mcu #marvel #shorts", "Why losing an Anchor Being slowly unravels an entire timeline. #deadpool #mcu #shorts", [
                ("ANCHOR BEINGS", "Deadpool & Wolverine introduced a terrifying rule that changes Avengers: Doomsday.", "Deadpool and Wolverine didn't just bring Fox heroes back—it introduced Anchor Beings.", True),
                ("THE RULE", "When a universe's Anchor Being dies, that entire reality begins decaying.", "According to the TVA, if a universe's Anchor Being dies, that entire timeline slowly unravels from the inside out.", False),
                ("EARTH-616'S RISK", "On Earth-616, Tony Stark sacrificed himself in Endgame—who is the Anchor now?", "Wait a second—Tony Stark sacrificed himself in Endgame. Could Earth-616 already be decaying, opening the door for Doctor Doom?", False),
                ("LIKE & SUBSCRIBE", "Who is Earth-616's Anchor Being? Please like, comment, and subscribe!", "Who do you think Earth-616's real Anchor Being is—Spider-Man, Strange, or Tony? Comment below, and please like, comment, and subscribe!", True),
            ]),
            ("mcu_short_05_earth_1218_real_world", "Why Marvel Officially Calls Our Real World 'Earth-1218' #marvel #mcu #comics #shorts", "In official Marvel multiverse lore, our real Earth even has a universe number. #earth1218 #marvel #shorts", [
                ("REAL WORLD LORE", "Did you know Marvel Comics gave our actual real world an official universe number?", "In Marvel multiverse lore, Earth-616 is the main comics—but our real world outside the screen has a number too.", True),
                ("EARTH-1218", "Our real-world universe is officially designated Earth-1218.", "Marvel officially designates our reality as Earth-1218—a universe where superheroes only exist in comic books and movie theaters.", False),
                ("WHY NO HEROES?", "Marvel joked that physics in Earth-1218 makes superpowers impossible.", "Writers even joked that Earth-1218's laws of physics prevent superpowers from ever working, keeping us safe from cosmic villains.", False),
                ("LIKE & SUBSCRIBE", "Welcome to E0 to 616 & Beyond! Please like, comment, and subscribe!", "Which Marvel or DC universe would you visit first? Comment below, and please like, comment, and subscribe to support the channel!", True),
            ]),
        ],
    },
}


async def run_all() -> None:
    sem = asyncio.Semaphore(2)
    today = dt.date.today().isoformat()
    tasks = []

    async def process_one(ch_key: str, cfg: dict, slug: str, title: str, desc: str, segs: list) -> None:
        async with sem:
            sb_dir = BASE_DIR / ch_key / "storyboards"
            vid_dir = BASE_DIR / ch_key / "videos"
            sb_dir.mkdir(parents=True, exist_ok=True)
            vid_dir.mkdir(parents=True, exist_ok=True)

            sb_path = sb_dir / f"{slug}.json"
            mp4_path = vid_dir / f"{slug}.mp4"
            meta_path = vid_dir / f"{slug}.metadata.json"

            sb_payload = {
                "channel_title": cfg["title"],
                "voice": cfg["voice"],
                "rate": cfg["rate"],
                "accent_rgb": cfg["accent"],
                "bg_music": cfg["bg_music"],
                "segments": [
                    {"header": h, "caption": c, "narration": n, "image": cfg["banner"] if use_banner else ""}
                    for h, c, n, use_banner in segs
                ],
            }
            sb_path.write_text(json.dumps(sb_payload, indent=2, ensure_ascii=False), encoding="utf-8")
            meta_path.write_text(
                json.dumps(
                    {
                        "channel_key": ch_key,
                        "title": title,
                        "description": desc,
                        "tags": cfg["tags"],
                        "video_file": str(mp4_path),
                    },
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            if not mp4_path.exists():
                print(f"Rendering {ch_key}/{slug}...", flush=True)
                await build_short(sb_path, mp4_path)
                print(f"Done: {ch_key}/{mp4_path.name}", flush=True)

    for ch_key, cfg in CHANNELS.items():
        for slug, title, desc, segs in cfg["items"]:
            tasks.append(process_one(ch_key, cfg, slug, title, desc, segs))

    await asyncio.gather(*tasks)

    for ch_key, cfg in CHANNELS.items():
        log_path = BASE_DIR / ch_key / "topics_log.json"
        log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
        existing = {e.get("topic") for e in log}
        for slug, title, _, _ in cfg["items"]:
            if title not in existing:
                log.append({"date": today, "format": "short", "topic": title, "file": f"{slug}.mp4"})
        log_path.write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")

    print("DAILY 25-SHORT BATCH COMPLETE!", flush=True)


if __name__ == "__main__":
    asyncio.run(run_all())

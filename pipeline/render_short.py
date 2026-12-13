"""
Render a 1080x1920 (9:16) YouTube Short .mp4 from a JSON storyboard:
- Neural voiceover + word-level timing via edge-tts
- Moving HD vertical video B-roll (.mp4) OR styled images/cards
- Phrase-synced ASS captions burned into the video
- Optional low-volume background music mixing
- Muxed to H.264/AAC MP4 via imageio-ffmpeg
"""

from __future__ import annotations

import argparse
import asyncio
import json
import subprocess
import tempfile
import textwrap
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont

WIDTH = 1080
HEIGHT = 1920
FPS = 30


def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        r"C:\Windows\Fonts\calibrib.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def format_ass_time(seconds: float) -> str:
    h = int(seconds // 3600)
    m = int((seconds % 3600) // 60)
    s = seconds % 60
    return f"{h}:{m:02d}:{s:05.2f}"


async def synth_segment_with_words(text: str, voice: str, out_mp3: Path, rate: str = "+0%") -> tuple[float, list[dict]]:
    """Synthesize speech and capture WordBoundary timings from edge-tts (with retries)."""
    words: list[dict] = []
    audio_chunks: list[bytes] = []

    for attempt in range(5):
        try:
            words = []
            audio_chunks = []
            communicate = edge_tts.Communicate(text, voice, rate=rate)
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_chunks.append(chunk["data"])
                elif chunk["type"] == "WordBoundary":
                    start = chunk["offset"] / 10_000_000.0
                    dur = chunk["duration"] / 10_000_000.0
                    words.append({"text": chunk["text"], "start": start, "end": start + dur})
            break
        except Exception as exc:
            if attempt == 4:
                raise
            print(f"TTS retry {attempt+1}/4 after error: {exc}", flush=True)
            await asyncio.sleep(2 * (attempt + 1))

    out_mp3.write_bytes(b"".join(audio_chunks))

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    proc = subprocess.run([ffmpeg, "-i", str(out_mp3)], capture_output=True, text=True)
    duration = 4.0
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            dur_str = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = dur_str.split(":")
            duration = int(h) * 3600 + int(m) * 60 + float(s)
            break

    return duration, words


def write_ass_subtitles(
    ass_path: Path,
    channel_title: str,
    header: str,
    caption: str,
    words: list[dict],
    duration: float,
    accent_rgb: tuple[int, int, int],
) -> None:
    """Create an ASS subtitle file with top header + phrase-synced bold captions."""
    r, g, b = accent_rgb
    # ASS uses &HBBGGRR
    ass_accent = f"&H00{b:02X}{g:02X}{r:02X}"

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {WIDTH}",
        f"PlayResY: {HEIGHT}",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Badge,Arial,36,{ass_accent},&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,3,0,8,60,60,90,1",
        "Style: Header,Arial,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,-1,0,0,0,100,100,0,0,1,4,2,8,60,60,220,1",
        "Style: Caption,Arial,68,&H00FFFFFF,&H0000FFFF,&H00000000,&H99000000,-1,0,0,0,100,100,0,0,1,5,2,2,60,60,360,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 0,0:00:00.00,{format_ass_time(duration)},Badge,,0,0,0,,{channel_title.upper()}",
    ]
    if header:
        lines.append(f"Dialogue: 0,0:00:00.00,{format_ass_time(duration)},Header,,0,0,0,,{header.upper()}")

    if words:
        # Group into 3-word punchy chunks
        chunk_size = 3
        for i in range(0, len(words), chunk_size):
            chunk = words[i : i + chunk_size]
            start = chunk[0]["start"]
            end = words[i + chunk_size]["start"] if i + chunk_size < len(words) else duration
            phrase = " ".join(w["text"] for w in chunk)
            lines.append(
                f"Dialogue: 1,{format_ass_time(start)},{format_ass_time(max(start + 0.15, end))},Caption,,0,0,0,,{phrase}"
            )
    else:
        wrapped = "\\N".join(textwrap.wrap(caption, width=22))
        lines.append(f"Dialogue: 1,0:00:00.00,{format_ass_time(duration)},Caption,,0,0,0,,{wrapped}")

    ass_path.write_text("\n".join(lines), encoding="utf-8")


def make_gradient_bg(accent_rgb: tuple[int, int, int]) -> Image.Image:
    img = Image.new("RGB", (WIDTH, HEIGHT), (10, 12, 18))
    draw = ImageDraw.Draw(img)
    r_a, g_a, b_a = accent_rgb
    for y in range(HEIGHT):
        t = y / HEIGHT
        glow = max(0.0, 1.0 - abs(t - 0.35) * 2.2)
        r = int(10 + r_a * 0.14 * glow)
        g = int(12 + g_a * 0.14 * glow)
        b = int(18 + b_a * 0.16 * glow)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))
    for x in range(0, WIDTH, 90):
        draw.line([(x, 0), (x, HEIGHT)], fill=(20, 24, 34))
    for y in range(0, HEIGHT, 90):
        draw.line([(0, y), (WIDTH, y)], fill=(20, 24, 34))
    return img


def prepare_bg_image(image_path: Path | None, accent_rgb: tuple[int, int, int]) -> Image.Image:
    if image_path and image_path.exists():
        src = Image.open(image_path).convert("RGB")
        src_ratio = src.width / src.height
        tgt_ratio = WIDTH / HEIGHT
        if src_ratio > tgt_ratio:
            new_h = HEIGHT
            new_w = int(HEIGHT * src_ratio)
        else:
            new_w = WIDTH
            new_h = int(WIDTH / src_ratio)
        resized = src.resize((new_w, new_h), Image.Resampling.LANCZOS)
        left = (new_w - WIDTH) // 2
        top = (new_h - HEIGHT) // 2
        bg = resized.crop((left, top, left + WIDTH, top + HEIGHT))
        overlay = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
        return Image.blend(bg, overlay, 0.32)
    return make_gradient_bg(accent_rgb)


async def build_short(storyboard_path: Path, out_mp4: Path) -> None:
    data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    channel_title = data["channel_title"]
    voice = data.get("voice", "en-US-AndrewNeural")
    rate = data.get("rate", "+0%")
    accent_rgb = tuple(data.get("accent_rgb", [0, 212, 255]))
    segments = data["segments"]
    bg_music = Path(data["bg_music"]) if data.get("bg_music") and Path(data["bg_music"]).exists() else None

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        seg_videos: list[Path] = []

        for idx, seg in enumerate(segments):
            print(f"[{idx+1}/{len(segments)}] Synthesizing voiceover + word timings...", flush=True)
            audio_path = tmp_dir / f"seg_{idx:02d}.mp3"
            dur, words = await synth_segment_with_words(seg["narration"], voice, audio_path, rate=rate)

            ass_path = tmp_dir / f"seg_{idx:02d}.ass"
            write_ass_subtitles(
                ass_path=ass_path,
                channel_title=channel_title,
                header=seg.get("header", ""),
                caption=seg["caption"],
                words=words,
                duration=dur,
                accent_rgb=accent_rgb,
            )

            video_clip = Path(seg["video"]) if seg.get("video") and Path(seg["video"]).exists() else None
            seg_mp4 = tmp_dir / f"seg_{idx:02d}.mp4"
            ass_escaped = ass_path.as_posix().replace(":", r"\:")

            print(f"[{idx+1}/{len(segments)}] Encoding {dur:.1f}s segment ({'B-roll' if video_clip else 'image'})...", flush=True)
            if video_clip:
                vf = (
                    f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
                    f"crop={WIDTH}:{HEIGHT},eq=brightness=-0.12,format=yuv420p,ass='{ass_escaped}'"
                )
                cmd = [
                    ffmpeg, "-y", "-stream_loop", "-1", "-i", str(video_clip), "-i", str(audio_path),
                    "-map", "0:v:0", "-map", "1:a:0",
                    "-vf", vf, "-r", str(FPS),
                    "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", str(seg_mp4),
                ]
            else:
                img_path = Path(seg["image"]) if seg.get("image") else None
                bg = prepare_bg_image(img_path, accent_rgb)
                slide_png = tmp_dir / f"slide_{idx:02d}.png"
                bg.save(slide_png, "PNG")
                vf = f"scale={WIDTH}:{HEIGHT},format=yuv420p,ass='{ass_escaped}'"
                cmd = [
                    ffmpeg, "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(slide_png), "-i", str(audio_path),
                    "-vf", vf,
                    "-c:v", "libx264", "-preset", "ultrafast", "-tune", "stillimage", "-c:a", "aac", "-b:a", "192k",
                    "-shortest", str(seg_mp4),
                ]

            subprocess.run(cmd, check=True, capture_output=True)
            seg_videos.append(seg_mp4)

        concat_txt = tmp_dir / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_videos), encoding="utf-8")

        if bg_music:
            raw_mp4 = tmp_dir / "raw_concat.mp4"
            subprocess.run(
                [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_mp4)],
                check=True, capture_output=True,
            )
            subprocess.run(
                [
                    ffmpeg, "-y", "-i", str(raw_mp4), "-stream_loop", "-1", "-i", str(bg_music),
                    "-filter_complex", "[1:a]volume=0.10[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                    "-map", "0:v:0", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    str(out_mp4),
                ],
                check=True, capture_output=True,
            )
        else:
            subprocess.run(
                [ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(out_mp4)],
                check=True, capture_output=True,
            )


def main() -> None:
    parser = argparse.ArgumentParser(description="Render a YouTube Short MP4 from JSON storyboard.")
    parser.add_argument("--storyboard", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    asyncio.run(build_short(args.storyboard, args.out))
    print(f"Rendered video: {args.out}")


if __name__ == "__main__":
    main()

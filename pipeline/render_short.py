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
import re
import subprocess
import tempfile
import textwrap
from pathlib import Path

import edge_tts
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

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


def normalize_tts_text(text: str) -> str:
    """Ensure comic universe numbers are pronounced digit-by-digit (e.g. Earth-616 -> Earth six one six)."""
    digit_map = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight", "9": "nine"}

    def _repl(m: re.Match[str]) -> str:
        num = m.group(1)
        if num == "1218":
            return "Earth twelve eighteen"
        if len(num) <= 3:
            return "Earth " + " ".join(digit_map[d] for d in num)
        return f"Earth {num}"

    return re.sub(r"\bEarth[-\s](\d{1,4})\b", _repl, text)


async def synth_segment_with_words(
    text: str,
    voice: str,
    out_mp3: Path,
    rate: str = "+0%",
    pitch: str = "+0Hz",
) -> tuple[float, list[dict]]:
    """Synthesize speech and capture WordBoundary timings from edge-tts (with retries)."""
    words: list[dict] = []
    audio_chunks: list[bytes] = []

    for attempt in range(5):
        try:
            words = []
            audio_chunks = []
            communicate = edge_tts.Communicate(normalize_tts_text(text), voice, rate=rate, pitch=pitch)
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
    style: str = "default",
) -> None:
    """Create an ASS subtitle file with top header + phrase-synced bold captions."""
    r, g, b = accent_rgb
    # ASS uses &HBBGGRR
    ass_accent = f"&H00{b:02X}{g:02X}{r:02X}"
    cap_color = "&H0000E5FF" if style == "mythic" else "&H00FFFFFF"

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
        f"Style: Caption,Arial,68,{cap_color},&H0000FFFF,&H00000000,&H99000000,-1,0,0,0,100,100,0,0,1,5,2,2,60,60,360,1",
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


def prepare_bg_image(image_path: Path | None, accent_rgb: tuple[int, int, int], style: str = "default") -> Image.Image:
    if image_path and image_path.exists():
        src = Image.open(image_path).convert("RGB")
        if "banner" in image_path.stem.lower() and src.width > src.height:
            # Fit wide channel banners cleanly inside the 9:16 frame so logo/tagline text is never cropped.
            out = make_gradient_bg(accent_rgb)
            fit_w = WIDTH - 72
            fit_h = int(fit_w * (src.height / src.width))
            resized = src.resize((fit_w, fit_h), Image.Resampling.LANCZOS)
            y_pos = (HEIGHT - fit_h) // 2
            out.paste(resized, (36, y_pos))
        else:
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
            if style == "comic":
                bg = ImageEnhance.Contrast(bg).enhance(1.22)
                bg = ImageEnhance.Color(bg).enhance(1.35)
            overlay = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
            out = Image.blend(bg, overlay, 0.28 if style == "comic" else 0.32)
    else:
        out = make_gradient_bg(accent_rgb)

    if style == "comic":
        draw = ImageDraw.Draw(out)
        # Bold comic-book ink panel border + accent inner trim
        draw.rectangle([18, 18, WIDTH - 19, HEIGHT - 19], outline=(0, 0, 0), width=14)
        draw.rectangle([32, 32, WIDTH - 33, HEIGHT - 33], outline=accent_rgb, width=4)
    return out


async def build_short(storyboard_path: Path, out_mp4: Path) -> None:
    data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    channel_title = data["channel_title"]
    voice = data.get("voice", "en-US-AndrewNeural")
    rate = data.get("rate", "+0%")
    pitch = data.get("pitch", "+0Hz")
    style = data.get("style", "default")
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
            seg_rate = seg.get("rate", rate)
            seg_pitch = seg.get("pitch", pitch)
            dur, words = await synth_segment_with_words(seg["narration"], voice, audio_path, rate=seg_rate, pitch=seg_pitch)

            ass_path = tmp_dir / f"seg_{idx:02d}.ass"
            caption_text = seg["caption"].upper() if style == "mythic" else seg["caption"]
            write_ass_subtitles(
                ass_path=ass_path,
                channel_title=channel_title,
                header=seg.get("header", ""),
                caption=caption_text,
                words=words,
                duration=dur,
                accent_rgb=accent_rgb,
                style=style,
            )

            video_clip = Path(seg["video"]) if seg.get("video") and Path(seg["video"]).exists() else None
            seg_mp4 = tmp_dir / f"seg_{idx:02d}.mp4"
            ass_escaped = ass_path.as_posix().replace(":", r"\:")

            print(f"[{idx+1}/{len(segments)}] Encoding {dur:.1f}s segment ({'B-roll' if video_clip else 'image'})...", flush=True)
            if video_clip:
                if style == "comic":
                    eq_filter = "eq=brightness=-0.06:contrast=1.16:saturation=1.28,vignette=PI/4,fade=t=in:st=0:d=0.16:color=white"
                elif style == "mythic":
                    eq_filter = "eq=brightness=-0.08:contrast=1.16:saturation=1.18,vignette=PI/4,fade=t=in:st=0:d=0.20"
                else:
                    eq_filter = "eq=brightness=-0.10,fade=t=in:st=0:d=0.12"
                vf = (
                    f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
                    f"crop={WIDTH}:{HEIGHT},{eq_filter},format=yuv420p,ass='{ass_escaped}'"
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
                bg = prepare_bg_image(img_path, accent_rgb, style=style)
                slide_png = tmp_dir / f"slide_{idx:02d}.png"
                bg.save(slide_png, "PNG")
                if style == "comic":
                    is_banner = bool(img_path and "banner" in img_path.stem.lower())
                    if is_banner:
                        zp = (
                            f"zoompan=z='min(1.00+0.0004*on,1.04)':d=1:"
                            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                            f"s={WIDTH}x{HEIGHT}:fps={FPS}"
                        )
                    elif idx % 2 == 0:
                        zp = (
                            f"zoompan=z='min(1.04+0.0020*on,1.22)':d=1:"
                            f"x='iw/2-(iw/zoom/2)+16*sin(on/18)':y='ih/2-(ih/zoom/2)+10*cos(on/22)':"
                            f"s={WIDTH}x{HEIGHT}:fps={FPS}"
                        )
                    elif style == "mythic":
                    zp = (
                        f"zoompan=z='min(1.0+0.0008*on,1.10)':d=1:"
                        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                        f"s={WIDTH}x{HEIGHT}:fps={FPS}"
                    )
                    vf = f"{zp},vignette=PI/4,fade=t=in:st=0:d=0.20,format=yuv420p,ass='{ass_escaped}'"
                    cmd = [
                        ffmpeg, "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(slide_png), "-i", str(audio_path),
                        "-vf", vf,
                        "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", str(seg_mp4),
                    ]
                else:
                        zp = (
                            f"zoompan=z='max(1.20-0.0016*on,1.04)':d=1:"
                            f"x='iw/2-(iw/zoom/2)-18*sin(on/20)':y='ih/2-(ih/zoom/2)':"
                            f"s={WIDTH}x{HEIGHT}:fps={FPS}"
                        )
                    vf = (
                        f"{zp},vignette=PI/4,fade=t=in:st=0:d=0.16:color=white,"
                        f"format=yuv420p,ass='{ass_escaped}'"
                    )
                    cmd = [
                        ffmpeg, "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(slide_png), "-i", str(audio_path),
                        "-vf", vf,
                        "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", str(seg_mp4),
                    ]
                elif style == "mythic":
                    zp = (
                        f"zoompan=z='min(1.0+0.0008*on,1.10)':d=1:"
                        f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
                        f"s={WIDTH}x{HEIGHT}:fps={FPS}"
                    )
                    vf = f"{zp},vignette=PI/4,fade=t=in:st=0:d=0.20,format=yuv420p,ass='{ass_escaped}'"
                    cmd = [
                        ffmpeg, "-y", "-loop", "1", "-framerate", str(FPS), "-i", str(slide_png), "-i", str(audio_path),
                        "-vf", vf,
                        "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", str(seg_mp4),
                    ]
                else:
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

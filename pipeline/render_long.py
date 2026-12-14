"""
Render a 1920x1080 (16:9) widescreen Long-Form YouTube video + 1280x720 thumbnail:
- Neural voiceover via edge-tts (with retries)
- Clean chapter/key-point slides via Pillow or landscape HD B-roll
- Subtle bottom-third captions + optional bg_music.mp3 at 8% volume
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

from render_short import normalize_tts_text

BASE_DIR = Path(__file__).resolve().parent.parent
WIDTH = 1920


def _resolve_asset(raw: str | None) -> Path | None:
    if not raw:
        return None
    p = Path(raw)
    if p.exists():
        return p
    rel = BASE_DIR / raw
    return rel if rel.exists() else None
HEIGHT = 1080
FPS = 24


def get_font(size: int, bold: bool = True) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\segoeuib.ttf" if bold else r"C:\Windows\Fonts\segoeui.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for p in candidates:
        if Path(p).exists():
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


async def synth_audio(text: str, voice: str, out_mp3: Path, rate: str = "+0%") -> float:
    for attempt in range(3):
        try:
            communicate = edge_tts.Communicate(normalize_tts_text(text), voice, rate=rate)
            await communicate.save(str(out_mp3))
            break
        except Exception as exc:
            if attempt == 2:
                raise
            print(f"TTS retry {attempt+1}/2: {exc}", flush=True)
            await asyncio.sleep(2 * (attempt + 1))

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    proc = subprocess.run([ffmpeg, "-i", str(out_mp3)], capture_output=True, text=True)
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            dur_str = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = dur_str.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 10.0


def make_widescreen_bg(image_path: Path | None, accent_rgb: tuple[int, int, int]) -> Image.Image:
    if image_path and image_path.exists():
        src = Image.open(image_path).convert("RGB")
        src_ratio = src.width / src.height
        tgt_ratio = WIDTH / HEIGHT
        if src_ratio > tgt_ratio:
            nh = HEIGHT
            nw = int(HEIGHT * src_ratio)
        else:
            nw = WIDTH
            nh = int(WIDTH / src_ratio)
        resized = src.resize((nw, nh), Image.Resampling.LANCZOS)
        left = (nw - WIDTH) // 2
        top = (nh - HEIGHT) // 2
        cropped = resized.crop((left, top, left + WIDTH, top + HEIGHT))
        return Image.blend(cropped, Image.new("RGB", (WIDTH, HEIGHT), (8, 10, 16)), 0.58)

    img = Image.new("RGB", (WIDTH, HEIGHT), (10, 12, 18))
    draw = ImageDraw.Draw(img)
    ra, ga, ba = accent_rgb
    for y in range(HEIGHT):
        glow = max(0.0, 1.0 - abs(y / HEIGHT - 0.35) * 2.0)
        draw.line([(0, y), (WIDTH, y)], fill=(int(10 + ra * 0.12 * glow), int(12 + ga * 0.12 * glow), int(18 + ba * 0.15 * glow)))
    for x in range(0, WIDTH, 120):
        draw.line([(x, 0), (x, HEIGHT)], fill=(20, 24, 34))
    for y in range(0, HEIGHT, 120):
        draw.line([(0, y), (WIDTH, y)], fill=(20, 24, 34))
    return img


def render_chapter_slide(
    channel_title: str,
    chapter_label: str,
    headline: str,
    bullets: list[str],
    image_path: Path | None,
    accent_rgb: tuple[int, int, int],
    out_png: Path,
) -> None:
    img = make_widescreen_bg(image_path, accent_rgb)
    draw = ImageDraw.Draw(img)

    # Top bar: channel name + chapter badge
    badge_font = get_font(30, bold=True)
    draw.text((80, 56), channel_title.upper(), font=badge_font, fill=accent_rgb)
    if chapter_label:
        ch_bbox = draw.textbbox((0, 0), chapter_label.upper(), font=badge_font)
        cw = ch_bbox[2] - ch_bbox[0]
        draw.rounded_rectangle([(WIDTH - cw - 130, 44), (WIDTH - 80, 104)], radius=14, fill=(18, 22, 32), outline=accent_rgb, width=2)
        draw.text((WIDTH - cw - 105, 56), chapter_label.upper(), font=badge_font, fill=(240, 240, 245))

    # Main Headline
    title_font = get_font(68, bold=True)
    y = 210
    for line in textwrap.wrap(headline, width=36):
        draw.text((92, y + 3), line, font=title_font, fill=(0, 0, 0))
        draw.text((90, y), line, font=title_font, fill=(255, 255, 255))
        y += 84

    # Accent divider
    draw.rectangle([(90, y + 18), (340, y + 25)], fill=accent_rgb)
    y += 70

    # Key bullets card
    if bullets:
        bullet_font = get_font(40, bold=False)
        for b in bullets[:4]:
            wrapped = textwrap.wrap(f"•  {b}", width=58)
            for idx, line in enumerate(wrapped):
                draw.text((92, y + 2), line, font=bullet_font, fill=(0, 0, 0))
                draw.text((90, y), line, font=bullet_font, fill=(225, 230, 240) if idx == 0 else (205, 212, 225))
                y += 54
            y += 18

    img.save(out_png, "PNG")


def render_thumbnail(
    headline: str,
    subtitle: str,
    image_path: Path | None,
    accent_rgb: tuple[int, int, int],
    out_jpg: Path,
) -> None:
    tw, th = 1280, 720
    if image_path and image_path.exists():
        bg = Image.open(image_path).convert("RGB").resize((tw, th), Image.Resampling.LANCZOS)
        bg = Image.blend(bg, Image.new("RGB", (tw, th), (6, 8, 14)), 0.45)
    else:
        bg = Image.new("RGB", (tw, th), (10, 12, 18))

    draw = ImageDraw.Draw(bg)
    draw.rectangle([(0, 0), (tw, th)], outline=accent_rgb, width=10)

    big_font = get_font(96, bold=True)
    y = 180
    for line in textwrap.wrap(headline.upper(), width=18):
        bbox = draw.textbbox((0, 0), line, font=big_font)
        x = (tw - (bbox[2] - bbox[0])) // 2
        draw.text((x + 5, y + 5), line, font=big_font, fill=(0, 0, 0))
        draw.text((x, y), line, font=big_font, fill=(255, 255, 255))
        y += 110

    if subtitle:
        sub_font = get_font(46, bold=True)
        bbox = draw.textbbox((0, 0), subtitle.upper(), font=sub_font)
        sx = (tw - (bbox[2] - bbox[0])) // 2
        draw.rounded_rectangle([(sx - 28, y + 20), (sx + (bbox[2] - bbox[0]) + 28, y + 90)], radius=14, fill=accent_rgb)
        draw.text((sx, y + 28), subtitle.upper(), font=sub_font, fill=(10, 12, 18))

    bg.save(out_jpg, "JPEG", quality=92)


async def build_long(storyboard_path: Path, out_mp4: Path, out_thumb: Path) -> None:
    data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    channel_title = data["channel_title"]
    voice = data.get("voice", "en-US-AndrewNeural")
    rate = data.get("rate", "+0%")
    accent_rgb = tuple(data.get("accent_rgb", [0, 212, 255]))
    bg_music = _resolve_asset(data.get("bg_music"))
    chapters = data["chapters"]

    thumb_img = _resolve_asset(data.get("thumbnail_bg"))
    out_thumb.parent.mkdir(parents=True, exist_ok=True)
    render_thumbnail(data["thumbnail_title"], data.get("thumbnail_subtitle", ""), thumb_img, accent_rgb, out_thumb)

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        seg_videos: list[Path] = []

        for idx, ch in enumerate(chapters):
            print(f"[{idx+1}/{len(chapters)}] Synthesizing {ch.get('chapter', '')}...", flush=True)
            audio_path = tmp_dir / f"ch_{idx:02d}.mp3"
            dur = await synth_audio(ch["narration"], voice, audio_path, rate=rate)

            video_clip = _resolve_asset(ch.get("video"))
            seg_mp4 = tmp_dir / f"ch_{idx:02d}.mp4"
            if video_clip:
                print(f"[{idx+1}/{len(chapters)}] Encoding {dur:.1f}s widescreen chapter (B-roll)...", flush=True)
                vf = (
                    f"scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
                    f"crop={WIDTH}:{HEIGHT},eq=brightness=-0.10:contrast=1.10,"
                    f"fade=t=in:st=0:d=0.25,format=yuv420p"
                )
                subprocess.run(
                    [
                        ffmpeg, "-y", "-stream_loop", "-1", "-i", str(video_clip), "-i", str(audio_path),
                        "-map", "0:v:0", "-map", "1:a:0",
                        "-vf", vf, "-r", str(FPS),
                        "-c:v", "libx264", "-preset", "ultrafast", "-c:a", "aac", "-b:a", "192k",
                        "-shortest", str(seg_mp4),
                    ],
                    check=True, capture_output=True,
                )
            else:
                slide_png = tmp_dir / f"ch_{idx:02d}.png"
                img_path = _resolve_asset(ch.get("image"))
                render_chapter_slide(
                    channel_title=channel_title,
                    chapter_label=ch.get("chapter", ""),
                    headline=ch["headline"],
                    bullets=ch.get("bullets", []),
                    image_path=img_path,
                    accent_rgb=accent_rgb,
                    out_png=slide_png,
                )
                print(f"[{idx+1}/{len(chapters)}] Encoding {dur:.1f}s widescreen chapter (animated slide)...", flush=True)
                vf = (
                    f"zoompan=z='min(1.0+0.0005*on,1.08)':d=1:"
                    f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s={WIDTH}x{HEIGHT}:fps={FPS},"
                    f"fade=t=in:st=0:d=0.25,format=yuv420p"
                )
                subprocess.run(
                    [
                        ffmpeg, "-y", "-loop", "1", "-framerate", str(FPS),
                        "-i", str(slide_png), "-i", str(audio_path),
                        "-vf", vf,
                        "-c:v", "libx264", "-preset", "ultrafast",
                        "-c:a", "aac", "-b:a", "192k", "-shortest", str(seg_mp4),
                    ],
                    check=True, capture_output=True,
                )
            seg_videos.append(seg_mp4)

        concat_txt = tmp_dir / "concat.txt"
        concat_txt.write_text("\n".join(f"file '{p.as_posix()}'" for p in seg_videos), encoding="utf-8")

        if bg_music:
            raw_mp4 = tmp_dir / "raw_long.mp4"
            subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(raw_mp4)], check=True, capture_output=True)
            subprocess.run(
                [
                    ffmpeg, "-y", "-i", str(raw_mp4), "-stream_loop", "-1", "-i", str(bg_music),
                    "-filter_complex", "[1:a]volume=0.08[bg];[0:a][bg]amix=inputs=2:duration=first:dropout_transition=2[aout]",
                    "-map", "0:v:0", "-map", "[aout]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest",
                    str(out_mp4),
                ],
                check=True, capture_output=True,
            )
        else:
            subprocess.run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat_txt), "-c", "copy", str(out_mp4)], check=True, capture_output=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render 16:9 Long-Form YouTube video + thumbnail.")
    parser.add_argument("--storyboard", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--thumbnail", required=True, type=Path)
    args = parser.parse_args()
    asyncio.run(build_long(args.storyboard, args.out, args.thumbnail))
    print(f"Rendered Long-Form: {args.out} | Thumbnail: {args.thumbnail}")


if __name__ == "__main__":
    main()

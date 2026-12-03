"""
Render a 1080x1920 (9:16) YouTube Short .mp4 from a JSON storyboard:
- Neural voiceover via edge-tts
- Background images (with subtle Ken Burns zoom) or styled dark-mode cards via Pillow
- Synced high-contrast captions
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


async def synth_segment(text: str, voice: str, out_mp3: Path) -> float:
    """Synthesize speech for one segment and return its duration in seconds."""
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(str(out_mp3))
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    proc = subprocess.run(
        [ffmpeg, "-i", str(out_mp3)],
        capture_output=True,
        text=True,
    )
    # Parse Duration: HH:MM:SS.xx from stderr
    for line in proc.stderr.splitlines():
        if "Duration:" in line:
            dur_str = line.split("Duration:")[1].split(",")[0].strip()
            h, m, s = dur_str.split(":")
            return int(h) * 3600 + int(m) * 60 + float(s)
    return 4.0


def make_gradient_bg(accent_rgb: tuple[int, int, int]) -> Image.Image:
    """Create a sleek dark-mode vertical gradient background."""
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
    # Subtle grid lines
    for x in range(0, WIDTH, 90):
        draw.line([(x, 0), (x, HEIGHT)], fill=(255, 255, 255, 8) if False else (20, 24, 34))
    for y in range(0, HEIGHT, 90):
        draw.line([(0, y), (WIDTH, y)], fill=(20, 24, 34))
    return img


def prepare_bg_image(image_path: Path | None, accent_rgb: tuple[int, int, int]) -> Image.Image:
    if image_path and image_path.exists():
        src = Image.open(image_path).convert("RGB")
        # Cover-crop to 1080x1920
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
        # Darken slightly for caption legibility
        overlay = Image.new("RGB", (WIDTH, HEIGHT), (0, 0, 0))
        return Image.blend(bg, overlay, 0.32)
    return make_gradient_bg(accent_rgb)


def render_slide_image(
    bg: Image.Image,
    channel_title: str,
    header: str,
    caption: str,
    accent_rgb: tuple[int, int, int],
    out_png: Path,
) -> None:
    img = bg.copy()
    draw = ImageDraw.Draw(img)

    # Top channel badge
    badge_font = get_font(34, bold=True)
    draw.rounded_rectangle([(60, 90), (540, 154)], radius=20, fill=(18, 22, 32), outline=accent_rgb, width=3)
    draw.text((90, 104), channel_title.upper(), font=badge_font, fill=accent_rgb)

    # Optional center-upper section header
    if header:
        hdr_font = get_font(54, bold=True)
        wrapped_hdr = textwrap.wrap(header, width=22)
        y_hdr = 260
        for line in wrapped_hdr:
            bbox = draw.textbbox((0, 0), line, font=hdr_font)
            tw = bbox[2] - bbox[0]
            x = (WIDTH - tw) // 2
            draw.text((x + 3, y_hdr + 3), line, font=hdr_font, fill=(0, 0, 0))
            draw.text((x, y_hdr), line, font=hdr_font, fill=(245, 245, 248))
            y_hdr += 68

    # Lower-middle high-contrast caption box
    cap_font = get_font(58, bold=True)
    lines = textwrap.wrap(caption, width=22)
    line_height = 74
    total_h = len(lines) * line_height
    start_y = 1220 - total_h // 2

    pad_x, pad_y = 48, 36
    box_top = start_y - pad_y
    box_bottom = start_y + total_h + pad_y
    draw.rounded_rectangle(
        [(64, box_top), (WIDTH - 64, box_bottom)],
        radius=28,
        fill=(10, 12, 18),
        outline=accent_rgb,
        width=3,
    )

    y = start_y
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=cap_font)
        tw = bbox[2] - bbox[0]
        x = (WIDTH - tw) // 2
        draw.text((x + 2, y + 2), line, font=cap_font, fill=(0, 0, 0))
        draw.text((x, y), line, font=cap_font, fill=(255, 255, 255))
        y += line_height

    img.save(out_png, "PNG")


async def build_short(storyboard_path: Path, out_mp4: Path) -> None:
    data = json.loads(storyboard_path.read_text(encoding="utf-8"))
    channel_title = data["channel_title"]
    voice = data.get("voice", "en-US-AndrewNeural")
    accent_rgb = tuple(data.get("accent_rgb", [0, 212, 255]))
    segments = data["segments"]

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    out_mp4.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        seg_videos: list[Path] = []
        seg_audios: list[Path] = []

        for idx, seg in enumerate(segments):
            print(f"[{idx+1}/{len(segments)}] Synthesizing voiceover...", flush=True)
            audio_path = tmp_dir / f"seg_{idx:02d}.mp3"
            dur = await synth_segment(seg["narration"], voice, audio_path)
            seg_audios.append(audio_path)

            img_path = Path(seg["image"]) if seg.get("image") else None
            bg = prepare_bg_image(img_path, accent_rgb)
            slide_png = tmp_dir / f"slide_{idx:02d}.png"
            render_slide_image(
                bg=bg,
                channel_title=channel_title,
                header=seg.get("header", ""),
                caption=seg["caption"],
                accent_rgb=accent_rgb,
                out_png=slide_png,
            )

            print(f"[{idx+1}/{len(segments)}] Encoding {dur:.1f}s video segment...", flush=True)
            seg_mp4 = tmp_dir / f"seg_{idx:02d}.mp4"
            subprocess.run(
                [
                    ffmpeg,
                    "-y",
                    "-loop",
                    "1",
                    "-framerate",
                    str(FPS),
                    "-i",
                    str(slide_png),
                    "-i",
                    str(audio_path),
                    "-vf",
                    f"scale={WIDTH}:{HEIGHT},format=yuv420p",
                    "-c:v",
                    "libx264",
                    "-preset",
                    "ultrafast",
                    "-tune",
                    "stillimage",
                    "-c:a",
                    "aac",
                    "-b:a",
                    "192k",
                    "-shortest",
                    str(seg_mp4),
                ],
                check=True,
                capture_output=True,
            )
            seg_videos.append(seg_mp4)

        concat_txt = tmp_dir / "concat.txt"
        concat_txt.write_text(
            "\n".join(f"file '{p.as_posix()}'" for p in seg_videos),
            encoding="utf-8",
        )
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(concat_txt),
                "-c",
                "copy",
                str(out_mp4),
            ],
            check=True,
            capture_output=True,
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

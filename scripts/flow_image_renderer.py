#!/usr/bin/env python3
"""Replace the generated stock footage with a Google Flow image slideshow.

Flow image generation is performed manually in the Google Flow web app. This
script only assembles user-provided, locally stored images into the existing
video, retaining its narration and applying the existing SRT subtitles.
"""
from __future__ import annotations

import argparse
import math
import shutil
import subprocess
from pathlib import Path

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
WIDTH, HEIGHT, FPS = 1920, 1080, 30


def list_images(image_dir: Path) -> list[Path]:
    if not image_dir.is_dir():
        raise FileNotFoundError(f"No existe la carpeta de imágenes: {image_dir}")
    images = sorted(
        p for p in image_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTENSIONS
    )
    if not images:
        raise ValueError(
            f"No hay imágenes PNG/JPG/WebP en {image_dir}. "
            "Añade las imágenes generadas en Google Flow."
        )
    return images


def probe_duration(video: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1", str(video),
        ],
        check=True, capture_output=True, text=True,
    )
    duration = float(result.stdout.strip())
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError(f"Duración de vídeo inválida: {duration}")
    return duration


def escape_filter_path(path: Path) -> str:
    # FFmpeg filter syntax needs escaping for drive/colon, quotes and backslashes.
    value = str(path.resolve()).replace("\\", "\\\\").replace(":", "\\:")
    return value.replace("'", "\\'")


def build_ffmpeg_command(video: Path, srt: Path, images: list[Path],
                         output: Path, duration: float) -> list[str]:
    segment = duration / len(images)
    frames = max(1, round(segment * FPS))
    args = ["ffmpeg", "-y", "-i", str(video)]
    for image in images:
        args += ["-loop", "1", "-framerate", str(FPS), "-t", f"{segment:.6f}", "-i", str(image)]

    filters = []
    labels = []
    for idx in range(len(images)):
        label = f"flow{idx}"
        filters.append(
            f"[{idx + 1}:v]scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=increase,"
            f"crop={WIDTH}:{HEIGHT},"
            f"zoompan=z='min(zoom+0.00012,1.08)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS},"
            f"setsar=1,format=yuv420p[{label}]"
        )
        labels.append(f"[{label}]")

    filters.append(
        "".join(labels) + f"concat=n={len(images)}:v=1:a=0[flowbase]"
    )
    subtitle_style = (
        "FontName=Arial,FontSize=22,PrimaryColour=&H00FFE36E,"
        "OutlineColour=&H00171717,BorderStyle=1,Outline=3,Shadow=0,"
        "Alignment=2,MarginV=60"
    )
    filters.append(
        f"[flowbase]subtitles='{escape_filter_path(srt)}':"
        f"force_style='{subtitle_style}'[vout]"
    )

    args += [
        "-filter_complex", ";".join(filters),
        "-map", "[vout]", "-map", "0:a:0",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
        "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
        "-t", f"{duration:.3f}", "-movflags", "+faststart", str(output),
    ]
    return args


def render_flow_images(video: Path, srt: Path, image_dir: Path, output: Path) -> Path:
    for path in (video, srt):
        if not path.is_file():
            raise FileNotFoundError(f"No se encuentra el archivo requerido: {path}")
    if shutil.which("ffmpeg") is None or shutil.which("ffprobe") is None:
        raise RuntimeError("FFmpeg y FFprobe deben estar instalados.")
    images = list_images(image_dir)
    duration = probe_duration(video)
    output.parent.mkdir(parents=True, exist_ok=True)
    command = build_ffmpeg_command(video, srt, images, output, duration)
    print(f"Google Flow: {len(images)} imágenes | {duration/60:.1f} min | 1080p")
    subprocess.run(command, check=True)
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, required=True, help="MP4 original con narración")
    parser.add_argument("--srt", type=Path, required=True, help="Subtítulos SRT")
    parser.add_argument("--image-dir", type=Path, default=Path("assets/flow/current"))
    parser.add_argument("--output", type=Path, required=True, help="MP4 de salida")
    args = parser.parse_args()
    render_flow_images(args.video, args.srt, args.image_dir, args.output)


if __name__ == "__main__":
    main()

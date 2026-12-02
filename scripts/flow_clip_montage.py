#!/usr/bin/env python3
"""Build a narrated 16:9 video from manually generated Google Flow clips."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import tempfile
from pathlib import Path


VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".webm", ".m4v"}


def natural_key(path: Path):
    return [int(part) if part.isdigit() else part.lower()
            for part in re.split(r"(\d+)", path.name)]


def run(cmd: list[str]) -> None:
    print("+", " ".join(str(x) for x in cmd))
    subprocess.run(cmd, check=True)


def probe_duration(path: Path) -> float:
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", str(path)],
        check=True, capture_output=True, text=True,
    )
    return float(result.stdout.strip())


def build(clips_dir: Path, narration: Path, output: Path, subtitles: Path | None = None,
          width: int = 1920, height: int = 1080, fps: int = 30) -> dict:
    if not clips_dir.is_dir():
        raise FileNotFoundError(f"No existe la carpeta de clips: {clips_dir}")
    if not narration.is_file():
        raise FileNotFoundError(f"No existe la narración: {narration}")
    clips = sorted((p for p in clips_dir.iterdir()
                    if p.is_file() and p.suffix.lower() in VIDEO_EXTS), key=natural_key)
    if not clips:
        raise ValueError(f"No hay clips de vídeo en {clips_dir}")
    if subtitles is not None and not subtitles.is_file():
        raise FileNotFoundError(f"No existe el SRT: {subtitles}")

    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="flow_montage_") as tmp:
        tmpdir = Path(tmp)
        normalized = []
        clip_reports = []
        for i, clip in enumerate(clips, 1):
            target = tmpdir / f"normalized_{i:04d}.mp4"
            run([
                "ffmpeg", "-y", "-i", str(clip),
                "-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                       f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:color=black,"
                       f"fps={fps},setsar=1",
                "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-pix_fmt", "yuv420p", "-r", str(fps), "-movflags", "+faststart",
                str(target),
            ])
            normalized.append(target)
            clip_reports.append({"file": clip.name, "duration_seconds": round(probe_duration(target), 3)})

        concat_file = tmpdir / "concat.txt"
        concat_file.write_text("".join(f"file '{p.as_posix()}'\n" for p in normalized),
                              encoding="utf-8")
        silent_video = tmpdir / "joined_silent.mp4"
        run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_file),
             "-c:v", "copy", "-an", str(silent_video)])

        video_duration = probe_duration(silent_video)
        audio_duration = probe_duration(narration)
        if video_duration + 0.25 < audio_duration:
            raise ValueError(
                f"Los clips suman {video_duration/60:.2f} min y la narración "
                f"{audio_duration/60:.2f} min. Añade clips; no se repetirá automáticamente "
                "la secuencia ni se congelará una imagen para rellenar."
            )

        command = ["ffmpeg", "-y", "-i", str(silent_video), "-i", str(narration),
                   "-map", "0:v:0", "-map", "1:a:0", "-t", f"{audio_duration:.3f}"]
        if subtitles is not None:
            # SRT is burned only when explicitly supplied. Use a simple relative path
            # in CI and escape characters used by FFmpeg's filter parser.
            srt_path = str(subtitles.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
            command += ["-vf", f"subtitles='{srt_path}'"]
        command += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-movflags", "+faststart",
                    str(output)]
        run(command)

    final_duration = probe_duration(output)
    report = {
        "status": "ok",
        "clips_count": len(clips),
        "clips": clip_reports,
        "narration": str(narration),
        "narration_duration_seconds": round(audio_duration, 3),
        "joined_clip_duration_seconds": round(video_duration, 3),
        "final_duration_seconds": round(final_duration, 3),
        "subtitles_burned": subtitles is not None,
        "output": str(output),
    }
    report_path = output.with_suffix(".qa.json")
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clips-dir", type=Path, required=True)
    parser.add_argument("--narration", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--subtitles", type=Path)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()
    build(args.clips_dir, args.narration, args.output, args.subtitles,
          args.width, args.height, args.fps)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Build a narrated 16:9 video from manually generated Google Flow clips."""
from __future__ import annotations

import argparse
import csv
import json
import re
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


def read_sfx_manifest(manifest: Path | None) -> list[dict]:
    if manifest is None:
        return []
    if not manifest.is_file():
        raise FileNotFoundError(f"No existe el manifiesto SFX: {manifest}")
    entries = []
    with manifest.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"file", "start_seconds", "volume"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError("sfx.csv debe incluir columnas file,start_seconds,volume")
        for row in reader:
            if not row.get("file", "").strip():
                continue
            path = (manifest.parent / row["file"]).resolve()
            start = float(row["start_seconds"])
            volume = float(row["volume"])
            if start < 0 or not 0 <= volume <= 2:
                raise ValueError("start_seconds debe ser >=0 y volume entre 0 y 2")
            if not path.is_file():
                raise FileNotFoundError(f"No existe el SFX: {path}")
            entries.append({"path": path, "start_seconds": start, "volume": volume})
    return entries


def build(clips_dir: Path, narration: Path, output: Path, subtitles: Path | None = None,
          music: Path | None = None, music_volume: float = 0.10,
          sfx_manifest: Path | None = None, width: int = 1920, height: int = 1080,
          fps: int = 30) -> dict:
    if not clips_dir.is_dir():
        raise FileNotFoundError(f"No existe la carpeta de clips: {clips_dir}")
    if not narration.is_file():
        raise FileNotFoundError(f"No existe la narración: {narration}")
    if music is not None and not music.is_file():
        raise FileNotFoundError(f"No existe la música: {music}")
    if not 0 <= music_volume <= 0.5:
        raise ValueError("music_volume debe estar entre 0 y 0.5")
    clips = sorted((p for p in clips_dir.iterdir()
                    if p.is_file() and p.suffix.lower() in VIDEO_EXTS), key=natural_key)
    if not clips:
        raise ValueError(f"No hay clips de vídeo en {clips_dir}")
    if subtitles is not None and not subtitles.is_file():
        raise FileNotFoundError(f"No existe el SRT: {subtitles}")
    sfx = read_sfx_manifest(sfx_manifest)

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

        command = ["ffmpeg", "-y", "-i", str(silent_video), "-i", str(narration)]
        input_index = 2
        music_index = None
        if music is not None:
            music_index = input_index
            command += ["-stream_loop", "-1", "-i", str(music)]
            input_index += 1
        sfx_indexes = []
        for entry in sfx:
            sfx_indexes.append(input_index)
            command += ["-i", str(entry["path"])]
            input_index += 1

        filters = [f"[1:a]aresample=48000,apad,atrim=duration={audio_duration:.3f},volume=1.0[voice]"]
        mix_inputs = ["[voice]"]
        if music_index is not None:
            filters.append(
                f"[{music_index}:a]aresample=48000,volume={music_volume},"
                f"atrim=duration={audio_duration:.3f}[bg]"
            )
            mix_inputs.append("[bg]")
        for i, (entry, idx) in enumerate(zip(sfx, sfx_indexes)):
            delay = round(entry["start_seconds"] * 1000)
            filters.append(
                f"[{idx}:a]aresample=48000,volume={entry['volume']},"
                f"adelay={delay}|{delay},apad,atrim=duration={audio_duration:.3f}[sfx{i}]"
            )
            mix_inputs.append(f"[sfx{i}]")
        filters.append(
            "".join(mix_inputs) + f"amix=inputs={len(mix_inputs)}:duration=first:"
            "dropout_transition=2,loudnorm=I=-16:TP=-1.5:LRA=11[mixed]"
        )

        command += ["-filter_complex", ";".join(filters), "-map", "0:v:0", "-map", "[mixed]",
                   "-t", f"{audio_duration:.3f}"]
        if subtitles is not None:
            srt_path = str(subtitles.resolve()).replace("\\", "\\\\").replace(":", "\\:").replace("'", "\\'")
            command += ["-vf", f"subtitles='{srt_path}'"]
        command += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
                    "-movflags", "+faststart", str(output)]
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
        "music_used": str(music) if music else None,
        "music_volume": music_volume if music else None,
        "sfx_count": len(sfx),
        "output": str(output),
    }
    output.with_suffix(".qa.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clips-dir", type=Path, required=True)
    parser.add_argument("--narration", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--subtitles", type=Path)
    parser.add_argument("--music", type=Path)
    parser.add_argument("--music-volume", type=float, default=0.10)
    parser.add_argument("--sfx-manifest", type=Path)
    parser.add_argument("--width", type=int, default=1920)
    parser.add_argument("--height", type=int, default=1080)
    parser.add_argument("--fps", type=int, default=30)
    args = parser.parse_args()
    build(args.clips_dir, args.narration, args.output, args.subtitles, args.music,
          args.music_volume, args.sfx_manifest, args.width, args.height, args.fps)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Validate downloaded Google Flow images against the episode scene manifest."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
from pathlib import Path

from PIL import Image

EXTENSIONS = {".png", ".jpg", ".jpeg", ".webp"}
MIN_WIDTH, MIN_HEIGHT = 1280, 720
TARGET_RATIO = 16 / 9
RATIO_TOLERANCE = 0.035


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def validate_images(manifest_path: Path, image_dir: Path, report_path: Path) -> dict:
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Scene manifest not found: {manifest_path}")
    if not image_dir.is_dir():
        raise FileNotFoundError(f"Image directory not found: {image_dir}")

    with manifest_path.open(newline="", encoding="utf-8-sig") as stream:
        scenes = list(csv.DictReader(stream))
    if not scenes:
        raise ValueError("Scene manifest is empty.")
    scenes.sort(key=lambda row: int(row.get("scene_id") or 0))

    images = sorted(p for p in image_dir.iterdir()
                    if p.is_file() and p.suffix.lower() in EXTENSIONS)
    by_stem: dict[str, list[Path]] = {}
    for image in images:
        by_stem.setdefault(image.stem, []).append(image)

    issues: list[dict] = []
    scene_results: list[dict] = []
    used: set[Path] = set()
    hashes: dict[str, Path] = {}

    def issue(level: str, scene: str, message: str) -> None:
        issues.append({"level": level, "scene": scene, "message": message})

    for scene in scenes:
        scene_id = str(scene.get("scene_id", "")).zfill(3)
        stem = str(scene.get("filename", "")).strip()
        candidates = by_stem.get(stem, [])
        if not stem or not candidates:
            issue("ERROR", scene_id, f"Missing image for expected scene {scene_id} ({stem or 'empty filename'}).")
            scene_results.append({"scene_id": scene_id, "filename": stem, "status": "MISSING"})
            continue
        if len(candidates) > 1:
            issue("ERROR", scene_id, f"More than one image uses the scene name {stem}: " +
                  ", ".join(p.name for p in candidates))
        image = candidates[0]
        used.add(image)
        try:
            with Image.open(image) as im:
                width, height = im.size
                ratio = width / height
                im.verify()
            if width < MIN_WIDTH or height < MIN_HEIGHT:
                issue("ERROR", scene_id, f"{image.name} is {width}x{height}; minimum is {MIN_WIDTH}x{MIN_HEIGHT}.")
            if abs(ratio - TARGET_RATIO) > RATIO_TOLERANCE:
                issue("ERROR", scene_id, f"{image.name} ratio is {ratio:.3f}; expected 16:9 (tolerance ±{RATIO_TOLERANCE:.3f}).")
            digest = sha256(image)
            if digest in hashes:
                issue("ERROR", scene_id, f"Image is byte-identical to {hashes[digest].name}; replace the repeated scene.")
            else:
                hashes[digest] = image
            scene_results.append({"scene_id": scene_id, "filename": image.name,
                                 "status": "OK" if not any(i["level"] == "ERROR" and i["scene"] == scene_id for i in issues) else "CHECK",
                                 "width": width, "height": height, "ratio": round(ratio, 4)})
        except Exception as exc:
            issue("ERROR", scene_id, f"Cannot decode {image.name}: {exc}")
            scene_results.append({"scene_id": scene_id, "filename": image.name, "status": "INVALID"})

    extras = [p for p in images if p not in used]
    for extra in extras:
        issue("ERROR", "-", f"Unexpected image not referenced by manifest: {extra.name}; remove it or move it outside the current episode folder.")

    errors = sum(i["level"] == "ERROR" for i in issues)
    warnings = sum(i["level"] == "WARNING" for i in issues)
    result = {
        "scene_count": len(scenes), "image_count": len(images),
        "valid_scene_count": sum(s["status"] == "OK" for s in scene_results),
        "error_count": errors, "warning_count": warnings,
        "passed": errors == 0, "scenes": scene_results, "issues": issues,
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Google Flow image validation", "",
             f"- Scenes expected: {len(scenes)}",
             f"- Images found: {len(images)}",
             f"- Scenes OK: {result['valid_scene_count']}",
             f"- Errors: {errors}",
             f"- Warnings: {warnings}",
             f"- Result: {'PASS' if errors == 0 else 'FAIL'}", "",
             "## Scene checklist", "",
             "| Scene | File | Status | Dimensions |",
             "|---|---|---|---|"]
    for item in scene_results:
        dims = f"{item.get('width','?')}×{item.get('height','?')}"
        lines.append(f"| {item['scene_id']} | {item['filename']} | {item['status']} | {dims} |")
    lines += ["", "## Issues", ""]
    lines += [f"- **{i['level']}** — Scene {i['scene']}: {i['message']}" for i in issues] or ["No issues detected."]
    lines += ["", "## Scope", "",
              "This checks file presence, decodability, dimensions, aspect ratio and byte-identical duplicates. " 
              "It does not judge whether the picture matches the narration or preserves the reference character; " 
              "review the images visually before rendering.", ""]
    report_path.write_text("\n".join(lines), encoding="utf-8")
    report_path.with_suffix(".json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Flow image validation: {result['valid_scene_count']}/{len(scenes)} scenes OK; {errors} errors, {warnings} warnings.")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=Path("output/flow_prompt_pack/scene_manifest.csv"))
    parser.add_argument("--image-dir", type=Path, default=Path("assets/flow/current"))
    parser.add_argument("--report", type=Path, default=Path("output/flow_image_validation_report.md"))
    parser.add_argument("--strict", action="store_true", help="Exit non-zero when any scene has a validation error.")
    args = parser.parse_args()
    result = validate_images(args.manifest, args.image_dir, args.report)
    if args.strict and not result["passed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()

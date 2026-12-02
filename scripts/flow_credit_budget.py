#!/usr/bin/env python3
"""Estimate and enforce a planned Google Flow credit budget before generation.

This tool does not connect to Flow or consume credits. It checks a CSV plan
against per-episode and monthly budgets so the creator can decide what to
generate manually.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path


def generation_cost(model: str, duration: int, resolution: str) -> int:
    model = model.strip().lower()
    resolution = resolution.strip().lower()
    if model == "veo31_lite":
        if duration not in (4, 6, 8) or resolution != "720p":
            raise ValueError("Veo 3.1 Lite requiere 4, 6 u 8 s a 720p.")
        return 10  # non-Ultra plan, per official Flow credit table
    if model == "omni_flash_1_2":
        if duration < 1 or duration > 15:
            raise ValueError("Omni Flash 1.2 permite estimar entre 1 y 15 segundos.")
        if resolution not in ("360p", "720p"):
            raise ValueError("Omni Flash 1.2: resolución debe ser 360p o 720p.")
        per_second = 1 if resolution == "360p" else 3
        extra_per_second = 2 if resolution == "360p" else 6
        return min(duration, 10) * per_second + max(0, duration - 10) * extra_per_second
    raise ValueError(f"Modelo no reconocido: {model}")


def estimate(plan_csv: Path, episode_budget: int, monthly_budget: int) -> dict:
    if not plan_csv.is_file():
        raise FileNotFoundError(plan_csv)
    total = 0
    rows = []
    with plan_csv.open(newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        required = {"clip_id", "model", "duration_seconds", "resolution", "generations"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError("CSV debe incluir: clip_id,model,duration_seconds,resolution,generations")
        for row in reader:
            if not row.get("clip_id", "").strip():
                continue
            duration = int(row["duration_seconds"])
            generations = int(row["generations"])
            if generations < 1:
                raise ValueError(f"{row['clip_id']}: generations debe ser >=1.")
            cost_each = generation_cost(row["model"], duration, row["resolution"])
            line_cost = cost_each * generations
            total += line_cost
            rows.append({
                "clip_id": row["clip_id"],
                "model": row["model"],
                "duration_seconds": duration,
                "resolution": row["resolution"],
                "generations_including_retries": generations,
                "credits_per_generation": cost_each,
                "planned_credits": line_cost,
            })
    if not rows:
        raise ValueError("El plan no contiene clips.")
    result = {
        "planned_credits": total,
        "episode_budget": episode_budget,
        "monthly_budget": monthly_budget,
        "episode_budget_ok": total <= episode_budget,
        "monthly_budget_ok": total <= monthly_budget,
        "estimated_videos_per_month_at_this_plan": monthly_budget // total if total else 0,
        "clips": rows,
        "note": "Estimación de generaciones manuales; Flow puede producir varias salidas por una solicitud. Confirma el coste mostrado en Flow antes de generar.",
    }
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True, help="CSV con clips y generaciones planeadas")
    parser.add_argument("--episode-budget", type=int, default=100)
    parser.add_argument("--monthly-budget", type=int, default=1000)
    parser.add_argument("--report", type=Path, help="Ruta opcional para guardar reporte JSON")
    args = parser.parse_args()
    result = estimate(args.plan, args.episode_budget, args.monthly_budget)
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    print(rendered)
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered, encoding="utf-8")
    if not result["episode_budget_ok"] or not result["monthly_budget_ok"]:
        print("BLOQUEADO: reduce clips, duración, resolución o regeneraciones antes de generar.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()

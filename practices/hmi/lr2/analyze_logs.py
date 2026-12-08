# -*- coding: utf-8 -*-
"""Анализ JSONL-лога ЛР2 без внешних зависимостей."""
from __future__ import annotations

import argparse
import csv
import json
import statistics
from collections import defaultdict
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_LOG = HERE / "test_logs.jsonl"
GOMS = {"S1": 18.02, "S2": 29.64, "S3": 64.98}


def parse_log(path: Path) -> dict[str, list[dict]]:
    sessions: dict[tuple[str, str, str], dict] = {}
    result: dict[str, list[dict]] = defaultdict(list)
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            event = json.loads(line)
            actor = event["actor"]["id"]
            scenario = event["object"]["id"] if event["object"]["type"] == "scenario" else None
            correlation = event["context"].get("correlation_id", "")
            if event["action"] == "scenario_start":
                sessions[(actor, scenario, correlation)] = {
                    "start": datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00")),
                    "role": event["actor"]["role"],
                }
            elif event["action"] == "scenario_end":
                key = (actor, scenario, correlation)
                if key not in sessions:
                    continue
                end = datetime.fromisoformat(event["timestamp"].replace("Z", "+00:00"))
                result[scenario].append({
                    "participant": actor,
                    "role": sessions[key]["role"],
                    "duration": round((end - sessions[key]["start"]).total_seconds(), 3),
                })
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--log", type=Path, default=DEFAULT_LOG)
    parser.add_argument("--write", action="store_true", help="записать log_analysis.txt и scenario_stats.csv")
    parser.add_argument("--out-dir", type=Path, default=HERE)
    args = parser.parse_args()

    sessions = parse_log(args.log)
    lines = [
        "АНАЛИЗ ЛОГ-ФАЙЛА ТЕСТИРОВАНИЯ ПРОТОТИПА ResiliLib",
        "Сценарий | Испытуемые | Среднее | СКО | GOMS | Отклонение",
    ]
    rows = []
    for scenario in ("S1", "S2", "S3"):
        items = sorted(sessions.get(scenario, []), key=lambda r: r["participant"])
        if not items:
            lines.append(f"{scenario} | нет данных")
            continue
        values = [item["duration"] for item in items]
        mean = statistics.mean(values)
        sd = statistics.pstdev(values)
        deviation = (mean - GOMS[scenario]) / GOMS[scenario] * 100
        names = ", ".join(f"{item['participant']}={item['duration']:.1f}" for item in items)
        lines.append(f"{scenario} | {names} | {mean:.2f} | {sd:.2f} | {GOMS[scenario]:.2f} | {deviation:+.1f}%")
        rows.append([scenario, *[f"{v:.2f}" for v in values], f"{mean:.2f}", f"{sd:.2f}",
                     f"{GOMS[scenario]:.2f}", f"{deviation:+.1f}"])

    text = "\n".join(lines)
    print(text)
    print(f"\nСессий: {sum(len(v) for v in sessions.values())}")

    if args.write:
        args.out_dir.mkdir(parents=True, exist_ok=True)
        (args.out_dir / "log_analysis.txt").write_text(text + "\n", encoding="utf-8")
        with (args.out_dir / "scenario_stats.csv").open("w", encoding="utf-8-sig", newline="") as stream:
            writer = csv.writer(stream, delimiter=";")
            writer.writerow(["scenario"] + [f"P{i}" for i in range(1, 6)] + ["mean", "sd", "goms", "deviation_percent"])
            writer.writerows(rows)
        print(f"Записаны логи анализа в {args.out_dir}")


if __name__ == "__main__":
    main()

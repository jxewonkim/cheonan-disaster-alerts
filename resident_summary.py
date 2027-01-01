"""Summarise the 320 simulated resident answers by scenario and by model.

Usage: uv run python resident_summary.py
"""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
ANSWERS = ROOT / "data" / "resident_answers.csv"
OUTPUT = ROOT / "results" / "resident_summary.csv"

HEADER = ("model", "scenario", "go_out", "stay_home", "do_not_know")
ACTIONS = {
    "지금 집을 나가 이동한다": "go_out",
    "집에 있는다": "stay_home",
    "무엇을 하라는지 모르겠다": "do_not_know",
}


def load(path: Path = ANSWERS) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def summarise(answers: list[dict[str, str]]) -> list[tuple[str | int, ...]]:
    """One row per scenario for both models together ("all"), then per model."""
    counts: Counter[tuple[str, str, str]] = Counter()
    for row in answers:
        # An unlisted action raises KeyError, so no answer is dropped silently
        action = ACTIONS[row["행동"]]
        counts["all", row["상황"], action] += 1
        counts[row["모델"], row["상황"], action] += 1
    groups = dict.fromkeys((model, scenario) for model, scenario, _ in counts)
    order = {"all": 0, "smol": 1, "default": 2}
    return [
        (model, scenario, *(counts[model, scenario, action] for action in ACTIONS.values()))
        for model, scenario in sorted(groups, key=lambda g: (order[g[0]], g[1]))
    ]


def main() -> None:
    rows = summarise(load())
    with OUTPUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(HEADER)
        writer.writerows(rows)
    for model, scenario, *values in rows:
        print(f"{model:8} {scenario[:2]}", *(f"{v:3}" for v in values))


if __name__ == "__main__":
    main()

"""Count the disaster alerts quoted in the Cheonan proposal.

Usage: uv run python alert_counts.py --csv PATH
"""
import argparse
import csv
import re
from dataclasses import dataclass
from pathlib import Path

OUTPUT = Path(__file__).resolve().parent / "results" / "alert_counts.csv"

PROVINCE_WIDE = {"충청남도", "충청남도 전체"}
CITY = "충청남도 천안시"
WATER_KINDS = {"호우", "홍수", "산사태"}  # heavy rain, flood, landslide

# "in an emergency", "signs of danger", "dangerous situation"
VAGUE_TIMING = re.compile(r"유사시|위험\s?징후|위험\s?상황")
# Rivers in the city, then all of its towns (읍) and townships (면)
NAMED_PLACE = re.compile(
    r"곡교천|성환천|병천천|천안천|원성천"
    r"|목천읍|성환읍|성거읍|직산읍"
    r"|풍세면|광덕면|북면|성남면|수신면|병천면|동면|입장면"
)


@dataclass(frozen=True)
class Alert:
    sent_at: str  # YYYY-MM-DD HH:MM:SS
    text: str
    kind: str
    areas: tuple[str, ...]


def load(path: Path) -> list[Alert]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [
            Alert(
                sent_at=row["일시"],
                text=" ".join(row["내용"].split()),
                kind=row["재해구분"],
                areas=tuple(a.strip() for a in row["수신지역"].split(",")),
            )
            for row in csv.DictReader(f)
        ]


def sender(alert: Alert) -> str:
    """The issuing body is the last [bracketed] name in the message."""
    names = re.findall(r"\[([^\[\]]+)\]", alert.text)
    return names[-1].strip() if names else ""


def names_cheonan(alert: Alert) -> bool:
    return any(area.startswith(CITY) for area in alert.areas)


def reaches_cheonan(alert: Alert) -> bool:
    return names_cheonan(alert) or not PROVINCE_WIDE.isdisjoint(alert.areas)


def reaches_township(alert: Alert, district: str, township: str) -> bool:
    """True if sent to the province, the city, the district or the township itself."""
    covering = PROVINCE_WIDE | {CITY, f"{CITY} {district}", f"{CITY} {district} {township}"}
    return not covering.isdisjoint(alert.areas)


def is_heat(alert: Alert) -> bool:
    return alert.kind == "폭염"


def mentions_shelter(alert: Alert) -> bool:
    return "무더위쉼터" in alert.text.replace(" ", "")


def is_city_evacuation(alert: Alert) -> bool:
    return (
        sender(alert).startswith("천안시")
        and alert.kind in WATER_KINDS
        and "대피" in alert.text
    )


def count(alerts: list[Alert]) -> list[tuple[str, str | int, str]]:
    """Return (measure, value, definition) rows."""
    dates = [a.sent_at[:10] for a in alerts]
    named = [a for a in alerts if names_cheonan(a)]
    heat = [a for a in named if is_heat(a)]
    pungse = [
        a for a in alerts
        if a.sent_at.startswith("2025-07-17") and reaches_township(a, "동남구", "풍세면")
    ]
    evacuation = [a for a in alerts if is_city_evacuation(a)]
    return [
        ("total_alerts", len(alerts), "All rows in the file, missing-person alerts already removed"),
        ("first_date", min(dates), "Earliest alert date in the file"),
        ("last_date", max(dates), "Latest alert date in the file"),
        ("names_cheonan", len(named), "Recipient list names Cheonan or an area inside it"),
        ("reaches_cheonan", sum(map(reaches_cheonan, alerts)),
         "names_cheonan plus alerts sent to the whole province"),
        ("heat", len(heat), "names_cheonan and disaster type is heat wave"),
        ("heat_with_shelter", sum(map(mentions_shelter, heat)),
         "heat and the text contains 무더위쉼터 (cooling shelter), spaces ignored"),
        ("pungse_2025_07_17", len(pungse),
         "Sent on 2025-07-17 to the province, Cheonan, Dongnam-gu or Pungse-myeon"),
        ("pungse_2025_07_17_senders", len({sender(a) for a in pungse}),
         "Distinct issuing bodies in pungse_2025_07_17"),
        ("city_evacuation", len(evacuation),
         "Issued by Cheonan, type is heavy rain, flood or landslide, text contains 대피 (evacuate)"),
        ("city_evacuation_vague_timing", sum(bool(VAGUE_TIMING.search(a.text)) for a in evacuation),
         "city_evacuation and the text contains 유사시, 위험징후 or 위험상황"),
        ("city_evacuation_named_place", sum(bool(NAMED_PLACE.search(a.text)) for a in evacuation),
         "city_evacuation and the text names a river, town or township in Cheonan"),
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--csv", type=Path, required=True, help="disaster alert CSV (UTF-8)")
    rows = count(load(parser.parse_args().csv))
    with OUTPUT.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("measure", "value", "definition"))
        writer.writerows(rows)
    for measure, value, _ in rows:
        print(f"{measure:30} {value}")


if __name__ == "__main__":
    main()

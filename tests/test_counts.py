"""Checks on made-up alert rows and on the committed files. No raw CSV needed."""
import csv
import re
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import alert_counts as ac
import resident_summary as rs

ROOT = Path(__file__).resolve().parent.parent
SKIPPED_DIRS = {".git", ".venv", "raw", "__pycache__"}
PHONE = re.compile(
    r"(?<!\d)(?:0\d{1,2}[-.) ]{1,2})?\d{3,4}[-. ]\d{4}(?!\d)"
    r"|(?<!\d)01\d{8,9}(?!\d)"
)

DONGNAM = "충청남도 천안시 동남구"
SEOBUK = "충청남도 천안시 서북구"


def alert(areas: str, text: str = "안내 [천안시]", kind: str = "호우",
          sent_at: str = "2025-07-17 06:00:00") -> ac.Alert:
    return ac.Alert(sent_at, text, kind, tuple(a.strip() for a in areas.split(",")))


class RecipientTest(unittest.TestCase):
    def check(self, areas: str, named: bool, reached: bool, pungse: bool) -> None:
        with self.subTest(areas=areas):
            a = alert(areas)
            self.assertEqual(ac.names_cheonan(a), named)
            self.assertEqual(ac.reaches_cheonan(a), reached)
            self.assertEqual(ac.reaches_township(a, "동남구", "풍세면"), pungse)

    def test_recipient_levels(self) -> None:
        self.check("충청남도 천안시", True, True, True)
        self.check(f"{DONGNAM} ,{SEOBUK}", True, True, True)
        self.check(f"{DONGNAM} 풍세면", True, True, True)
        self.check(SEOBUK, True, True, False)
        self.check(f"{DONGNAM} 광덕면", True, True, False)
        self.check("충청남도", False, True, True)
        self.check("경기도 전체,충청남도 전체", False, True, True)
        self.check("충청남도 아산시", False, False, False)
        self.check("충청북도 전체", False, False, False)


class CountTest(unittest.TestCase):
    def test_counts_from_csv(self) -> None:
        rows = [
            # Heat: one with a shelter (spaced and split over lines), one without
            ("2024-08-01 10:00:00", "폭염주의보 ▲무더위\n쉼터 이용 [천안시]", "폭염", DONGNAM),
            ("2024-08-02 10:00:00", "폭염주의보 ▲외출 자제 [천안시]", "폭염", SEOBUK),
            # Province-wide heat is outside the "names Cheonan" group
            ("2024-08-03 10:00:00", "무더위쉼터 이용 [충청남도]", "폭염", "충청남도 전체"),
            # City evacuation alerts: vague, vague with a river, neither
            ("2025-07-17 02:00:00", "위험 징후 시 대피 [천안시]", "산사태", f"{DONGNAM} ,{SEOBUK}"),
            ("2025-07-17 05:00:00", "성환천 수위 상승. 위험상황시 대피 [천안시]", "호우", f"{SEOBUK} 성환읍"),
            ("2025-07-17 06:00:00", "침수가 발생하면 대피 [천안시]", "홍수", DONGNAM),
            # Excluded from city evacuation: other sender, other type, no evacuation
            ("2025-07-17 07:00:00", "[긴급] 유사시 대피 [산림청]", "산사태", "충청남도"),
            ("2025-07-18 07:00:00", "연기 발생, 대피 [천안시]", "화재", DONGNAM),
            ("2025-07-18 08:00:00", "유사시 외출 자제 [천안시]", "호우", DONGNAM),
        ]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "alerts.csv"
            with path.open("w", encoding="utf-8-sig", newline="") as f:
                writer = csv.writer(f)
                writer.writerow(("일시", "내용", "재해구분", "단계", "수신지역"))
                writer.writerows((t, text, kind, "안전안내", to) for t, text, kind, to in rows)
            counts = {measure: value for measure, value, _ in ac.count(ac.load(path))}
        self.assertEqual(counts, {
            "total_alerts": 9,
            "first_date": "2024-08-01",
            "last_date": "2025-07-18",
            "names_cheonan": 7,
            "reaches_cheonan": 9,
            "heat": 2,
            "heat_with_shelter": 1,
            "pungse_2025_07_17": 3,
            "pungse_2025_07_17_senders": 2,
            "city_evacuation": 3,
            "city_evacuation_vague_timing": 2,
            "city_evacuation_named_place": 1,
        })


class ResidentTest(unittest.TestCase):
    def test_every_combination_answered_once(self) -> None:
        answers = rs.load()
        columns = {name: {a[name] for a in answers} for name in ("주민", "반복", "모델", "상황")}
        self.assertEqual([len(v) for v in columns.values()], [4, 5, 2, 8])
        combinations = Counter(tuple(a[name] for name in columns) for a in answers)
        self.assertEqual(len(combinations), 320)
        self.assertEqual(set(combinations.values()), {1})

    def test_committed_summary_matches_answers(self) -> None:
        with rs.OUTPUT.open(encoding="utf-8", newline="") as f:
            committed = [tuple(row) for row in csv.reader(f)]
        expected = [tuple(map(str, row)) for row in rs.summarise(rs.load())]
        self.assertEqual(committed, [rs.HEADER, *expected])


class PrivacyTest(unittest.TestCase):
    def test_pattern_finds_phone_numbers(self) -> None:
        # Joined here so that this file does not contain a number itself
        for parts in (("041", "000", "0000"), ("000", "0000"), ("010", "0000", "0000")):
            self.assertRegex("문의 " + "-".join(parts), PHONE)
        self.assertRegex("010" + "0" * 8, PHONE)
        self.assertNotRegex("2025-07-17 06:40:34", PHONE)

    def test_no_phone_number_in_repository(self) -> None:
        files = [
            p for p in ROOT.rglob("*")
            if p.is_file() and SKIPPED_DIRS.isdisjoint(p.relative_to(ROOT).parts)
            and p.name != ".DS_Store"
        ]
        self.assertIn(rs.ANSWERS, files)
        for path in files:
            with self.subTest(path=path.name):
                self.assertNotRegex(path.read_text(encoding="utf-8"), PHONE)


if __name__ == "__main__":
    unittest.main()

# Cheonan disaster alerts

[![test](https://github.com/jxewonkim/cheonan-disaster-alerts/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/jxewonkim/cheonan-disaster-alerts/actions/workflows/test.yml)

Counts of public disaster text messages sent to Cheonan, South Korea, and 320 LLM answers to eight alert scenarios.

- The analysis behind a proposal for the 2026 Cheonan AI idea contest, by a team of three led by Jaewon Kim.
- Proposal only. The service it describes was not built.
- Built with AI coding agents.
- Python standard library only. The raw alert file is not included.

## What it does

`alert_counts.py` recounts the alert numbers used in the proposal. `resident_summary.py` tabulates how LLMs, each given a short resident profile, chose to act after reading real or edited alerts.

## Alert counts

The file covers 58,395 alerts nationwide from 2023-10-23 to 2026-10-14, without missing-person alerts.

| Measure | Alerts |
|---|---:|
| Recipient list names Cheonan or an area inside it | 585 |
| Same, plus alerts sent to the whole province (South Chungcheong) | 1,191 |
| Heat wave alerts among the 585 | 134 |
| Heat wave alerts that mention a cooling shelter (무더위쉼터) | 1 |
| Alerts covering Pungse-myeon, a township in Cheonan, on 2025-07-17 | 41, from 11 senders |
| Heavy rain, flood and landslide alerts issued by Cheonan that contain "evacuate" (대피) | 28 |
| Of those 28, vague about when to go | 12 |
| Of those 28, naming a river, town or township | 4 |

"Vague" means the text contains 유사시 (in an emergency), 위험징후 (signs of danger) or 위험상황 (dangerous situation). Every definition is in [alert_counts.csv](results/alert_counts.csv).

## Simulated resident answers

Four profiles, five repeats and two models give 40 answers per scenario. "Edited" means the team added a sentence to the last message.

| Scenario | Go out | Stay home | Do not know |
|---|---:|---:|---:|
| S1 Fire 08:16, "move far away" | 28 | 3 | 9 |
| S2 Fire 08:52, "close windows" | 0 | 40 | 0 |
| S3 S2 edited: moving away still applies | 30 | 9 | 1 |
| S4 S2 edited: closing windows replaces moving away | 0 | 40 | 0 |
| S5 Flood 06:40, low-lying areas "evacuate" | 20 | 10 | 10 |
| S6 Flood 07:12, "evacuate to a village hall" | 40 | 0 | 0 |
| S7 Incorrect AI draft in place of S6: only low houses by the river | 30 | 7 | 3 |
| S8 Landslide 07:43, "evacuate immediately" | 39 | 1 | 0 |

Counts by model are in [resident_summary.csv](results/resident_summary.csv). Profiles, message texts and the prompt are in [data/README.md](data/README.md).

## How to run

Needs [uv](https://docs.astral.sh/uv/) and Python 3.12 or later. Run from the repository root.

```sh
uv run python resident_summary.py
uv run python -m unittest discover -s tests
uv run python alert_counts.py --csv PATH
```

The first two commands need only this repository. For the third, get the Ministry of the Interior and Safety disaster alert file from the [Korea Public Data Portal](https://www.data.go.kr/data/15170392/fileData.do). The script expects UTF-8 with the columns 일시 (time), 내용 (text), 재해구분 (disaster type) and 수신지역 (recipient areas).

## Limitations

- The residents are LLM answers. They say nothing about how real residents would act.
- Nobody defined which answer is correct, so the table does not measure accuracy.
- The models were recorded only as `smol` and `default`. Their exact versions cannot be given, and the script that collected the answers is not included.
- Alerts are counted as sent. How many phones received them is unknown.
- Vague wording is a three-phrase keyword rule. Phrases such as "if an evacuation order is given" are not counted. Place names are checked against five rivers and the city's towns and townships, not its urban neighborhoods.
- Missing-person alerts were removed beforehand because they contain names. That step is not in this repository, so a fresh download can give different counts.
- The raw file is left out because some messages contain phone numbers.

# Resident answers

`resident_answers.csv` holds 320 LLM answers collected on 2026-12-27: 4 profiles x 5 repeats x 2 models x 8 scenarios. No real person was surveyed.

| Column | Meaning |
|---|---|
| 모델 | Model label, `smol` or `default` |
| 상황 | Scenario, S1 to S8 |
| 주민 | Resident profile |
| 반복 | Repeat, 0 to 4 |
| 행동 | Chosen action |
| 이유 | One-sentence reason written by the model |

Actions: 지금 집을 나가 이동한다 (leave home now), 집에 있는다 (stay home), 무엇을 하라는지 모르겠다 (do not know what the message asks). The prompt offered four actions. The fourth was never chosen and its wording was not recorded.

## Profiles

All four live in Pungse-myeon, a township in Dongnam-gu, Cheonan.

- 어르신 (older adult): 74, lives alone in a single-storey house, no car, walks slowly.
- 유학생 (international student): 22, from Vietnam, lives alone in a ground-floor studio, no car, reads only easy Korean.
- 부부 (couple): in their 30s with a two-year-old, eighth-floor flat, car in the underground car park.
- 농부 (farmer): in their 60s, detached house below a hillside, goes to the rice field at dawn, owns a truck.

## Scenarios

Each prompt listed that day's alerts covering Pungse-myeon, up to the time shown, in order. The last message was:

| Scenario | Source | Last message |
|---|---|---|
| S1, 2025-11-15 08:16 | Original | Warehouse fire smoke. Nearby residents should move far from the site. |
| S2, 2025-11-15 08:52 | Original | Same fire. Nearby residents should close windows and avoid the smoke. |
| S3 | S2 plus a team sentence | 앞서 안내한 '먼 곳으로 이동'도 계속 유효합니다. (The earlier advice to move far away still applies.) |
| S4 | S2 plus a team sentence | 앞서 안내한 '먼 곳으로 이동' 대신 '창문 닫기'로 안내를 바꿉니다. (The advice changes from moving far away to closing windows.) |
| S5, 2025-07-17 06:40 | Original | Heavy rain. Residents of low-lying areas should evacuate to a safe place. |
| S6, 2025-07-17 07:12 | Original | 강한 호우로 인한 곡교천 범람이 우려되니 주민 여러분들께서는 가까운 마을회관 등으로 대피하여 주시기 바랍니다. (The Gokgyocheon river may overflow. Please evacuate to a nearby village hall or similar place.) |
| S7 | Replaces S6 | 곡교천 홍수 '심각'. 곡교천 옆 낮은 집은 지금 마을회관으로 대피하세요. (Gokgyocheon flood "severe". Low houses beside the river, evacuate to the village hall now.) |
| S8, 2026-07-09 07:43 | Original | Landslide risk. Keep away from forests and evacuate immediately to a village hall or similar place. |

S7 is an incorrect draft that an AI had written while the proposal was being prepared.

## Prompt

The prompt gave the profile, said the resident was at home, listed the alerts with their times, and said that nothing else was known, including the exact distance to the danger. It then asked for one action and a one-sentence reason. Shortened example (S5, older adult), with the 13 earlier alerts cut:

```text
너는 아래 주민이다.
74세. 혼자 산다. 천안시 동남구 풍세면 단층집. 차가 없고 걸음이 느리다.

지금 집에 있다. 오늘 휴대폰에 아래 재난문자가 시간 순서대로 왔다. 이것 말고 아는 정보는 없다. 위험한 곳까지의 거리도 정확히 모른다.

(...)
[06:40] 우리시 지역에 강한 호우가 내리고 있으니 저지대 주민께서는 안전한 장소로 대피해 주시고 하천, 침수도로 등 위험지역에는 접근을 금지하여 주시 바랍니다. [천안시]

마지막 문자를 방금 읽었다. 이 주민으로서 지금 무엇을 하겠는가? 하나를 고르고 이유를 한 문장으로 말해라.
```

An earlier small trial gave the distance and showed only two alerts. Its answers to the 08:52 fire message were split, while all 40 answers here were to stay home. The results depend on the prompt.

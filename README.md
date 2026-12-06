# The Global Daily — news-image-20261205 v3

[![Bounty](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![Rank](https://make.fun/badge/news-image-20261205/Siriusbounty/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![Reward](https://make.fun/badge/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

One-page newspaper poster summing up Saturday 5 December 2026 in six
verified stories — [news-image-20261205](https://make.fun/bounty/news-image-20261205)
on make.fun.

- **Lead:** blast at Russia's nuclear arms centre in Sarov, five staff killed, radiation normal
- **Kyiv:** Russian strikes kill 25 across Ukraine, German embassy damaged
- **India:** RBI surprises with a +50 bps repo hike to 6%
- **Markets:** Bitcoin crashes below $50,000, first since August 2024
- **Lebanon:** grenade wounds 3 soldiers on the Beirut airport road
- **Chess:** Game 9 draw, Sindarov leads Gukesh 5.5–3.5 — FIDE World Championship, Geneva

`generate.py` draws `entry.png` (1024×1024, deterministic) from
`stories.json`; `main.ts` copies it to the grader output directory.

## Build locally

```sh
python3 generate.py --out entry.png
node main.ts   # needs MAKEFUN_OUTPUT_DIR, e.g. MAKEFUN_OUTPUT_DIR=out node main.ts
```

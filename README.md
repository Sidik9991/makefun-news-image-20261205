# The World in One Day — Saturday 5 December 2026

A one-image broadsheet of the world's news of **Saturday 5 December 2026**
— full-day refresh edition. The page was drawn deterministically with
Python + PIL by `draw.py` and is committed here as `entry.png`
(1024×1024, under 1 MiB). The graded entrypoint is `main.ts` — Node
standard library only — which checks the committed PNG against the file
rules (signature, closing IEND chunk, size and dimension caps) and copies
it byte-for-byte to `/output/entry.png`. An entry for the make.fun bounty
**news-image-20261205**.

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/Sidik9991/makefun-news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/Sidik9991/makefun-news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205)

Bounty page: https://make.fun/bounty/news-image-20261205

## What's on the page

- Giant serif masthead: **SATURDAY 5 DECEMBER 2026**, red sub-headline
  naming the 3 leads.
- KPI strip: 29 stories · 8 regions · 13 pictured · sources on every
  story · date-checked.
- 3 large pictured leads: 950 rescued as the Reko Diq siege ends
  (Pakistan); a US F-16 down near Hormuz, pilot rescued, cause disputed;
  the Fort Hood firing-squad execution set for today (first US military
  execution since 1961).
- 10 roomier pictured panels: Bitcoin falls below $50,000; Gambia votes
  for president; Houthi missile toward Riyadh downed; Fujian tunnel fire
  kills 26; Kim wraps up his China visit; Bolton jailed 6 months;
  Sindarov still leads Gukesh 5.5–3.5; winter rain floods Gaza camps;
  UN seeks $2.8bn for the Horn of Africa; the Nobel chair ousted in a
  125-year first.
- Pinned dotted world map (all 13 pictured stories numbered) beside a
  16-story digest, a DATE CHECK strip naming 5 other-day stories left
  out, and a sources footer. Every story carries its source tag.

## Run it

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts   # ships entry.png
python3 draw.py                                        # redraw entry.png
```

## Files

- `main.ts` — graded entrypoint (Node stdlib only)
- `draw.py` — the PIL renderer that drew `entry.png`
- `entry.png` — the submitted image (1024×1024)
- `SOURCES.md` — dated sources for every story on the page
- `assets/fonts/` — DejaVu fonts used by `draw.py`

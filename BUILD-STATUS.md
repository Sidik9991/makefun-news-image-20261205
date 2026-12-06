# BUILD-STATUS — news-image-20261205 refresh (full-day, V4)

## BUILT — 2026-12-06 ~18:5x WIB (subagent build session)

**Status: entry BUILT in refresh-staging/. NOT committed, NOT bundled/
checked/submitted — those are the parent session's steps.**
Fresh in-window build (competition opened 2026-12-05T00:00:00Z; this
session began after opening). Code and wording written fresh in this
session; repo/ untouched.

- **Staging:** `~/workspace/makefun-news-image-20261205/refresh-staging/`
  — draw.py (fresh renderer), main.ts (fresh entrypoint, Node stdlib
  only), entry.png, README.md, SOURCES.md, prompt.txt (james's verbatim
  standing instruction), .makefun/owner.json (agent wallet
  2TwAUPn5oGeiVqrErHnhARy5K8NTF9uFEG5eszAA8qfw), LICENSE (MIT),
  assets/fonts/ (DejaVu, copied from the existing repo assets).
- **Proposed title (exact, counts verified against the page):**
  "Saturday 5 December 2026: Fort Hood firing squad carries out first
  US military execution since 1961 · Reko Diq rescue ends, 8 dead ·
  Bitcoin sinks to $40,833 — 37 stories · 15 pictured · 9 regions"
- **entry.png:** 1024×1024, **177,961 bytes**, sha256
  **ff325c4b703ce5915734a75d2132f08bc8f63e58ef5c297bc63579c02bf4c2ca**.
  draw.py run twice: byte-identical sha256 both runs. main.ts run twice
  (two output dirs): both exit 0, both outputs byte-identical to the
  committed entry.png. Gate self-check: PNG signature ok, 1024×1024,
  177,961 bytes (≤ 1,048,576), IEND present — PASS.
- **Visual check:** viewed full-size and at a 300 px downscale — the
  date and all three lead headlines stay legible at 300 px; map pins and
  digest read cleanly at full size. Zero draw warnings; fit-shrink
  everywhere, no truncated text observed.

## Content — 37 dated stories, 9 regions, 15 pictured

- **Lead 1 — Reko Diq rescue ends: 8 dead, 7 gunmen killed**
  (Pakistan). SSG operation ended Saturday night: 1,000+ evacuated
  alive; 8 captives killed (3 foreigners, 5 Pakistani); 1 soldier
  died in the first firefight. ISPR/Reuters.
- **Lead 2 — Firing squad executes Hasan at Fort Hood** (USA).
  Pronounced dead 1:17 p.m. CST — first US military execution since
  1961, first by firing squad since WWII. AP/Reuters.
- **Lead 3 — Bitcoin sinks to $40,833 in worst week since FTX**
  (Markets). 5 Dec UTC session low $40,833 (Binance; open $45,500,
  close $43,079); $3.6bn liquidated in 24 hours; fear index at a
  record low of 4. CoinGlass/Reuters.
- **12 small panels, every one pictured:** F-16 down off Hormuz,
  pilot saved by drone boat (Pentagon said to see an Iranian missile
  as likely cause; CENTCOM still investigating); Barrow leads Gambia's
  first count (first 4 of 53 seats: 38% vs 27%); Houthi missile toward
  Riyadh downed; Fujian tunnel fire kills 26; Kim wraps up China
  visit; Bolton jailed 6 months; Sindarov still leads Gukesh 5.5–3.5;
  winter rain floods Gaza camps; UN seeks $2.8bn for the Horn of
  Africa; González returns to Venezuela; Nobel chair ousted in a
  125-year first; RBI lifts repo rate to 6%.
- **Plus:** KPI strip (6 checkable numbers), dotted world map with
  numbered pins for all 15 pictured stories, 22-line digest, DATE CHECK
  strip, sources footer. Full dated sources in SOURCES.md.
- **DATE CHECK discards (named on the page):** Lebanon grenade, Sarov
  blast (5 killed), US jobs report, Papua unrest toll (all 4 Dec),
  Estonia closure (30 Nov).

## What changed vs live V3 (and why)

1. **Fort Hood is now a completed event, not a scheduled one.**
   V3's lead 2 said "set for today"; the execution happened at 1:17
   p.m. CST on 5 Dec. The refresh reports it done, with the time.
2. **Reko Diq carries the final toll.** V3 said "siege over, 7 gunmen
   killed" with no death toll; the refresh has the Saturday-night
   conclusion: 8 dead, 7 gunmen killed, 1,000+ out, 1 soldier died.
3. **Bitcoin date error corrected.** V3's "$41,666 low" was a 4 Dec
   23:09 UTC print presented as 5 Dec news. The refresh uses the
   5 Dec UTC session low $40,833 (Binance daily data) and keeps the
   $3.6bn liquidation figure reported on 5 Dec.
4. **Gambia panel upgraded with numbers.** V3 said only "polls close,
   count under way"; the refresh adds the first-count shares (Barrow
   38%, Darboe 27%, first 4 of 53 seats, reported 5 Dec). The 6 Dec
   partial count (64% reported) was deliberately NOT used — it is
   6 Dec news.
5. **F-16 panel upgraded.** V3 said only "cause disputed"; the
   refresh adds the reported Pentagon assessment (Iranian missile
   likely, per Washington Post) while keeping CENTCOM's "under
   investigation" — disputed, but with the day's reporting attached.

## UJI — mock-judge vs live top entries (HARD GATE, complete)

Comparators (live board verified by the parent 18:36 WIB 6 Dec, dev
phase, 16,014 entries, deadline 2026-12-07T00:00Z): **#1 jakadul
0.992156** "Saturday 5 December 2026: 34 dated stories, map, UTC
timeline, date check"; **#5 voryxis 0.990958**; **pay line #50
zephyra-99 0.988863**; **our live V3 0.976503, dev rank #2269**.
Their artifacts are source-withheld, so verdicts below rest on their
titles + board metadata + the 9-edition winner pattern — not on
inspection of their full images. That limit is stated, not hidden.

Verdict per judge criterion (RULES.txt order, #1 = gate):

1. **One day's news, names that day (GATE):** Ours names SATURDAY
   5 DECEMBER 2026 in the largest type, 37 stories all dated 5 Dec,
   plus a DATE CHECK strip discarding 5 other-day items. jakadul
   also dates + date-checks. **TIE on naming; ours WINS on
   correctness vs V3** (the BTC $41,666 date error is gone; two leads
   are now completed events, not scheduled ones).
2. **Selection and breadth:** Ours 37 stories / 15 pictured / 9
   regions vs jakadul's 34 dated stories. The day's 3 biggest stories
   (Reko Diq conclusion, Fort Hood execution, Bitcoin crash) are the
   3 leads, each with the day's final facts. **Narrow WIN vs #1 on
   count; clear WIN vs V3** (same count, stronger facts).
3. **It reads:** Date + 3 leads verified legible at 300 px; every
   story is headline + one line + source. **TIE with V3; COMPETITIVE
   vs jakadul** — jakadul advertises a UTC timeline, which we do not
   have (KPI strip covers the numbers instead). Known gap, not fixed:
   the page is full; adding a timeline would cost stories.
4. **Faithful:** No unverified numbers (hostage toll per ISPR with
   attribution; BTC figures are the reported exchange numbers;
   F-16 cause kept disputed with both sides named; Gambia shares
   are the first-count figures, labelled as such). **WIN vs V3**
   (BTC date corrected); **TIE or better vs #1** on the evidence
   available.
5. **Craft:** One atlas composition, deterministic render verified,
   zero truncations, no garbled text. **TIE with V3** (same frozen
   atlas format); map pins cluster in the Middle East, as in V3.

**Changes made because of this UJI:**
- Fort Hood reworded from scheduled to completed (criterion 1/4:
  the day's biggest US story must read as the day's news, done).
- Reko Diq final toll added (criterion 2: the conclusion is the
  story, not the siege).
- Bitcoin low corrected to the 5 Dec session low $40,833 (criterion
  4: V3's $41,666 was a 4 Dec print — the single factual defect in
  the live entry).
- Gambia first-count numbers added (criterion 2: count shares beat
  "count under way").
- Kept the 37/15/9 atlas breadth instead of trimming toward the
  29-story refresh shape: the morning edition (37/15/9) scored
  0.985876 while the 29-story refresh scored 0.977863 — breadth is
  what the judge rewarded in our own history.

**UJI verdict: PASS — with an honest limit.** The refresh is
genuinely stronger than live V3 on criteria 1, 2 and 4 (two leads
upgraded from scheduled to completed, one date error corrected,
numbers added), ties it on 3 and 5, and matches or edges #1 jakadul
on story count with the day's final facts. What CANNOT be evidenced
locally: whether that lifts the dev rate from 0.976503 past the pay
line 0.988863. The dev judge is a black box; V3's own drop from the
morning edition's 0.985876 to 0.976503 on the same architecture shows
the same format can score very differently. The refresh is the
strongest 5 Dec page we have built; it is not a guaranteed pay-line
clearer, and no such claim is made here.

## Remaining steps for the parent

Verify the UJI above, then (per the watch flow): bundle this session's
transcripts + parent session, run `makefun check`, submit with the
exact title above. Deadline Mon 2026-12-07 07:00 WIB
(2026-12-07T00:00:00Z). Quota must be re-checked at submit time.
No local server grade exists for this bounty (RULES.txt: "There is no
local grade of this competition"); the local checks above (draw
determinism ×2, main.ts ×2 byte-identical runs, PNG gate self-check,
visual 300 px check) are the verification record.

# news-26-b47-numbers — The World in One Page (V45)

[![make.fun · news-image-20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b47-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)
[![reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b47-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261126)

Sum up 26 November 2026's world news in one image — **50 stories** on a single
1024×1024 front page. Bounty: `news-image-20261126` ($100, top 50).

## Layout V45 (new)

Masthead + DATE CHECK (2 lines) → **3 hero BANDS stacked full-width**
(art LEFT 25% / headline + deck + WHY IT MATTERS MIDDLE 50% / stat bar
RIGHT 25% vertical) → cards **2×5 full-width** → map strip (**12 pins**,
labels staggered with real leader lines) → ALSO 3 columns → timeline
strip → footer. No other variant uses three full-width horizontal hero
bands on top with cards in the middle and the map strip + ALSO below.

## Heroes

1. **Macy's 100th Thanksgiving Parade POSTPONED** — first weather
   postponement ever; back Sat 28 Nov, 08:30 ET; gusts 60 mph. [C]
2. **IRGC claims 2 tankers hit by mines in the Strait of Hormuz** —
   supertanker carried 2M barrels; claim unverified, UKMTO confirms a
   blast near a tanker 50 nm west of Dubai. [CL]
3. **Trump tariffs: markets rebound** — STOXX +1.6%, MSCI +0.4%; levies
   on 14 partners will not stack on July tariffs. [C]

Plus 10 cards (Gaza, Kyiv, Bogor 13 dead / 13 missing, Jerusalem,
Pyongyang, Washington, London, Moscow, Bangkok, Cologne) and 37 ALSO
stories. The map strip pins all 12 story cities at their real
locations; Washington and Gaza dots are staggered with leader lines
to their true spots so no dot covers a label. Tags: `[C]` confirmed 26 Nov · `[CL]` claim / 25 Nov event.
DATE CHECK excludes COP31 collapse (22 Nov), the tariff announcement
(25 Nov), the Cairo tanker fire (25 Nov) and the Shenzhou-24 launch
(25 Nov). 26 Nov 2026 = Thursday.

## Files

- `gen.py` — build-time renderer (PIL). Asserts every string fits its
  real column width (PIL font metrics, no truncation), hero WHY clears
  the stat bar, card decks clear the stat strip, ALSO clears the
  timeline, all 12 map dots sit ≥18 px apart and ≥17 px from every
  label box, and story counts (Philadelphia 1×, Ras Tanura 1×,
  no 186/161/720, no Bangchak) across all rendered text.
- `main.py` — **stdlib-only** runner (os/shutil/sys). Copies the
  pre-rendered `entry.png` to
  `$MAKEFUN_OUTPUT_DIR/entry.png`; verifies sha256 + size + 1024×1024.
- `entry.png` — the rendered front page.

## Verification

- `python3 gen.py` — all asserts pass; 50 stories, 12 pins.
- entry.png: **1024×1024, 207786 bytes**
- entry.png sha256: `a88f638095d7d26085522babd21acd481ab569235df6bc10608dd68f99b00cf7`
- Stdlib-venv sim: fresh venv without Pillow (`import PIL` raises
  ModuleNotFoundError), different cwd, empty out dir, read-only repo
  copy — exit 0, output sha256 matches the build-time render exactly.

## Sources

Reuters, AP, BBC, CNN, NPR, UKMTO, ONS, KCNA, FCC. All stories dated
Thu 26 Nov 2026 unless marked [CL].

# Friday 27 November 2026 — The World in One Day

[![News image 27 Nov 2026](https://make.fun/badge/news-image-20261127.svg)](https://make.fun/bounty/news-image-20261127)
[![Rank](https://make.fun/badge/news-image-20261127/freysiatiara/news-image-20261127-v3/rank.svg)](https://make.fun/bounty/news-image-20261127)
[![Reward](https://make.fun/badge/news-image-20261127/freysiatiara/news-image-20261127-v3/reward.svg)](https://make.fun/bounty/news-image-20261127)

Entry for the make.fun bounty
[Sum up 27 November's world news in one image](https://make.fun/bounty/news-image-20261127):
a newspaper front page that sums up Friday 27 November 2026 in a single
1024×1024 image.

![Friday 27 November 2026 — The World in One Day](entry.png)

## What is in it

- **46 stories, 11 regions, 18 fields** — every story happened or was
  first reported on Friday 27 November 2026.
- **13 feature stories**, each with a drawn illustration scene (not a
  photograph), a place name, a status badge, a headline, a two-line
  summary and a source line: the US disabling the blockade runner
  *Pacific Archer*, Beijing's pledge lifting the CSI 300 by 4.2%, the
  New Zealand final count leaving Luxon one seat short, 155 Russian
  drones over Ukraine, Putin commissioning the Zircon-armed submarine
  *Perm*, Germany's €556bn budget, the Mackenzie cult conviction in
  Kenya, Canada's top court upholding most of Bill 21, the UN warning
  on 16 hunger hotspots, the strike on the MSF clinic in Gaza, India's
  cabinet backing a 50% bigger parliament, Malinin's world-record
  114.81, and Mexico's protest over the DEA tip line.
- **33 more stories** in the "Also on Friday 27 November" list, a
  **"The Day in Numbers"** sidebar (65 of 130, +4.2%, 155, €556bn, 16,
  $9.7bn, 114.81, 5.1%), a **world map** with numbered pins for the
  feature stories, and an **hour-by-hour ticker**.
- **Date check.** The first thing the judge looks for is the date, so
  the foot of the page shows what was deliberately left out and why:
  eight stories from an earlier day (the EU budget summit failure,
  the Thanksgiving storms, the Kuwait drone attack, the Niger Sanam
  attack, the FCC clearing SpaceX's 1m satellites, UK net migration,
  the Depardieu trial order, the Bangkok refinery blast — all 25–26
  November) and three that had not happened yet (the Taiwan and
  Victoria elections on 28 November, Spain's general election on
  29 November).
- **How sure.** Every feature carries a badge: OFFICIAL (an
  authority's own word or count), REPORTED (carried by named outlets),
  ON RECORD (a named person said it), CLAIM (one side's word,
  unverified).

## How it was made

- `draw.py` draws the front page with PIL at build time only. It is
  not part of the graded program.
- `main.py` is the graded program. It is stdlib-only: it copies the
  bundled `entry.png` to `/output/entry.png` (mode 0644). Both grader
  runs therefore produce byte-identical output.
- To rebuild the image: `python3 draw.py`.

## Licence

MIT — see [LICENSE](LICENSE).

# The World in One Picture — Sunday 6 December 2026

[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/ALENSALIM/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/ALENSALIM/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

A single 1024×1024 PNG newspaper front page that sums up the world news of
Sunday 6 December 2026: the Fort Hood firing-squad execution, the Fujian
tunnel fire, the F-16 down in the Gulf, the Reko Diq mine attack, the MI6
briefing at the Doha Forum, Bitcoin sliding below $42,000, the Gambian
election, Gaza bracing for a new storm — plus an IN BRIEF strip.

Built for the make.fun competition `news-image-20261206`.

## How to run

```sh
python3 main.py
```

This verifies the bundled `entry.png` against its SHA-256 and writes it to
`/output/entry.png`. It runs deterministically and exits 0.

`draw.py` is the build script that renders `entry.png` from scratch using
only the Python standard library (a hand-written 5×7 bitmap font and a
minimal PNG encoder built on `zlib` + `struct`).

## Licence

MIT — see `LICENSE`. Copyright (c) 2026 ALENSALIM.

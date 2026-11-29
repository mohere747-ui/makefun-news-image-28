[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/mohere747-ui/makefun-news-image-28/rank.svg)](https://make.fun/bounty/news-image-20261128/leaderboard)
[![reward](https://make.fun/badge/news-image-20261128/mohere747-ui/makefun-news-image-28/reward.svg)](https://make.fun/bounty/news-image-20261128)

# The World in One Day — Saturday 28 November 2026

A hand-drawn editorial news page summing up the day's 38 first-reported
stories across 11 regions and 19 fields. `render.py` draws a 1600x1200
canvas with Pillow, uniformly scales it to 1024x768, and mounts that band
centred on a 1024x1024 cream square as `entry.png`. No network, no
downloaded art, no randomness: every illustration and icon is drawn in code.

## Run

```sh
python3 render.py
```

Requires Python 3 with Pillow and the DejaVu fonts. The script verifies text
placement and prints either `VERIFY: OK` or a list of collisions/failures,
then writes `entry.png` next to itself (under 1 MiB).

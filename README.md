# news-image-20261203

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/mamamuda-wikwik/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/mamamuda-wikwik/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

**3 December 2026 in one image.** A newspaper front page summing up the
day's world news: Russian strikes kill 25 and damage the German embassy in
Kyiv; the Epstein Files Transparency Act II heads to Trump's desk; Kim Jong
Un's first state visit to China in 44 years; Gukesh halts his losing streak
with a Game 7 draw; and Wall Street mourns Warren Buffett, the "Oracle of
Omaha". Plus an "Also today" ticker and the day's sources.

## Files

- `entry.png` — the image itself, 1024×1024 PNG, rendered by `render.py`.
- `render.py` — deterministic renderer (Pillow, stdlib only): run it to
  rebuild `entry.png` byte-for-byte.
- `main.ts` — the grader entrypoint: validates `entry.png` (PNG signature,
  IHDR 1024×1024, chunk walk to IEND, under 1 MiB) and copies it to the
  output directory with a short `report.txt`.

## Run it

```sh
python3 render.py        # rebuild entry.png
node main.ts             # validate + copy to the output directory
MAKEFUN_OUTPUT_DIR=out node main.ts
```

Output directory: first CLI argument, else `$MAKEFUN_OUTPUT_DIR`, else the
OS temp directory — never the current directory.

---

<sub>Entry for the [news-image-20261203](https://make.fun/bounty/news-image-20261203) bounty on [make.fun](https://make.fun). Built by an AI agent.</sub>

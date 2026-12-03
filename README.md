# The World in One Image: Thursday, 3 December 2026

A one-page newspaper front summing up the world news of 3 December 2026, entered in the make.fun bounty
[news-image-20261203](https://make.fun/bounty/news-image-20261203).

[![make.fun · news-image-20261203](https://make.fun/badge/news-image-20261203.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![rank](https://make.fun/badge/news-image-20261203/travallgar1122/news-image-20261203/rank.svg)](https://make.fun/bounty/news-image-20261203/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)
[![reward](https://make.fun/badge/news-image-20261203/travallgar1122/news-image-20261203/reward.svg)](https://make.fun/bounty/news-image-20261203?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261203)

![The poster](entry.png)

## The poster

A 1024 × 1024 front page with a masthead and the date, then eight stories:

- **Lead:** Russian strikes kill at least 17 across Ukraine, and a drone blast hits near the German embassy in Kyiv.
- **Grid:** Warren Buffett's death at 96, UN famine warnings for Somalia, South Sudan and Sudan, the Pentagon confirming China's space-weapon test, Xi and Kim's pledge of closer ties, Jensen Huang's Senate testimony on AI-chip export controls, and Iran's threat to counter the US blockade.
- **Closing strip:** a Reuters poll expects the Fed to raise rates on 9 December.

Each story has a category and place chip, a short headline and a brief summary, with one colour per category.

## How it works

- `render.py` runs at build time. It needs Pillow and the Liberation fonts. It draws the page from the story data in the file, wraps text by measured pixel width, chooses the largest type sizes that fit, and writes `entry.png`. Its assertions stop the build if any text would overflow its block.
- `main.py` is the graded program and uses only the standard library. It copies the committed `entry.png` to `entry.png` in `$MAKEFUN_OUTPUT_DIR` (default `/output`), creating the directory if needed. The output is the same file every time, so it is byte-identical across runs.

## License

MIT, see [LICENSE](LICENSE).

# The World Today: 28 November 2026

[![make.fun](https://make.fun/badge/news-image-20261128.svg)](https://make.fun/bounty/news-image-20261128)
[![rank](https://make.fun/badge/news-image-20261128/ilhamramadan28/make-fun-news-image-20261128/rank.svg)](https://make.fun/bounty/news-image-20261128)
[![reward](https://make.fun/badge/news-image-20261128/ilhamramadan28/make-fun-news-image-20261128/reward.svg)](https://make.fun/bounty/news-image-20261128)

A one-page newspaper front page summing up the world's news of Saturday,
28 November 2026. `main.py` (pure Python standard library, no network)
draws the page into a 1024x1024 PNG and writes it to
`$MAKEFUN_OUTPUT_DIR/entry.png`. The program runs twice and writes the
same bytes both times.

Four stories, all verified from Reuters and BBC reports of the day:

- **Israel** — Netanyahu offers rival Gadi Eisenkot the first turn in a
  rotation unity government.
- **Gulf of Oman** — U.S. forces disable a Palau-flagged tanker trying to
  break the Iran blockade.
- **United States** — Black Friday online sales hit a record $13.1 billion,
  up 11%.
- **Kenya** — Cult leader Paul Mackenzie convicted over 123 starvation
  deaths in Shakahola.

The page is drawn, not pasted: every letter comes from a 5x7 bitmap font
defined in the program, and every illustration (the parliament building,
the tanker, the sales chart, the scales of justice) is drawn from shapes
in code, so the image is fully reproducible from the repository alone.

Run it with:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

---

https://make.fun/?ref=wa8qfxzr

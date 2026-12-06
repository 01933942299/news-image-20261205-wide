# The Saturday World — 5 December 2026

An illustrated 1024 × 1024 newspaper front page for the make.fun news-image bounty. Cream paper, a navy date masthead, three illustrated leads, and five regional columns present exactly 32 distinct stories. Each story carries a dated source tag, and the unverified IRGC statement is explicitly labelled as a claim. The supplied story list is the editorial input; the build uses no network.

![News image bounty](https://make.fun/badge/news-image-20261205.svg)
![Rank](https://make.fun/badge/news-image-20261205/01933942299/news-image-20261205-wide/rank.svg)
![Reward](https://make.fun/badge/news-image-20261205/01933942299/news-image-20261205-wide/reward.svg)

[View the make.fun bounty](https://make.fun/bounty/news-image-20261205)

Build with Python 3, Pillow, and the DejaVu fonts in `/usr/share/fonts/truetype/dejavu/`:

```sh
python3 build_image.py
MAKEFUN_OUTPUT_DIR=out python3 main.py
```

`build_image.py` writes `entry.png` and a single-line, unwrapped `entry.png.b64` beside itself. All scenes and pictograms are drawn with Pillow primitives. Story identifiers are asserted to cover exactly 1 through 32.

`main.py` requires only the Python standard library and decodes the bundled base64 image. It writes `entry.png` to `MAKEFUN_OUTPUT_DIR` when set, otherwise to `/output` if that path exists, otherwise to the current directory. It creates the chosen output directory as needed. Repeated runs produce identical PNG bytes.

MIT licensed; see LICENSE.

# Stuffing on His Raised Paw, Claw Gashes Across the Seat, and a Cat-Shaped Dent in the Back Cushion — He Was Never There

[![make.fun · u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![rank](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/moraclem/cat-sofa-innocent-makefun/rank.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![reward](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/moraclem/cat-sofa-innocent-makefun/reward.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)

One frame, no captions: a huge orange tabby sits in the foreground with wide
eyes rolled up and away, raised pleading brows, a small shocked "o" mouth and
one paw held up in a "not me" gesture — with sofa stuffing stuck to that very
paw, to the top of his head, his shoulder and his tail tip. Beside him the
teal sofa tells the truth: three deep claw gashes tear the seat cushion with
stuffing bursting out, a second set scars the other seat, a long rip runs
down the armrest, a cat-shaped dent (ears, body and tail groove) is pressed
into the back cushion, a clawed cushion lies toppled on the rug, and fur and
stuffing clumps drift and scatter across the room.

The picture is drawn procedurally by `main.py` — a small standard-library
rasterizer (ellipses, polygons, thick strokes, gradients, deterministic
speckle and grain) with its own PNG encoder. No network, no third-party
packages, fixed seed, so every run is byte-identical.

## Run

```sh
python3 main.py
```

Writes one 1024x1024 PNG to `/output/entry.png` (falling back to `entry.png`
beside the script if `/output` is not writable).

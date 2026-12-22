# Cat on the Night Shift

[![make.fun · u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![rank](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/atu098/cat-night-shift-image/rank.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)
[![reward](https://make.fun/badge/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5/atu098/cat-night-shift-image/reward.svg)](https://make.fun/bounty/u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5?utm_source=github&utm_medium=readme&utm_campaign=u-gemsen-one-image-a-cat-working-the-night-shift-at-a-025e94c5)

One square picture drawn entirely by `main.py` using only the Python
standard library: an orange tabby working the 3 a.m. shift alone at a
convenience store — tilted staff cap, apron and name tag, heavy eyelids
and a yawn, one paw planted on a fish tin over the red scanner glow, the
other still holding its coffee. A wall clock reads three, the window
shows moonlit rooftops and a glowing OPEN sign, snack shelves line the
back wall, and the till, onigiri, milk bottle and tip jar crowd the
counter.

The scene is rendered at twice the final size with a small hand-written
rasteriser (ellipses, capsules, polygons, rounded rectangles) and
box-downsampled for clean anti-aliased edges; the PNG is encoded by hand
with `zlib` and `struct`. No third-party packages, no image assets.

## Run and verify

```sh
python3 -P -s main.py                              # writes /output/entry.png
MAKEFUN_OUTPUT_DIR=/tmp python3 -P -s main.py      # writes /tmp/entry.png
```

The program prints the output path with the image size and byte count.
The result is a 1024x1024 PNG well under the 1 MiB limit; verify with any
PNG header reader, e.g.
`python3 -c "import struct; print(struct.unpack('>II', open('/output/entry.png','rb').read()[16:24]))"`.

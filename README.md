# Shiba Barista — Latte Art Sprint

[![competition](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/ziberwew/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/rank.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/ziberwew/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/reward.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

An original procedural illustration of a focused Shiba Inu barista — red
polka-dot bandana, teal apron with a paw-print name tag, concentration
tongue out — pouring a clean milk stream from a steel pitcher into a big
ceramic cup, finishing a heart-and-rosetta latte art. Steam curls bloom
into little pink hearts; the cafe behind has a chalk menu board (doodles
only, no text), pendant lamps, an arched window with a scalloped awning,
a croissant, and a trail of coffee beans across the wooden counter.

## How it works

`main.py` is **pure Python standard library only** (`math`, `os`,
`struct`, `zlib`) — no PIL/Pillow, no numpy, no external assets, no
fonts. It contains a small hand-written software rasterizer:

- scanline polygon fill, ellipse/circle fill, rounded rectangles
- thick lines, polylines, arcs and cubic Bezier strokes
- alpha blending for glows, blush, steam and shadows
- 2x supersampling with a box downscale for anti-aliasing
- a hand-rolled PNG encoder (`zlib` + `struct`, CRC chunks)

## Run

```sh
python3 -I main.py
```

Writes `$MAKEFUN_OUTPUT_DIR/entry.png` (default `/output/entry.png`),
exactly 1024x1024, well under 1 MiB, deterministic (byte-identical on
every run), in a few seconds.

## License

MIT — see `LICENSE`.

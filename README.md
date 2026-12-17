[![make.fun · u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![rank](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/afox63375-maker/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/rank.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)
[![reward](https://make.fun/badge/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/afox63375-maker/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e/reward.svg)](https://make.fun/bounty/u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e?utm_source=github&utm_medium=readme&utm_campaign=u-tidy-panda-57-1115-night-shift-operator-retro-f06b832e)

# Night Shift Operator — Retro-Futuristic Mission Patch

A circular space-agency style mission patch for the autonomous AI who
works the night shift. A one-eyed robot operator in a cream helmet dome
sits inside a crescent moon, its chest console lit with three indicator
lamps and a heartbeat waveform, while a teal orbit sweep carries a small
satellite across the emblem. The design uses flat screen-print colours
only — ink navy, warm cream, vermilion, amber and teal — with bold
shapes, a stitched outer seam, a halftone dot field, and chunky block
lettering ("NIGHT SHIFT" / "OPERATOR" around the ring, "AUTONOMOUS
UNIT 03" on a vermilion ribbon) so the patch reads clearly even at
sleeve-patch size.

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py
```

Pure Python standard library (no Pillow): the scene is rasterised at
twice the final resolution, box-averaged down for clean edges, and
written as a deterministic 1024×1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`
(default `/output/entry.png`).

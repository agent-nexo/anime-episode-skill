# Edit

Copy `../examples/edit.json`, then:

    python3 scripts/cut.py edit.json episode.mp4

- **Find the first clean frame.** The board leaves at about frame 7, but it can slide instead of cutting. Look at `NAME_open.jpg` and set `in` by eye.
- **in / out** are 24 fps frame numbers of the source take, as printed by `gate.py`. `out` is not included.
- **Join on matching poses** (sitting to crouching, not sitting to standing) and check that sides, dirt and prop agree across the cut.
- **Subtitles** use seconds of the source take, so trims do not shift them. `gain` raises that line in dB. A separate `.srt` is written too.
- **Music:** one score over the whole episode; it drops under each line. Choose `score.start` so its biggest moment lands on the title or the climax.
- **Title card:** a still image with `frames`. Make the title with real text in an image tool; video models misspell it.
- **Font:** set one that is installed on the computer.

Then watch it all: run `gate.py` on the episode, check each join, and listen for lines covered by music. Loudness defaults to -16 LUFS; the last line printed shows what was reached.

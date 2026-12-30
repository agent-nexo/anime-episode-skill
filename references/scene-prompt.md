# Scene prompt

One scene = one take of 7-18 s with 3-8 shots. Allow about one action per 2 seconds. A complete, tested example is in `../examples/scene-prompt.txt`.

Write the blocks in this order:

1. **Board line:** "@image_1 is a design board, not a scene. Show it only for the first instant, then hard cut at 0.3 seconds straight into shot 1. Never return to the board." Then say what each panel is.
2. **SOUND:** ambience and effects. "No music."
3. **PREMISE:** length, goal, obstacle, turn.
4. **CHARACTERS:** name, look, state from the ledger, voice.
5. **EDITING:** "exactly N shots joined by hard cuts", who is left, who is right, who else is there.
6. **LOOK:** one fixed paragraph, identical in every scene.
7. **SHOTS:** number, time range, framing, camera, action, and what the others do. Shot 1 starts at 0.3 s; times are continuous.
8. **TALK:** language, who speaks, in which shot, the exact words. "In every other shot all mouths stay closed. No subtitles, no text on screen."

Run it:

    python3 scripts/generate.py kling takes/A1.mp4 prompt=@prompts/A1.txt \
      start_image=file:boards/A.jpg duration=15 resolution=480p

Add `--provider treg` or `--provider kie` to use another provider (`providers.md`). It shows the request and the estimate. Add `--yes` only inside the budget the user approved.

## Wording that avoided a failure

- Little camera direction plus "poses hold still" froze half the frames. Ask for a moving camera and constant wind.
- "Points" gave a fist. Write "points with one straight index finger".
- End on an action still moving, or the take ends in a dead hold.
- A small prop disappears: name it again in every shot where it is visible.
- An object over the mouth hides the line. Give each line its own clear close-up.
- "Sits down" in a waist-up shot made the character sink into the floor. When feet are out of frame, give only actions of head, hands and shoulders.
- A person crossing in front of an animal or another person can merge with it. Give each one a free side of the frame.
- "His hand goes toward the key" gets completed anyway. If he must not touch it, write "does not touch the key".

## Slang inside another language

Characters can speak Japanese and drop a word in Spanish or another language. Shouted words worked when spelled phonetically in katakana (「エル・グウェーソ！」 for "¡El güezo!"); a slower line worked in normal Spanish spelling. Say which language the line is in, then check it with `scripts/lines.py`. If it is wrong, regenerate the shot: a new voice over a closed mouth looks worse.

# Quality gate

    uv run scripts/gate.py takes/A1.mp4
    uv run scripts/lines.py takes/A1.mp4 ja

Open all three sheets that `gate.py` writes and compare them with the board. For fast action, extract more frames. Detected cuts are approximate: flashes can count as cuts and soft cuts can be missed.

## Reject the take if
- A face, hairstyle, skin tone or costume does not match the board.
- Dirt, wounds or a held item disagree with the ledger.
- The prop's size against the hand is clearly wrong.
- A side character is frozen, floats, slides or walks in place.
- Hands merge, limbs appear or vanish, or the wrong person speaks.
- An action happens twice, or two people swap sides without a shot that shows it.
- The style moves toward 3D or western comic.

## Rhythm
Use the numbers to compare, not as proof of quality. For an episode with action: median shot 1.5-2.5 s and motion p90 about 9 or more. Our rejected first cut had 4.4 s and 5.3. A quiet scene may be lower.

## Fix, cheapest first
1. Trim before the flaw.
2. Cover it with a clean shot of the same moment from another take.
3. Generate only the missing shot (3-6 s) with the same board.
4. Regenerate the scene with one change to the prompt.
5. Fix the board, if the same error appears in two takes.

Make one take, check it, fix the prompt, then make the second. Keep a list: scene, take, cost, what failed. Never overwrite a take.

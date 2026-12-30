---
name: anime-episode
description: "Make an original anime episode, trailer or hook (15 s to 5 min) with AI video: consistent characters and props, voices, subtitles and a finished cut. Trigger on: 'haz un anime', 'episodio de anime', 'escena de anime', 'anime sobre…', 'make an anime', 'anime episode', 'anime trailer', or when an AI anime has faces, props or clothes that change between shots."
---

# Anime episode

Outcome: an episode where every character and prop looks the same in every shot, side characters act, and the cut has anime rhythm instead of slow drifting stills.

Work in the user's language. The film lives in its own project folder (`boards/`, `prompts/`, `takes/`, `edit.json`), not inside this skill. Script paths below are relative to this skill's folder.

Tested on one 2.5 minute episode (11 scenes, 480p, Kling 4.5). Not tested at 1080p. Say so when it matters.

## The rule that matters most

Do not draw one still per shot and animate each still alone: the model re-invents the face, dirt, hair and prop size every time. Generate a **whole scene as one take with several timed shots**, starting from one **design board** that holds the approved characters, prop and place.

## Before you start

- `ffmpeg` and `uv` installed.
- A way to generate images and video. Default: a Replicate token in `REPLICATE_API_TOKEN` and `scripts/generate.py`. If the user already has another provider or connected tool for Kling, use that. Never ask the user to paste the token in the chat; they set it in their terminal.
- Music the user has the right to use. The score is added in the edit, not generated in each scene.

## Workflow

1. **Brief.** One line: who wants what, what stops them, what turns. Agree length, format, voice language and subtitles. If there is a reference video, watch it frame by frame and run `scripts/gate.py` on it. Take rhythm and mood from it, never its characters or footage.
2. **Bible and state ledger.** Fill `references/bible-template.md` before drawing. Dirt, wounds, clothes and held items change only through something seen on screen.
3. **Boards.** One per setting. Read `references/boards.md`. Show them and wait for approval before any video.
4. **Price and yes.** Quote images, drafts and retakes with today's prices from the provider's page. Budget 2 takes per scene. Generate nothing paid until the user agrees to a limit, then stay inside it.
5. **Hardest scene first**, 10-15 s at 480p: two characters, the prop, one spoken line. If it fails, change the method, not only the wording. Show it before making the rest.
6. **All scenes at 480p.** Write prompts with `references/scene-prompt.md`. Run several at the same time; one can take much longer than the others.
7. **Gate on every take.** Read `references/quality-gate.md`. Look at the sheets, listen to the lines, note what fails.
8. **Edit.** Read `references/edit.md`, write `edit.json`, build with `scripts/cut.py`.
9. **Review the whole cut** shot by shot and fix what fails before showing it.
10. **High resolution only after the user approves the draft.** It is a new take, not an upscale: it will differ, so run the gate again.

## Direction

- **Rhythm.** Median shot about 1.5-2 s. Long shots on purpose, not by default.
- **Pose, hold, burst.** Settle into a clear pose while hair and cloth move, then one fast action. Slow drift on everything is the main sign of AI video.
- **Give important moments time.** A door, a reveal or a discovery needs setup, action and reaction. Do not rush it with a transition effect; join scenes with hard cuts on action.
- **Everyone acts.** Each side character has an action or a reaction. Pursuers pursue; nobody stands waiting for the next line.
- **Screen sides.** Fix who is left and who is right. Opponents stay on opposite sides unless a shot shows them crossing.
- **Props.** State the real size against the body ("key as long as his hand"). One prop action happens once: one insert, one turn, then the result.
- **Same place, same damage.** A crater, wound or broken door seen in two shots must be the same one. Reuse the approved take instead of describing it again.
- **Look.** Thin clean ink lines, flat two-tone shading, muted colors, painted backgrounds. Reject western-comic or 3D-looking boards: the video copies them. Never name a living artist or a studio.

## Done means

- The gate passes on every scene and the whole cut was viewed.
- Remaining flaws are listed with their timestamps, and money spent is compared with the agreed limit.
- You say what you cannot judge: accent and acting need a person's ear.
- Nothing is posted without the user's approval.

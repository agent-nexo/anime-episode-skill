# Providers and prices

`scripts/generate.py` runs the same method on three providers. The model is the same (Kling 4.5); price, sign-up and a few features change. Prices are in US dollars, read from each provider on **30 December 2026**. Check the current price before quoting it.

## Which one

| Situation | Use | Why |
|---|---|---|
| No account yet, or wants the lowest total | **treg** | same video price as Replicate, cheapest boards |
| Already has a Replicate account | **Replicate** | nothing new to set up; also runs any other Replicate model |
| Wants to approve a draft and get *that* take in 1080p | **Kie** | the only one of the three set up here with draft to 1080p; costs more per second |

If the user already has one, use it. Do not make them open a second account to save cents.

## Video: Kling 4.5

| Provider | 480p per second | 1080p per second | 15 s draft | 15 s final | 1 min draft | 1 min final |
|---|---|---|---|---|---|---|
| [Replicate](https://replicate.com/kwaivgi/kling-v4.5-preview) | $0.049 | $0.197 | $0.74 | $2.96 | $2.94 | $11.82 |
| [treg](https://treg.to) | $0.049 | $0.197 | $0.74 | $2.96 | $2.94 | $11.82 |
| [Kie](https://kie.ai/kling-4-5) | $0.059 | $0.221 | $0.89 | $3.32 | $3.54 | $13.26 |
| [fal](https://fal.ai/models/kling/v4.5-preview/image-to-video) (price only, not in the script) | $0.066 | $0.246 | $0.99 | $3.69 | $3.96 | $14.76 |

treg sends Kling to Replicate, so the result is the same service at the same price.

## Images: Nano Banana Pro, for the boards

| Provider | 1K or 2K | 4K |
|---|---|---|
| treg (through reAPI) | $0.03 | $0.034 |
| Kie | $0.09 | $0.12 |
| Replicate | $0.15 | $0.30 |

## A realistic total

One 15 s scene = 1 board (2K) + 2 drafts (480p) + 1 final (1080p):

| Provider | One scene | 1 minute (4 scenes) |
|---|---|---|
| treg | $4.46 | $17.82 |
| Replicate | $4.58 | $18.30 |
| Kie | $5.18 | $20.70 |

More retakes cost more. Character sheets are extra images.

## Differences that matter

| | Replicate | treg | Kie |
|---|---|---|---|
| Key variable | `REPLICATE_API_TOKEN` | `TREG_TOKEN` | `KIE_API_KEY` |
| Failed job | check the job's page | not charged | not charged |
| Draft to 1080p of the same take | no | no | yes, within 14 days |
| `aspect_ratio` with a start frame | accepted | accepted | not accepted; the board sets the shape |
| Reference images for one board | see the model page | up to 14 | up to 8 |
| Results stay online | download at once | images 7 days; video, download at once | 14 days |

The script downloads each result as soon as it is ready.

## Setup

The user puts the key in their own terminal. Never ask for it in the chat, and never write it in a project file.

**Replicate**: create a token at [replicate.com/account/api-tokens](https://replicate.com/account/api-tokens), add credit.

    export REPLICATE_API_TOKEN="..."

**treg**: create an account at [treg.to](https://treg.to/?ref=adamescarlos-q8wrk), copy the API key from [the dashboard](https://treg.to/app), add credit.

    export TREG_TOKEN="..."
    export TREG_ORG="your-team"   # only if treg answers "choose an org"

*That sign-up link is a referral: you get $5 when you add $10, and the author of this skill gets $5 too. Plain link: [treg.to](https://treg.to).*

If treg is already connected to Claude as an MCP server, Claude can call it directly instead of using the script: `replicate.video-gen.kling-4-5-preview` for video, `reapi.image-gen.gemini-3-pro-image` for boards. The local board needs a public URL first: `treg host boards/A.jpg`.

**Kie**: create a key at [kie.ai/api-key](https://kie.ai/api-key), add credits (1 credit = $0.005).

    export KIE_API_KEY="..."

Choose the default once, or add `--provider` to each command:

    export ANIME_PROVIDER=treg

## Commands

The input names are the same everywhere; the script renames them for each provider. Without `--yes` it only shows the request and the estimate.

Board:

    python3 scripts/generate.py nano-banana-pro boards/A.jpg --provider treg prompt=@prompts/board-A.txt \
      "image_input[]=file:sheets/hero.jpg" "image_input[]=file:sheets/street.jpg" aspect_ratio=21:9 resolution=2K output_format=jpg

Scene:

    python3 scripts/generate.py kling takes/A1.mp4 --provider treg prompt=@prompts/A1.txt \
      start_image=file:boards/A.jpg duration=15 resolution=480p

Kie, draft and then the same take in 1080p:

    python3 scripts/generate.py kling takes/A1.mp4 --provider kie prompt=@prompts/A1.txt \
      start_image=file:boards/A.jpg duration=15 draft=true
    python3 scripts/generate.py kling-final final/A1.mp4 --provider kie draft_task_id=@takes/A1.mp4.draft duration=15

A normal 480p take cannot be converted later: `draft=true` has to be there from the start. Both steps are paid. In `kling-final`, `duration` is only for the estimate.

## Privacy

Boards are uploaded to the chosen provider so the model can read them, and treg and Kie put them at a public link for a limited time. Do not upload private photos.

## What has been tested

- The example episode was made with Kling 4.5 through treg, at 480p.
- The script's requests for the three providers follow their documentation and pass a simulated server. They have not been run with real credit. Start with one short 480p clip.
- On Kie, `@image_1` in the prompt becomes "The start frame", because Kie documents that tag only for its multi-reference mode. Check that the cut away from the board still happens.
- Kie's draft to 1080p has not been tried.

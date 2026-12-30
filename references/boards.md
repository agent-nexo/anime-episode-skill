# Design boards

Kling accepts only a first and a last frame, so all references go in **one wide image** used as the first frame. The take shows it for a moment, then cuts to the scene; you trim that moment away. See `../docs/board.jpg`.

## What goes on it
- **Each character with a face or a line:** full body and a large three-quarter face. Side characters get the same care as the hero.
- **The prop in its owner's hand**, at its true size.
- **The empty place**, in the light of the scene.
- Flat grey background, thin white dividers, no text. 3-4 panels; more makes the faces too small.

## How to make it
1. Approve one **style frame** first: the hero in a real scene. Everything else copies its line and shading.
2. Make a clean sheet per character, prop and place, with the style frame as reference image.
3. Combine the sheets into the board for each setting: ask the image model to place them, or join them with an image tool, which cannot change the faces.

Example with Replicate (check the model page for current inputs and price):

    python3 scripts/generate.py google/nano-banana-pro boards/A.jpg prompt=@prompts/board-A.txt \
      "image_input[]=file:sheets/hero.jpg" "image_input[]=file:sheets/street.jpg" aspect_ratio=21:9 output_format=jpg

Kling keeps the board's shape: a 21:9 board gives a 21:9 video, a 9:16 board gives a vertical one.

## Check before showing
- Same face in every view, five fingers, no invented details.
- Every garment and object from the ledger is there. What is missing on the board is missing in the whole take.
- Eyes, halos and marks are the same on all boards. If eyes must not glow, say "normal human eyes".
- Characters side by side have the right relative height.

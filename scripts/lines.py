# /// script
# requires-python = ">=3.10"
# dependencies = ["faster-whisper"]
# ///
"""Hear what is really said.   uv run scripts/lines.py takes/A1.mp4 ja [start end]

Second argument: language code of the line (ja, es, en...). Check slang in its OWN language.
Transcription checks words, not accent or acting: a person has to listen for those.
Downloads a speech model the first time (about 500 MB). Runs on the CPU.
"""
import subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
if len(sys.argv) not in (3, 5): sys.exit(__doc__)
f, lang = sys.argv[1:3]; a, b = map(float, sys.argv[3:5]) if len(sys.argv) == 5 else (0, None)
cmd = ["ffmpeg", "-v", "error", "-ss", str(a), *(["-t", str(b - a)] if b else []), "-i", f, "-vn", "-ac", "1", "-ar", "16000", "-f", "f32le", "-"]
x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32)
for s in WhisperModel("small", device="cpu", compute_type="int8").transcribe(x, language=lang, beam_size=5)[0]:
    print(f"{a + s.start:6.2f} - {a + s.end:6.2f}  {s.text.strip()}   (confidence {np.exp(s.avg_logprob):.2f})")

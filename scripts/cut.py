#!/usr/bin/env python3
"""Build the episode from an edit list.   python3 scripts/cut.py edit.json episode.mp4

Joins the clips with hard cuts, burns the subtitles, lowers the music under the lines and sets the
loudness. Also writes episode.srt. Needs only ffmpeg. See examples/edit.json for every field.

in/out are 24 fps frame numbers of the source take (out is not included): use the numbers gate.py prints.
Subtitle times are seconds inside the SOURCE take, so moving or trimming a clip never shifts them.
"""
import json, os, re, subprocess, sys, tempfile

def run(a, cwd=None):
    r = subprocess.run(a, capture_output=True, text=True, cwd=cwd)
    if r.returncode: sys.exit("ffmpeg failed:\n" + r.stderr[-1500:])
    return r

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    e = json.load(open(sys.argv[1], encoding="utf-8")); out = os.path.abspath(sys.argv[2])
    root = os.path.dirname(os.path.abspath(sys.argv[1])); path = lambda p: os.path.join(root, p)
    W, H = e["size"]; F = 24; tmp = tempfile.TemporaryDirectory(); T = tmp.name
    fit = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1"
    enc = ["-c:v", "libx264", "-crf", "10", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2"]
    place, t = {}, 0
    for i, c in enumerate(e["clips"]):
        n = c["frames"] if "frames" in c else c["out"] - c["in"]; d = n / F
        if n < 4: sys.exit(f"Clip {c['id']} is shorter than 4 frames")
        if c["id"] in place: sys.exit(f"Clip id used twice: {c['id']}")
        quiet = ["-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo"]; end = ["-frames:v", str(n), f"{T}/{i}.mkv"]
        if "file" in c:
            src = path(c["file"])
            info = run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type:format=duration", "-of", "json", src]).stdout
            info = json.loads(info); sound = any(s["codec_type"] == "audio" for s in info["streams"])
            if c["out"] / F > float(info["format"]["duration"]) + .1: sys.exit(f"Clip {c['id']}: out={c['out']} is after the end of {c['file']}")
            v = f"[0:v]fps={F},trim=start_frame={c['in']}:end_frame={c['out']},setpts=PTS-STARTPTS,{fit}[v]"
            au = (f"[0:a]aresample=48000,atrim={c['in'] / F}:{c['out'] / F},asetpts=PTS-STARTPTS,apad" if sound else "[1:a]anull") \
                + f",atrim=0:{d},afade=t=in:d=0.04,afade=t=out:st={d - .08}:d=0.08[a]"
            run(["ffmpeg", "-v", "error", "-y", "-i", src, *quiet, "-filter_complex", f"{v};{au}", "-map", "[v]", "-map", "[a]", *enc, *end])
        else:
            still = ["-loop", "1", "-framerate", str(F), "-t", str(d), "-i", path(c["still"])] if "still" in c else \
                    ["-f", "lavfi", "-t", str(d), "-i", f"color={c['color']}:s={W}x{H}:r={F}"]
            run(["ffmpeg", "-v", "error", "-y", *still, *quiet, "-vf", fit, *enc, *end])
        place[c["id"]] = (t, c.get("in", 0), n); t += n
    total = t / F
    subs = []
    for s in e.get("subs", []):
        if s["clip"] not in place: sys.exit(f"Subtitle for a clip that does not exist: {s['clip']}")
        p, a, n = place[s["clip"]]; x, y = s["start"] - a / F, s["end"] - a / F
        if x < -.01 or y > n / F + .5 or y <= x: sys.exit(f"Subtitle outside its clip: {s['text']}")
        subs.append((p / F + max(0, x), min(total, p / F + y), s["text"], s.get("gain", 0)))
    clock = lambda s, sep, k: f"{int(s // 3600):02d}:{int(s // 60) % 60:02d}:{int(s) % 60:02d}{sep}{int(s % 1 * 10**k):0{k}d}"
    if subs:
        with open(os.path.splitext(out)[0] + ".srt", "w", encoding="utf-8") as f:
            for i, (a, b, x, _) in enumerate(subs, 1): f.write(f"{i}\n{clock(a, ',', 3)} --> {clock(b, ',', 3)}\n{x}\n\n")
    size = round(min(W, H) * (.072 if W > H else .05)); font = e.get("font", "Arial")
    with open(f"{T}/subs.ass", "w", encoding="utf-8") as f:
        f.write(f"[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 0\nScaledBorderAndShadow: yes\n\n[V4+ Styles]\n"
            "Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding\n"
            f"Style: S,{font},{size},&H00FFFFFF,&H0,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,{size * .06:.1f},{size * .02:.1f},2,{W // 20},{W // 20},{round(H * (.055 if W > H else .2))},1\n\n"
            "[Events]\nFormat: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text\n")
        for a, b, x, _ in subs: f.write(f"Dialogue: 0,{clock(a, '.', 2)[1:]},{clock(b, '.', 2)[1:]},S,,0,0,0,,{x}\n")
    with open(f"{T}/list.txt", "w") as f: f.writelines(f"file '{i}.mkv'\n" for i in range(len(e["clips"])))
    joined = ["-f", "concat", "-safe", "0", "-i", f"{T}/list.txt"]
    # voice gain per line, music dips under each line
    near = lambda a, b, r: f"clip((t-{a - r:.2f})/{r},0,1)*clip(({b + r:.2f}-t)/{r},0,1)"
    voice = "*".join([str(e.get("effects_volume", 1))] + [f"pow(10,{g}/20*{near(a, b, .1)})" for a, b, _, g in subs if g])
    m = e.get("score")
    if m:
        duck = "*".join([str(m.get("volume", .5))] + [f"(1-0.6*{near(a, b, .4)})" for a, b, _, _ in subs])
        fc = (f"[1:a]aresample=48000,atrim=start={m.get('start', 0)},asetpts=PTS-STARTPTS,apad,atrim=0:{total},volume='{duck}':eval=frame,"
              f"afade=t=in:d=0.4,afade=t=out:st={max(0, total - 1.6)}:d=1.6[m];[0:a]volume='{voice}':eval=frame[v];[v][m]amix=inputs=2:normalize=0:duration=first[a]")
        run(["ffmpeg", "-v", "error", "-y", *joined, "-i", path(m["file"]), "-filter_complex", fc, "-map", "[a]", "-c:a", "pcm_f32le", f"{T}/mix.wav"])
    else: run(["ffmpeg", "-v", "error", "-y", *joined, "-vn", "-af", f"volume='{voice}':eval=frame", "-c:a", "pcm_f32le", f"{T}/mix.wav"])
    def loud(f):
        r = run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-vn", "-af", "ebur128", "-f", "null", "-"]).stderr
        return float(re.findall(r"I:\s+(-?[\d.]+|-inf) LUFS", r)[-1])
    now = loud(f"{T}/mix.wav"); goal = e.get("loudness", -16); gain = min(20, goal - now) if now > -60 else 0
    run(["ffmpeg", "-v", "error", "-y", *joined, "-i", f"{T}/mix.wav", "-map", "0:v", "-map", "1:a", "-vf", "ass=subs.ass",
         "-af", f"volume={gain:.2f}dB,alimiter=limit=0.8:level=0,aresample=48000", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out], cwd=T)
    print(f"{out}: {total:.1f} s, {len(e['clips'])} clips, {len(subs)} lines, {loud(out):.1f} LUFS (goal {goal})")
    for c in e["clips"]: print(f"  {place[c['id']][0] / F:7.2f} s  {c['id']}")
if __name__ == "__main__": main()

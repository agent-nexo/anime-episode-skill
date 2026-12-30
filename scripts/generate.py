#!/usr/bin/env python3
"""Run any Replicate model (images or video) and save the result. Standard library only.

  python3 scripts/generate.py kwaivgi/kling-v4.5-preview takes/A1.mp4 \
      prompt=@prompts/A1.txt start_image=file:boards/A.jpg duration=15 resolution=480p
  ...same command with --yes to really run it (this spends credits)

key=value          text, number, true/false or a JSON list
key=@file.txt      the text inside the file
key=file:pic.jpg   upload a local file; repeat the key to send a list (key[]=file:a.jpg key[]=file:b.jpg)

Without --yes nothing is sent: it only shows the request. The token is read from REPLICATE_API_TOKEN.
The job id is saved next to the output, so running the same command again after a timeout resumes
the same job instead of paying twice.
"""
import json, mimetypes, os, sys, time, urllib.error, urllib.request, uuid
API = os.environ.get("REPLICATE_API_BASE", "https://api.replicate.com/v1")
# US$ per second of video, checked 30 Dec 2026. Look up the current price before quoting it.
RATES = {"kwaivgi/kling-v4.5-preview": {"480p": 0.049, "1080p": 0.197}}

def call(method, url, body=None, headers=None):
    h = {"Authorization": "Bearer " + os.environ["REPLICATE_API_TOKEN"], "User-Agent": "anime-episode-skill", **(headers or {})}
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h, method=method), timeout=120) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"Replicate answered {e.code}: {e.read().decode(errors='replace')[:600]}")

def upload(path):
    b = uuid.uuid4().hex; name = os.path.basename(path).replace('"', "")
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    body = (f'--{b}\r\nContent-Disposition: form-data; name="content"; filename="{name}"\r\nContent-Type: {mime}\r\n\r\n').encode() \
        + open(path, "rb").read() + f"\r\n--{b}--\r\n".encode()
    return call("POST", API + "/files", body, {"Content-Type": "multipart/form-data; boundary=" + b})["urls"]["get"]

def main():
    args = [a for a in sys.argv[1:] if a != "--yes"]; go = "--yes" in sys.argv
    if len(args) < 3: sys.exit(__doc__)
    model, out, pairs = args[0], args[1], args[2:]
    inp, files = {}, []
    for p in pairs:
        if "=" not in p: sys.exit(f"Expected key=value, got: {p}")
        k, v = p.split("=", 1); many = k.endswith("[]"); k = k.removesuffix("[]")
        if v.startswith("@"): v = open(v[1:], encoding="utf-8").read().strip()
        elif v.startswith("file:"):
            if not os.path.isfile(v[5:]): sys.exit(f"File not found: {v[5:]}")
            files.append(v)
        else:
            try: v = json.loads(v)
            except ValueError: pass
        if many: inp.setdefault(k, []).append(v)
        else: inp[k] = v
    rate = RATES.get(model, {}).get(inp.get("resolution", "1080p"))
    print(json.dumps({"model": model, "input": inp}, indent=1, ensure_ascii=False))
    print(f"Estimated cost: US${rate * inp.get('duration', 5):.2f}" if rate else f"Price not known here. Check https://replicate.com/{model}")
    if os.path.exists(out): sys.exit(f"{out} already exists. Use another name; keep every take.")
    if not go: return print("Nothing was sent. Add --yes to run it.")
    if not os.environ.get("REPLICATE_API_TOKEN"): sys.exit("Set REPLICATE_API_TOKEN first (replicate.com/account/api-tokens).")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    job = out + ".job"
    if os.path.exists(job): pid = open(job).read().strip(); print("Resuming job", pid)
    else:
        sent = {v: upload(v[5:]) for v in files}
        swap = lambda v: [swap(x) for x in v] if isinstance(v, list) else sent.get(v, v) if isinstance(v, str) else v
        r = call("POST", f"{API}/models/{model}/predictions", json.dumps({"input": {k: swap(v) for k, v in inp.items()}}).encode(), {"Content-Type": "application/json"})
        pid = r["id"]; open(job, "w").write(pid); print("Job", pid)
    end = time.time() + 3600
    while True:
        r = call("GET", f"{API}/predictions/{pid}")
        if r["status"] in ("failed", "canceled"):
            os.remove(job); sys.exit(f"{r['status']}: {r.get('error')}")
        if r["status"] == "succeeded": break
        if time.time() > end: sys.exit("Still running after an hour. Run the same command again to keep waiting.")
        time.sleep(5)
    urls = r["output"] if isinstance(r["output"], list) else [r["output"]]
    base, ext = os.path.splitext(out)
    for i, u in enumerate(urls):
        name = out if i == 0 else f"{base}-{i + 1}{ext}"
        with urllib.request.urlopen(u, timeout=300) as s, open(name + ".part", "wb") as f:
            while chunk := s.read(1 << 20): f.write(chunk)
        os.replace(name + ".part", name); print("Saved", name)
    os.remove(job)
if __name__ == "__main__": main()

#!/usr/bin/env python3
"""Make images and video on Replicate, treg or Kie and save the result. Standard library only.

  python3 scripts/generate.py kling takes/A1.mp4 --provider treg \
      prompt=@prompts/A1.txt start_image=file:boards/A.jpg duration=15 resolution=480p
  ...same command with --yes to really run it (this spends credits)

Models       kling, nano-banana-pro, kling-final (Kie only: turns a draft=true take into 1080p),
             or any full Replicate model name such as owner/model with --provider replicate
--provider   replicate, treg or kie. Default: the ANIME_PROVIDER variable, or replicate
Keys         REPLICATE_API_TOKEN, TREG_TOKEN (plus TREG_ORG for a personal treg token) or KIE_API_KEY

key=value          text, number, true/false or a JSON list
key=@file.txt      the text inside the file
key=file:pic.jpg   upload a local file; for a list use key[]=file:a.jpg key[]=file:b.jpg

Use the same input names everywhere: prompt, start_image, end_image, duration, resolution for kling;
prompt, image_input[], aspect_ratio, resolution, output_format for nano-banana-pro. The script renames
them for each provider. Without --yes nothing is sent: it only shows the request and the estimate.
The job is saved next to the output, so running the same command again after a timeout resumes
the same job instead of paying twice.
"""
import json, math, mimetypes, os, sys, time, urllib.error, urllib.parse, urllib.request, uuid
env = os.environ.get
REPLICATE = env("REPLICATE_API_BASE", "https://api.replicate.com/v1")
TREG = env("TREG_API_BASE", "https://treg.to")
KIE = env("KIE_API_BASE", "https://api.kie.ai/api/v1")
KIE_FILES = env("KIE_FILES_BASE", "https://kieai.redpandaai.co/api")
KEYS = {"replicate": ("REPLICATE_API_TOKEN", "replicate.com/account/api-tokens"), "treg": ("TREG_TOKEN", "treg.to/app"),
        "kie": ("KIE_API_KEY", "kie.ai/api-key")}
ALIASES = {"kwaivgi/kling-v4.5-preview": "kling", "google/nano-banana-pro": "nano-banana-pro"}
# US$, checked 30 Dec 2026: per second of video, or per image. Look up the current price before quoting it.
RATES = {
    "kling": {"replicate": {"480p": 0.049, "1080p": 0.197}, "treg": {"480p": 0.049, "1080p": 0.197}, "kie": {"480p": 0.059, "1080p": 0.221}},
    "kling-final": {"kie": {"1080p": 0.221}},
    "nano-banana-pro": {"replicate": {"1K": 0.15, "2K": 0.15, "4K": 0.30}, "treg": {"1K": 0.03, "2K": 0.03, "4K": 0.034}, "kie": {"1K": 0.09, "2K": 0.09, "4K": 0.12}},
}

def call(provider, method, url, body=None, ctype=None, extra=None):
    key = os.environ[KEYS[provider][0]]
    h = {"User-Agent": "anime-episode-skill", **(extra or {})}
    if provider == "treg":
        h["X-Treg-Token"] = key
        if env("TREG_ORG"): h["X-Treg-Org"] = env("TREG_ORG")
    else: h["Authorization"] = "Bearer " + key
    if isinstance(body, dict): body, ctype = json.dumps(body).encode(), "application/json"
    if ctype: h["Content-Type"] = ctype
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data=body, headers=h, method=method), timeout=120) as r:
            d = json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"{provider} answered {e.code}: {e.read().decode(errors='replace')[:600]}")
    if provider == "kie":  # Kie reports errors inside a 200 answer
        if d.get("code") != 200: sys.exit(f"kie answered {d.get('code')}: {d.get('msg')}")
        d = d["data"]
    return d

def upload(provider, path):
    mime = mimetypes.guess_type(path)[0] or "application/octet-stream"
    data = open(path, "rb").read()
    if provider == "treg": return call("treg", "POST", TREG + "/media", data, mime)["url"]
    # A unique name: Kie overwrites and caches files that share one.
    b = uuid.uuid4().hex; name = b[:12] + os.path.splitext(path)[1].lower()
    field, more = ("content", {}) if provider == "replicate" else ("file", {"uploadPath": "anime-episode", "fileName": name})
    body = "".join(f'--{b}\r\nContent-Disposition: form-data; name="{k}"\r\n\r\n{v}\r\n' for k, v in more.items()).encode()
    body += f'--{b}\r\nContent-Disposition: form-data; name="{field}"; filename="{name}"\r\nContent-Type: {mime}\r\n\r\n'.encode() + data + f"\r\n--{b}--\r\n".encode()
    ctype = "multipart/form-data; boundary=" + b
    if provider == "replicate": return call(provider, "POST", REPLICATE + "/files", body, ctype)["urls"]["get"]
    return call(provider, "POST", KIE_FILES + "/file-stream-upload", body, ctype)["downloadUrl"]

def translate(provider, model, inp):
    """Shared input names -> (url, request body, treg's polling endpoint)."""
    inp = dict(inp)
    if provider == "replicate":
        name = {v: k for k, v in ALIASES.items()}.get(model, model)
        return f"{REPLICATE}/models/{name}/predictions", {"input": inp}, None
    if provider == "treg":
        if model == "kling": return TREG + "/call/replicate.video-gen.kling-4-5-preview", {"input": inp}, "replicate.predictions.get"
        inp.pop("output_format", None)
        for a, b in (("aspect_ratio", "size"), ("image_input", "image_urls")):
            if a in inp: inp[b] = inp.pop(a)
        return TREG + "/call/reapi.image-gen.gemini-3-pro-image", {"model": "gemini-3-pro-image-preview", **inp}, "reapi.tasks.get"
    if model == "kling-final": name = "kling-4.5-preview/draft-to-video"; inp = {"draft_task_id": inp["draft_task_id"]}
    elif model == "nano-banana-pro": name = model
    elif "start_image" in inp:
        name = "kling-4.5-preview/image-to-video"
        inp.pop("aspect_ratio", None)  # the start frame sets the shape
        inp["first_frame_url"] = inp.pop("start_image")
        if "end_image" in inp: inp["last_frame_url"] = inp.pop("end_image")
        if "prompt" in inp: inp["prompt"] = inp["prompt"].replace("@image_1", "The start frame").replace("@image_2", "The end frame")
    else: name = "kling-4.5-preview/text-to-video"
    return KIE + "/jobs/createTask", {"model": name, "input": inp}, None

def check(provider, poll, pid):
    """One look at the job -> (done, failure text, result urls)."""
    q = urllib.parse.quote(pid, safe="")
    if provider == "kie":
        d = call("kie", "GET", f"{KIE}/jobs/recordInfo?taskId={q}"); s = d["state"]
        return s == "success", s == "fail" and f"failed: {d.get('failMsg')}", json.loads(d["resultJson"])["resultUrls"] if s == "success" else []
    d = call(provider, "GET", f"{REPLICATE}/predictions/{q}" if provider == "replicate" else f"{TREG}/call/{poll}?id={q}"); s = d["status"]
    out = d.get("output")
    if isinstance(out, dict): out = out.get("image_urls")
    return s in ("succeeded", "completed"), s in ("failed", "canceled") and f"{s}: {d.get('error')}", out if isinstance(out, list) else [out]

def main():
    args = sys.argv[1:]; go = "--yes" in args; args = [a for a in args if a != "--yes"]
    provider = env("ANIME_PROVIDER", "replicate")
    if "--provider" in args:
        i = args.index("--provider"); provider = (args[i + 1:i + 2] or [""])[0]; del args[i:i + 2]
    if len(args) < 3: sys.exit(__doc__)
    if provider not in KEYS: sys.exit(f"Unknown provider {provider!r}. Use replicate, treg or kie.")
    model, out, pairs = ALIASES.get(args[0], args[0]), args[1], args[2:]
    if provider not in RATES.get(model, {"replicate": 0}): sys.exit(f"{model} is not available here with {provider}.")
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
    if model == "kling-final" and "draft_task_id" not in inp: sys.exit("kling-final needs draft_task_id=@<take>.draft")
    if inp.get("draft") and (provider != "kie" or inp.setdefault("resolution", "480p") != "480p"): sys.exit("draft=true works only on Kie, at 480p.")
    video = model.startswith("kling")
    if video and not isinstance(inp.get("duration"), int): sys.exit("Set duration=<whole seconds>. Without it the provider chooses the length and the price.")
    if model in RATES: inp.setdefault("resolution", "1080p" if video else "1K")
    rate = RATES.get(model, {}).get(provider, {}).get(inp.get("resolution"))
    cost = rate and rate * (inp["duration"] if video else 1)
    url, body, poll = translate(provider, model, inp)
    print(json.dumps({"provider": provider, "url": url, "body": body}, indent=1, ensure_ascii=False))
    print(f"Estimated cost: US${math.ceil(cost * 100 - 1e-6) / 100:.2f}" if cost else "Price not known here. Check the provider's page.")
    if os.path.exists(out): sys.exit(f"{out} already exists. Use another name; keep every take.")
    if not go: return print("Nothing was sent. Add --yes to run it.")
    job = out + ".job"
    if os.path.exists(job):
        saved = open(job).read().strip()
        j = json.loads(saved) if saved.startswith("{") else {"provider": "replicate", "poll": None, "id": saved}
        provider, poll, pid = j["provider"], j["poll"], j["id"]; print("Resuming job", pid, "on", provider)
    var, page = KEYS[provider]
    if not env(var): sys.exit(f"Set {var} first ({page}).")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    if not os.path.exists(job):
        sent = {v: upload(provider, v[5:]) for v in files}
        swap = lambda v: {k: swap(x) for k, x in v.items()} if isinstance(v, dict) else [swap(x) for x in v] if isinstance(v, list) else sent.get(v, v) if isinstance(v, str) else v
        r = call(provider, "POST", url, swap(body))
        pid = r["taskId"] if provider == "kie" else r["id"]
        with open(job, "w") as f: json.dump({"provider": provider, "poll": poll, "id": pid}, f)
        print("Job", pid, "on", provider)
    end = time.time() + 3600
    while True:
        done, failed, urls = check(provider, poll, pid)
        if failed: os.remove(job); sys.exit(failed)
        if done: break
        if time.time() > end: sys.exit("Still running after an hour. Run the same command again to keep waiting.")
        time.sleep(5)
    base, ext = os.path.splitext(out)
    for i, u in enumerate(urls):
        name = out if i == 0 else f"{base}-{i + 1}{ext}"
        with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "anime-episode-skill"}), timeout=300) as s, open(name + ".part", "wb") as f:
            while chunk := s.read(1 << 20): f.write(chunk)
        os.replace(name + ".part", name); print("Saved", name)
    if inp.get("draft"):
        with open(out + ".draft", "w") as f: f.write(pid)
        print(f"Draft id saved in {out}.draft. Valid 14 days for kling-final.")
    os.remove(job)
if __name__ == "__main__": main()

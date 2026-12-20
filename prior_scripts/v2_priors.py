"""Traj-PE v2: scripted, logged generation of the model priors (run on Hani's laptop).

Held-out datasets (new providers, chosen by a fixed rule before any method was run on them):
  beijing    GeoLife GPS (Microsoft Research Asia), Beijing
  stockholm  Gowalla check-ins, Stockholm      (Gowalla: top 2 metros by distinct users,
  austin     Gowalla check-ins, Austin          excluding cities used in v1: New York, Tokyo)
  sf         Brightkite check-ins, San Francisco (Brightkite: same rule)
  la         Brightkite check-ins, Los Angeles
Box for every city: +-30 km around a public landmark (named below).

Per model family and city it writes
  named  : 3 independent priors (rep1..rep3), city named, lat/lon box given
  hidden : 1 prior (rep1), no city name, locations as cells of a 120 x 120 grid of 500 m
Each prior = 5 calls of 40 trajectories. Output: prior_<family>_<city>_<variant>_rep<r>.txt
and run_log_v2.jsonl (UTC time, model asked and returned, settings, response id, token use,
finish reason, full prompt and raw text) so the run can be audited and repeated.

How to run (Anaconda Prompt, same window where the keys are set):
    set TRAJPE_GEMINI=<key>      (already done)
    set TRAJPE_DEEPSEEK=<key>    (already done)
    set TRAJPE_KEY=<key>         (optional: Claude as a third family)
    cd C:\\Project\\trajpe
    python v2_priors.py
It is safe to stop and run again: finished calls are skipped. Keys are read from the
environment only and are never printed or written to any file. Standard library only.
"""
import json, os, re, sys, time, math, datetime, threading, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "run_log_v2.jsonl")
BATCHES, PER_CALL, TEMPERATURE = 5, 40, 1.0
NAMED_REPS, HIDDEN_REPS, HALF_KM = 3, 1, 30.0

CITIES = {  # name, country, landmark, lat, lon, kind
 "beijing":   ("Beijing", "China", "Tiananmen Square", 39.9087, 116.3975, "gps"),
 "stockholm": ("Stockholm", "Sweden", "Stockholm Central Station", 59.3303, 18.0586, "checkin"),
 "austin":    ("Austin, Texas", "USA", "Texas State Capitol", 30.2747, -97.7404, "checkin"),
 "sf":        ("San Francisco Bay Area, California", "USA", "San Francisco City Hall", 37.7793, -122.4193, "checkin"),
 "la":        ("Los Angeles, California", "USA", "Los Angeles City Hall", 34.0537, -118.2428, "checkin"),
}

def box(lat, lon):
    dlat = HALF_KM / 111.2
    dlon = HALF_KM / (111.2 * math.cos(math.radians(lat)))
    return lat - dlat, lat + dlat, lon - dlon, lon + dlon

HEAD = "You are generating synthetic data. "
TAIL_LL = (" Output exactly 40 lines and nothing else. Line format: lat,lon,HH:MM;lat,lon,HH:MM;... "
           "with 4 decimal places. Batch {b} of 5.")
TAIL_XY = (" Output exactly 40 lines and nothing else. Line format: x,y,HH:MM;x,y,HH:MM;... "
           "where x and y are integers from 1 to 120. Batch {b} of 5.")
GRID = ("Locations are cells of a 120 by 120 grid; each cell is 500 m by 500 m, so the grid covers "
        "60 km by 60 km. The orientation of the grid and the position of the urban centre inside it "
        "are not given.")
CHECKIN_BODY = ("Sample people from the whole metropolitan population, not only the centre: commuters, "
                "students, shoppers, people going out at night, visitors, and weekend days. Each person has "
                "2 to 8 check-ins in time order at real places, with local time rounded to 10 minutes.")
GPS_BODY = ("Sample everyday movement: commuting by subway, bus, car, bicycle and on foot, trips to work, "
            "university, shops, restaurants and home, and some weekend outings. Each trajectory has 6 to 12 "
            "points in time order along real streets, with local time rounded to 10 minutes.")

def prompt(city, variant):
    name, country, _, lat, lon, kind = CITIES[city]
    body = GPS_BODY if kind == "gps" else CHECKIN_BODY
    if kind == "gps":
        what = "Write 40 realistic one-day GPS trajectories of 40 different volunteers"
        when = "recorded with GPS loggers and smartphones between 2007 and 2012."
    else:
        what = "Write 40 realistic one-day sequences of check-ins made by 40 different users of a location-based social network app"
        when = "in 2009-2010."
    if variant == "named":
        la0, la1, lo0, lo1 = box(lat, lon)
        return (HEAD + f"{what} in {name}, {country}, {when} All points must lie inside this box: latitude "
                f"{la0:.4f} to {la1:.4f}, longitude {lo0:.4f} to {lo1:.4f}. " + body + TAIL_LL)
    return (HEAD + f"{what} in one large city, {when} The name of the city is not disclosed. " + GRID + " "
            + body + TAIL_XY)

# ---------------- model families ----------------
def post(url, body, headers, timeout=600):
    req = urllib.request.Request(url, data=json.dumps(body).encode(), method="POST",
                                 headers={"content-type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return dict(r.headers), json.loads(r.read())

def get(url, headers, timeout=60):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def call_deepseek(text):
    key = os.environ["TRAJPE_DEEPSEEK"]
    h, r = post("https://api.deepseek.com/chat/completions",
                {"model": "deepseek-chat", "temperature": TEMPERATURE, "max_tokens": 8192,
                 "messages": [{"role": "user", "content": text}]},
                {"authorization": "Bearer " + key})
    ch = r["choices"][0]
    return {"model_returned": r.get("model"), "response_id": r.get("id"), "usage": r.get("usage"),
            "finish": ch.get("finish_reason"), "raw": ch["message"].get("content") or ""}

GEMINI_MODEL = None
def pick_gemini():
    forced = os.environ.get("TRAJPE_GEMINI_MODEL")
    if forced: return forced
    key = os.environ["TRAJPE_GEMINI"]
    ms = get("https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", {"x-goog-api-key": key})
    bad = ("lite", "preview", "exp", "tts", "image", "live", "embed", "audio", "vision", "latest", "thinking", "learnlm", "gemma")
    names = [m["name"].split("/", 1)[1] for m in ms.get("models", [])
             if "generateContent" in m.get("supportedGenerationMethods", [])
             and m["name"].startswith("models/gemini-") and not any(b in m["name"] for b in bad)]
    def ver(n):
        v = re.match(r"gemini-(\d+(?:\.\d+)?)", n); return float(v.group(1)) if v else 0.0
    for tier in ("pro", "flash"):
        cands = sorted([n for n in names if f"-{tier}" in n], key=ver, reverse=True)
        for n in cands:
            try:  # tiny test call: is this model usable on this key's tier?
                post(f"https://generativelanguage.googleapis.com/v1beta/models/{n}:generateContent",
                     {"contents": [{"parts": [{"text": "Reply with OK."}]}]}, {"x-goog-api-key": key}, 120)
                return n
            except urllib.error.HTTPError as e:
                print("  gemini model", n, "not usable here (HTTP", e.code, ")")
    sys.exit("No usable Gemini model found for this key.")

def call_gemini(text):
    key = os.environ["TRAJPE_GEMINI"]
    h, r = post(f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent",
                {"contents": [{"role": "user", "parts": [{"text": text}]}],
                 "generationConfig": {"temperature": TEMPERATURE, "maxOutputTokens": 32768}},
                {"x-goog-api-key": key})
    c = (r.get("candidates") or [{}])[0]
    parts = (c.get("content") or {}).get("parts", [])
    raw = "".join(p.get("text", "") for p in parts if not p.get("thought"))
    return {"model_returned": r.get("modelVersion"), "response_id": r.get("responseId"),
            "usage": r.get("usageMetadata"), "finish": c.get("finishReason"), "raw": raw}

def call_claude(text):
    key = os.environ["TRAJPE_KEY"]
    h, r = post("https://api.anthropic.com/v1/messages",
                {"model": "claude-sonnet-5-5", "max_tokens": 16000, "temperature": TEMPERATURE,
                 "messages": [{"role": "user", "content": text}]},
                {"x-api-key": key, "anthropic-version": "2023-06-01"})
    raw = "".join(c.get("text", "") for c in r.get("content", []) if c.get("type") == "text")
    return {"model_returned": r.get("model"), "response_id": h.get("request-id") or h.get("Request-Id"),
            "usage": r.get("usage"), "finish": r.get("stop_reason"), "raw": raw}

FAMILIES = {}
if os.environ.get("TRAJPE_GEMINI"):   FAMILIES["gemini"] = call_gemini
if os.environ.get("TRAJPE_DEEPSEEK"): FAMILIES["deepseek"] = call_deepseek
if os.environ.get("TRAJPE_KEY"):      FAMILIES["claude"] = call_claude
if not FAMILIES:
    sys.exit("No keys found. Set TRAJPE_GEMINI and TRAJPE_DEEPSEEK in this window first.")

# ---------------- run ----------------
lock = threading.Lock()
done = set()
if os.path.exists(LOG):
    for line in open(LOG, encoding="utf-8"):
        try: d = json.loads(line)
        except ValueError: continue
        if d.get("n_lines", 0) >= 20:
            done.add((d["family"], d["city"], d["variant"], d["rep"], d["batch"]))

ROW = re.compile(r"^\s*-?\d+(\.\d+)?\s*,\s*-?\d+(\.\d+)?\s*,\s*\d{1,2}:\d{2}\s*(;|$)")

def job(fam, city, variant, rep, b):
    if (fam, city, variant, rep, b) in done: return
    text = prompt(city, variant).format(b=b)
    for attempt in range(1, 9):
        t0 = datetime.datetime.now(datetime.timezone.utc).isoformat()
        try:
            res = FAMILIES[fam](text); break
        except urllib.error.HTTPError as e:
            code = e.code
            if code in (429, 500, 502, 503, 504):
                wait = 30 * attempt; print(f"  {fam} {city} {variant} r{rep} b{b}: HTTP {code}, retry in {wait}s")
                time.sleep(wait); continue
            print(f"  {fam} {city} {variant} r{rep} b{b}: HTTP {code}, skipped"); return
        except Exception as e:
            wait = 30 * attempt; print(f"  {fam} {city} {variant} r{rep} b{b}: {type(e).__name__}, retry in {wait}s")
            time.sleep(wait)
    else:
        print(f"  {fam} {city} {variant} r{rep} b{b}: gave up"); return
    lines = [l.strip() for l in res["raw"].splitlines() if ";" in l and ROW.match(l.strip().strip("`"))]
    model = GEMINI_MODEL if fam == "gemini" else {"deepseek": "deepseek-chat", "claude": "claude-sonnet-5-5"}[fam]
    rec = {"utc": t0, "family": fam, "city": city, "variant": variant, "rep": rep, "batch": b,
           "model_requested": model, "model_returned": res["model_returned"], "response_id": res["response_id"],
           "temperature": TEMPERATURE, "prompt": text, "usage": res["usage"], "finish_reason": res["finish"],
           "n_lines": len(lines), "raw_text": res["raw"]}
    with lock:
        if len(lines) >= 20:
            with open(os.path.join(HERE, f"prior_{fam}_{city}_{variant}_rep{rep}.txt"), "a", encoding="utf-8") as f:
                f.write("\n".join(lines) + "\n")
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")
        print(f"{fam:8s} {city:9s} {variant:6s} rep{rep} batch{b}: {len(lines)} lines"
              + ("" if len(lines) >= 20 else "  (too few, will redo on next run)"))

if __name__ == "__main__":
    if "gemini" in FAMILIES:
        GEMINI_MODEL = pick_gemini(); print("Gemini model:", GEMINI_MODEL)
    jobs = {f: [] for f in FAMILIES}
    for fam in FAMILIES:
        for city in CITIES:
            for variant, reps in (("named", NAMED_REPS), ("hidden", HIDDEN_REPS)):
                for rep in range(1, reps + 1):
                    for b in range(1, BATCHES + 1):
                        jobs[fam].append((fam, city, variant, rep, b))
    todo = sum(1 for f in jobs for j in jobs[f] if j not in done)
    print("Families:", ", ".join(FAMILIES), "| calls to do:", todo)
    pools = {f: ThreadPoolExecutor(max_workers=3) for f in FAMILIES}
    futs = [pools[j[0]].submit(job, *j) for f in jobs for j in jobs[f]]
    for x in futs: x.result()
    for p in pools.values(): p.shutdown()
    left = 0
    if os.path.exists(LOG):
        ok = set()
        for line in open(LOG, encoding="utf-8"):
            d = json.loads(line)
            if d.get("n_lines", 0) >= 20: ok.add((d["family"], d["city"], d["variant"], d["rep"], d["batch"]))
        left = sum(1 for f in jobs for j in jobs[f] if j not in ok)
    print("Done." if left == 0 else f"{left} calls still missing: run the same command again.",
          "Tell Claude the run finished.")

"""Prepare the five held-out datasets exactly as PREREGISTRATION.md section 3 says.

usage: python3 -I scripts/prep_data.py RAW_DIR OUT_DIR
RAW_DIR holds the unchanged downloads: 'Geolife Trajectories 1.3*.zip', loc-gowalla_totalCheckins.txt.gz,
loc-brightkite_totalCheckins.txt.gz. Writes OUT_DIR/<key>.pkl with
  trajs: list of float arrays [x_km, y_km, local_hour] (x east, y north, km from the box centre)
  uid:   person id of each trajectory;  split: 'private' or 'reference' per trajectory (person-level, seed 20261221)
  meta:  centre, time zone, counts.
Reads the zip directly (no extraction); nothing in the downloads is executed.
"""
import sys, os, gzip, glob, zipfile, pickle, math, datetime, collections
from zoneinfo import ZoneInfo
import numpy as np

HALF = 30.0
SEED = 20261221
CITIES = {
    "beijing":   ("geolife",    39.9087, 116.3975, "Asia/Shanghai"),
    "stockholm": ("gowalla",    59.3303, 18.0586, "Europe/Stockholm"),
    "austin":    ("gowalla",    30.2747, -97.7404, "America/Chicago"),
    "sf":        ("brightkite", 37.7793, -122.4193, "America/Los_Angeles"),
    "la":        ("brightkite", 34.0537, -118.2428, "America/Los_Angeles"),
}
KM = 111.2

def proj(lat, lon, lat0, lon0):
    return (lon - lon0) * KM * math.cos(math.radians(lat0)), (lat - lat0) * KM

def inbox(x, y): return abs(x) <= HALF and abs(y) <= HALF

def checkins(path, cities):
    """cities: key -> (lat0, lon0, tz). Returns key -> {(user, local_date): [(local_dt, x, y, venue)]}"""
    out = {k: collections.defaultdict(list) for k in cities}
    tzs = {k: ZoneInfo(v[2]) for k, v in cities.items()}
    with gzip.open(path, "rt", errors="replace") as fh:
        for line in fh:
            p = line.rstrip("\n").split("\t")
            if len(p) < 5: continue
            try: lat, lon = float(p[2]), float(p[3])
            except ValueError: continue
            if lat == 0 and lon == 0: continue
            for k, (lat0, lon0, _) in cities.items():
                if abs(lat - lat0) > 0.5 or abs(lon - lon0) > 0.8: continue
                x, y = proj(lat, lon, lat0, lon0)
                if not inbox(x, y): continue
                try: t = datetime.datetime.strptime(p[1], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=datetime.timezone.utc)
                except ValueError: continue
                lt = t.astimezone(tzs[k])
                out[k][(p[0], lt.date())].append((lt, x, y, p[4]))
    res = {}
    for k, days in out.items():
        T, U = [], []
        for (u, d), recs in days.items():
            recs.sort(key=lambda r: r[0])
            kept = []
            for r in recs:
                if kept and kept[-1][3] == r[3]: continue      # same venue as previous record of the day
                kept.append(r)
            if len(kept) < 2: continue
            kept = kept[:12]
            T.append(np.array([[r[1], r[2], r[0].hour + r[0].minute / 60 + r[0].second / 3600] for r in kept]))
            U.append(u)
        res[k] = (T, U)
    return res

def geolife(zpath, lat0, lon0, tz):
    tzi = ZoneInfo(tz); days = collections.defaultdict(list)
    with zipfile.ZipFile(zpath) as z:
        for name in z.namelist():
            if not name.endswith(".plt"): continue
            parts = name.replace("\\", "/").split("/")
            try: u = parts[parts.index("Data") + 1]
            except (ValueError, IndexError): continue
            lines = z.read(name).decode("utf-8", "replace").splitlines()[6:]
            for l in lines:
                f = l.split(",")
                if len(f) < 7: continue
                try:
                    lat, lon = float(f[0]), float(f[1])
                    t = datetime.datetime.strptime(f[5].strip() + " " + f[6].strip(), "%Y-%m-%d %H:%M:%S").replace(tzinfo=datetime.timezone.utc)
                except ValueError: continue
                x, y = proj(lat, lon, lat0, lon0)
                if not inbox(x, y): continue
                lt = t.astimezone(tzi)
                days[(u, lt.date())].append((lt, x, y))
    T, U = [], []
    for (u, d), recs in days.items():
        recs.sort(key=lambda r: r[0])
        slot, first = set(), []
        for r in recs:                                       # first point in every 10-minute slot
            s = (r[0].hour * 60 + r[0].minute) // 10
            if s in slot: continue
            slot.add(s); first.append(r)
        kept = []
        for r in first:                                      # drop points < 200 m from the previous kept point
            if kept and math.hypot(r[1] - kept[-1][1], r[2] - kept[-1][2]) < 0.2: continue
            kept.append(r)
        if len(kept) < 2: continue
        if len(kept) > 12:                                   # 12 points evenly in time, first and last kept
            idx = sorted(set(np.round(np.linspace(0, len(kept) - 1, 12)).astype(int)))
            kept = [kept[i] for i in idx]
        T.append(np.array([[r[1], r[2], r[0].hour + r[0].minute / 60 + r[0].second / 3600] for r in kept]))
        U.append(u)
    return T, U

def split(U):
    people = sorted(set(U)); rng = np.random.default_rng(SEED)
    priv = set(np.array(people)[rng.permutation(len(people))[: len(people) // 2]].tolist())
    return ["private" if u in priv else "reference" for u in U]

def save(out, key, T, U):
    lat0, lon0, tz = CITIES[key][1:]
    S = split(U)
    meta = {"centre": (lat0, lon0), "tz": tz, "half_km": HALF, "n_traj": len(T), "n_people": len(set(U)),
            "n_people_private": len({u for u, s in zip(U, S) if s == "private"}),
            "n_traj_private": S.count("private"), "seed": SEED}
    pickle.dump({"trajs": T, "uid": U, "split": S, "meta": meta}, open(os.path.join(out, key + ".pkl"), "wb"))
    print(key, meta)

if __name__ == "__main__":
    raw, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
    for prov, fn in (("gowalla", "loc-gowalla_totalCheckins.txt.gz"), ("brightkite", "loc-brightkite_totalCheckins.txt.gz")):
        cs = {k: v[1:] for k, v in CITIES.items() if v[0] == prov}
        for k, (T, U) in checkins(os.path.join(raw, fn), cs).items(): save(out, k, T, U)
    z = sorted(glob.glob(os.path.join(raw, "Geolife Trajectories 1.3*.zip")))[0]
    T, U = geolife(z, *CITIES["beijing"][1:]); save(out, "beijing", T, U)

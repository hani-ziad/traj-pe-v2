"""Exploratory (revision 1): raw GeoLife days for DP-STTS, which needs densely sampled traces. Private-half people of
the frozen split, points inside the Beijing box, local day, one point per minute (first in each minute), no thinning.
usage: python3 -I scripts/beijing_raw_days.py ZIP OUT.txt   (OUT: one day per line, 'x,y,hour;...')"""
import sys, zipfile, datetime, math, pickle, collections
from zoneinfo import ZoneInfo
lat0, lon0 = 39.9087, 116.3975; tz = ZoneInfo("Asia/Shanghai"); KM = 111.2
d = pickle.load(open("/home/claude/v2/data/beijing.pkl", "rb")); priv = {u for u, s in zip(d["uid"], d["split"]) if s == "private"}
days = collections.defaultdict(dict)
with zipfile.ZipFile(sys.argv[1]) as z:
    for name in z.namelist():
        if not name.endswith(".plt"): continue
        parts = name.split("/"); u = parts[parts.index("Data") + 1]
        if u not in priv: continue
        for l in z.read(name).decode("utf-8", "replace").splitlines()[6:]:
            f = l.split(",")
            if len(f) < 7: continue
            try:
                lat, lon = float(f[0]), float(f[1]); t = datetime.datetime.strptime(f[5].strip() + " " + f[6].strip(), "%Y-%m-%d %H:%M:%S").replace(tzinfo=datetime.timezone.utc).astimezone(tz)
            except ValueError: continue
            x = (lon - lon0) * KM * math.cos(math.radians(lat0)); y = (lat - lat0) * KM
            if abs(x) > 30 or abs(y) > 30: continue
            key = (u, t.date()); m = t.hour * 60 + t.minute
            if m not in days[key]: days[key][m] = (x, y, t.hour + t.minute / 60)
with open(sys.argv[2], "w") as o:
    n = 0
    for k, pts in days.items():
        if len(pts) < 2: continue
        o.write(k[0] + "\t" + ";".join(f"{p[0]:.4f},{p[1]:.4f},{p[2]:.4f}" for _, p in sorted(pts.items())) + "\n"); n += 1
print("days", n)

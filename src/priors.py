"""Read the model priors into the method's units (plan section 5): km from the box centre and local hour.
named:  lat,lon,HH:MM;...  -> local equirectangular projection around the box centre (as the data)
hidden: x,y,HH:MM;...      -> cell centres of the 120 x 120 grid of 500 m: (x - 0.5) * 0.5 - 30 km
A line is dropped if it does not parse or any point falls outside the +-30 km box. Nothing else is filtered."""
import os, math, re, numpy as np
CENTRE = {"beijing": (39.9087, 116.3975), "stockholm": (59.3303, 18.0586), "austin": (30.2747, -97.7404),
          "sf": (37.7793, -122.4193), "la": (34.0537, -118.2428)}
DIR = os.environ.get("TRAJPE_PRIORS", "/home/claude/traj-pe-v2/priors")
KM = 111.2

def parse_line(line, city, variant):
    pts = []
    for q in line.strip().strip("`").split(";"):
        q = q.strip()
        if not q: continue
        f = [v.strip() for v in q.split(",")]
        if len(f) != 3 or not re.fullmatch(r"\d{1,2}:\d{2}", f[2]): return None
        a, b = float(f[0]), float(f[1]); hh, mm = map(int, f[2].split(":"))
        if hh > 24 or mm > 59: return None
        h = (hh + mm / 60) % 24
        if variant == "named":
            lat0, lon0 = CENTRE[city]; x = (b - lon0) * KM * math.cos(math.radians(lat0)); y = (a - lat0) * KM
        else:
            x = (a - 0.5) * 0.5 - 30; y = (b - 0.5) * 0.5 - 30
        if abs(x) > 30 or abs(y) > 30: return None
        pts.append((x, y, h))
    return np.array(pts) if len(pts) >= 1 else None

def load(family, city, variant="named", rep=1):
    fn = os.path.join(DIR, f"prior_{family}_{city}_{variant}_rep{rep}.txt"); out, bad = [], 0
    for line in open(fn, encoding="utf-8"):
        try: t = parse_line(line, city, variant)
        except ValueError: t = None
        if t is None: bad += 1
        else: out.append(t)
    return out, bad

def primary(city, families=("claude", "gemini", "deepseek")):
    """The plan's primary prior: union of the three families' named rep1 priors."""
    return [t for f in families for t in load(f, city, "named", 1)[0]]

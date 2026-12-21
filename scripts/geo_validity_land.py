"""Revision 3 (exploratory): water share of the land-aware Traj-PE variant (scripts/run_trajpe.py landaware), same
mask, centres and seeds as scripts/geo_validity.py (3 runs, eps = 1). Adds 'trajpe_landaware' to results/geo_validity.json."""
import sys, os, json, pickle, numpy as np
sys.argv = [sys.argv[0], "landaware"]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import importlib.util
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_trajpe.py")).read().split("for e in EPS:")[0]   # set-up part only (patches TP.vary)
src = src.replace('res = json.load(open(OUT)) if os.path.exists(OUT) else {}', 'res = {}')
g = {"__file__": os.path.join(os.path.dirname(os.path.abspath(__file__)), "run_trajpe.py")}; exec(src, g)
TP, PR, CUR = g["TP"], g["PR"], g["CUR"]
from geo_validity_fn import water
out = json.load(open("/home/claude/traj-pe-v2/results/geo_validity.json"))
for ds in ["stockholm", "austin", "sf", "la", "beijing"]:
    d = pickle.load(open(f"/home/claude/v2/data/{ds}.pkl", "rb")); CUR["ds"] = ds
    P = [t for t, s in zip(d["trajs"], d["split"]) if s == "private"]; U = [u for u, s in zip(d["uid"], d["split"]) if s == "private"]
    v = [water(TP.run(P, U, PR.primary(ds), 1.0, np.random.default_rng([2027000 + s, 1]))[0], ds) for s in range(3)]
    out[ds]["trajpe_landaware"] = float(np.mean(v)); print(ds, round(out[ds]["trajpe_landaware"], 3), flush=True)
json.dump(out, open("/home/claude/traj-pe-v2/results/geo_validity.json", "w"), indent=1)

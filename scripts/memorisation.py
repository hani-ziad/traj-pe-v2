"""Plan section 9: prior memorisation. For each family's named priors (all three draws; revision 1) and city: share of prior points within 50 m of a
point of the REFERENCE half, against the mean share after shifting the whole prior by a random 5 km offset (100 shifts,
seed 20261221; points shifted outside the box are dropped). Ratio > 2 is flagged. Output: results/memorisation.json"""
import sys, os, json, pickle, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")); import priors as PR
out = {}
for ds in ["stockholm", "austin", "sf", "la", "beijing"]:
    d = pickle.load(open(f"/home/claude/v2/data/{ds}.pkl", "rb"))
    ref = np.concatenate([t[:, :2] for t, sp in zip(d["trajs"], d["split"]) if sp == "reference"]); tree = cKDTree(ref)
    for fam in ("claude", "gemini", "deepseek"):
      for rep in (1, 2, 3):
        try: T, _ = PR.load(fam, ds, "named", rep)
        except FileNotFoundError: continue
        X = np.concatenate([t[:, :2] for t in T]); share = float((tree.query(X, distance_upper_bound=0.05)[0] < np.inf).mean())
        g = np.random.default_rng(20261221); sh = []
        for _ in range(100):
            a = g.uniform(0, 2 * np.pi); Y = X + 5.0 * np.array([np.cos(a), np.sin(a)]); Y = Y[(np.abs(Y) <= 30).all(1)]
            sh.append((tree.query(Y, distance_upper_bound=0.05)[0] < np.inf).mean())
        base = float(np.mean(sh)); out[f"{ds}|{fam}|rep{rep}"] = {"share_50m": share, "shifted_share_50m": base, "ratio": share / max(base, 1e-9), "flag": share / max(base, 1e-9) > 2}
        print(ds, fam, out[f"{ds}|{fam}|rep{rep}"], flush=True)
json.dump(out, open("/home/claude/traj-pe-v2/results/memorisation.json", "w"), indent=1)

"""Revision 2 (exploratory, asked by a reviewer): geographic validity. Share of points that fall on water according to
the 1 km global land mask of the `global-land-mask` package, for the reference half, Traj-PE (primary prior), the prior
alone, the comparator and AdaTrace, eps = 1, 3 runs each. Writes results/geo_validity.json."""
import sys, os, json, pickle, math, numpy as np
from global_land_mask import globe
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import trajpe as TP, priors as PR, baselines as B
CENTRE = PR.CENTRE; out = {}
def water(T, ds):
    lat0, lon0 = CENTRE[ds]; P = np.concatenate([t[:, :2] for t in T])
    lat = lat0 + P[:, 1] / 111.2; lon = lon0 + P[:, 0] / (111.2 * math.cos(math.radians(lat0)))
    return float(1 - globe.is_land(lat, lon).mean())
for ds in ["stockholm", "austin", "sf", "la", "beijing"]:
    d = pickle.load(open(f"/home/claude/v2/data/{ds}.pkl", "rb"))
    P = [t for t, s in zip(d["trajs"], d["split"]) if s == "private"]; U = [u for u, s in zip(d["uid"], d["split"]) if s == "private"]
    R = [t for t, s in zip(d["trajs"], d["split"]) if s == "reference"]; prior = PR.primary(ds); r = {"reference": water(R, ds), "box": None}
    g = np.random.default_rng(0); r["box"] = water([np.c_[g.uniform(-30, 30, (20000, 2)), np.zeros(20000)]], ds)    # share of the box that is water
    for name in ("trajpe", "prior", "privtrace", "adatrace"): r[name] = []
    for s in range(3):
        rng = np.random.default_rng([2027000 + s, 1]); r["trajpe"].append(water(TP.run(P, U, prior, 1.0, rng)[0], ds))
        r["prior"].append(water(TP.prior_only(prior, min(len(set(U)), 5000), rng), ds))
        one = B.one_day_per_person(P, U, np.random.default_rng(20261221 + s)); rng = np.random.default_rng([2027000 + s, 7])
        n_hat, n_out, e_m = B.noisy_size(len(one), 1.0, rng)
        r["privtrace"].append(water(B.privtrace([t[:, :2] for t in one], e_m, n_out, "fixedL1"), ds))
        r["adatrace"].append(water(B.adatrace([t[:, :2] for t in one], e_m, n_out, rng), ds))
    out[ds] = {k: (float(np.mean(v)) if isinstance(v, list) else v) for k, v in r.items()}; print(ds, {k: round(v, 3) for k, v in out[ds].items()}, flush=True)
json.dump(out, open("/home/claude/traj-pe-v2/results/geo_validity.json", "w"), indent=1)

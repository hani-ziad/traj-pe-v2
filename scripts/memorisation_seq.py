"""Exploratory follow-up to the plan's memorisation check (labelled exploratory: added after seeing that check).
Point-level closeness can come from the model knowing real public places. Copying a person's DAY needs more:
share of prior trajectories (>= 3 points) for which ONE real reference-half trajectory has a point within 100 m of
every prior point, against (a) the same share after a random 5 km shift of the prior (20 shifts) and (b) a popularity control:
each prior point replaced by a random point of the private half (20 draws). Output: results/memorisation_seq.json"""
import sys, os, json, pickle, numpy as np
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")); import priors as PR
def copied(T, tree, owner, R=0.1):
    hit = 0; n = 0
    for t in T:
        if len(t) < 3: continue
        n += 1; sets = [set(owner[i] for i in tree.query_ball_point(p, R)) for p in t[:, :2]]
        if set.intersection(*sets): hit += 1
    return hit / max(n, 1), n
out = {}
for ds in ["stockholm", "austin", "sf", "la", "beijing"]:
    d = pickle.load(open(f"/home/claude/v2/data/{ds}.pkl", "rb"))
    R = [t for t, sp in zip(d["trajs"], d["split"]) if sp == "reference"]
    pts = np.concatenate([t[:, :2] for t in R]); owner = np.repeat(np.arange(len(R)), [len(t) for t in R]); tree = cKDTree(pts)
    for fam in ("claude", "gemini", "deepseek"):
      for rep in (1, 2, 3):
        try: T, _ = PR.load(fam, ds, "named", rep)
        except FileNotFoundError: continue
        share, n = copied(T, tree, owner); g = np.random.default_rng(20261221); sh = []
        for _ in range(20):
            a = g.uniform(0, 2 * np.pi); off = 5.0 * np.array([np.cos(a), np.sin(a)])
            S = [np.c_[t[:, :2] + off, t[:, 2]] for t in T]; S = [t for t in S if (np.abs(t[:, :2]) <= 30).all()]
            sh.append(copied(S, tree, owner)[0])
        # popularity control: same number of points per day, each drawn from the PRIVATE half's points (keeps how popular
        # places are, removes any link between the places of one day)
        Pp = np.concatenate([t[:, :2] for t, sp in zip(d["trajs"], d["split"]) if sp == "private"]); pc = []
        for _ in range(20):
            S = [np.c_[Pp[g.integers(len(Pp), size=len(t))], t[:, 2]] for t in T]; pc.append(copied(S, tree, owner)[0])
        out[f"{ds}|{fam}|rep{rep}"] = {"share_day_match": share, "shifted": float(np.mean(sh)), "popularity_control": float(np.mean(pc)), "n_prior_trajs": n}
        print(ds, fam, out[f"{ds}|{fam}|rep{rep}"], flush=True)
json.dump(out, open("/home/claude/traj-pe-v2/results/memorisation_seq.json", "w"), indent=1)

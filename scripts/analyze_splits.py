"""Revision 1 (exploratory): the confirmatory comparison repeated on five more random person splits (seeds 20261221+K,
K = 1..5; K = 0 is the frozen split). Per split: Traj-PE (primary prior) vs PrivTrace fixed L1 at eps = 1, 10 runs each,
the same one-sided tests and Holm correction as the plan. Writes results/splits_analysis.json."""
import json, os, numpy as np
from scipy import stats
R = "/home/claude/traj-pe-v2/results/"; DS = ["stockholm", "austin", "sf", "la", "beijing"]
def vals(src, ds, m, met):
    ks = [k for k in src if k.startswith(ds + "|") and "|eps1|" in k and (m is None or f"|{m}|" in k) and met in src[k]]
    return np.array([src[k][met] for k in ks])
def p_one(a, b, shift):
    la, lb = np.log(a), np.log(b); d = la.mean() - lb.mean(); va, vb = la.var(ddof=1) / len(la), lb.var(ddof=1) / len(lb)
    df = (va + vb) ** 2 / (va ** 2 / (len(la) - 1) + vb ** 2 / (len(lb) - 1)); return float(np.exp(d)), float(stats.t.cdf((d - shift) / np.sqrt(va + vb), df))
out = {}
for K in range(6):
    tp = json.load(open(R + ("trajpe_primary.json" if K == 0 else f"trajpe_split{K}.json")))
    bl = json.load(open(R + ("baselines_pt.json" if K == 0 else f"baselines_split{K}.json")))
    rows = []
    for ds in DS:
        for h, met, sh in (("H1", "density_jsd", np.log(1.1)), ("H2", "trip_jsd", 0.0)):
            a, b = vals(tp, ds, None, met), vals(bl, ds, "PrivTrace_fixedL1", met)
            if len(a) < 2 or len(b) < 2: continue
            r, p = p_one(a, b, sh); rows.append(dict(ds=ds, h=h, ratio=r, p=p))
    o = sorted(range(len(rows)), key=lambda i: rows[i]["p"]); prev = 0
    for rank, i in enumerate(o):
        adj = min(1, max(prev, (len(rows) - rank) * rows[i]["p"])); prev = adj; rows[i]["p_holm"] = adj
    out[K] = {"rows": rows, "rejected": {h: sum(r["p_holm"] < 0.05 for r in rows if r["h"] == h) for h in ("H1", "H2")},
              "ratio_range": {h: [min(r["ratio"] for r in rows if r["h"] == h), max(r["ratio"] for r in rows if r["h"] == h)] for h in ("H1", "H2")}, "n_tests": len(rows)}
    print(K, out[K]["rejected"], {h: [round(x, 2) for x in v] for h, v in out[K]["ratio_range"].items()}, out[K]["n_tests"])
json.dump(out, open(R + "splits_analysis.json", "w"), indent=1)

"""Confirmatory analysis exactly as PREREGISTRATION.md section 8. usage: python3 scripts/analyze_primary.py
H1 (per dataset, eps 1): one-sided Welch on log density error, H0: mean log(TrajPE) - mean log(comparator) >= log 1.10.
H2 (per dataset, eps 1): one-sided Welch on log trip error,    H0: difference >= 0.
Holm over the 10 tests at alpha 0.05. H1/H2 supported if rejected in >= 4 of 5 datasets.
Comparator: PrivTrace with fixed L1 = 4. Effect = ratio of geometric means, with a 95% Welch CI."""
import json, numpy as np
from scipy import stats
R = "/home/claude/traj-pe-v2/results/"
tp = json.load(open(R + "trajpe_primary.json")); bl = json.load(open(R + "baselines_pt.json"))
DS = ["stockholm", "austin", "sf", "la", "beijing"]; MARGIN = np.log(1.10)
def vals(src, ds, m, metric, eps=1):
    key = (lambda s: f"{ds}|eps{eps:g}|s{s}") if m is None else (lambda s: f"{ds}|{m}|eps{eps:g}|s{s}")
    return np.array([src[key(s)][metric] for s in range(10) if key(s) in src and metric in src[key(s)]])
def welch(a, b, shift):
    la, lb = np.log(a), np.log(b); d = la.mean() - lb.mean()
    va, vb = la.var(ddof=1) / len(la), lb.var(ddof=1) / len(lb); se = np.sqrt(va + vb)
    df = (va + vb) ** 2 / (va ** 2 / (len(la) - 1) + vb ** 2 / (len(lb) - 1))
    t = (d - shift) / se; p = stats.t.cdf(t, df)                     # one-sided: H1 says d < shift
    q = stats.t.ppf(0.975, df); return d, p, np.exp(d - q * se), np.exp(d + q * se), len(la), len(lb)
rows = []
for ds in DS:
    for h, metric, shift in (("H1", "density_jsd", MARGIN), ("H2", "trip_jsd", 0.0)):
        a, b = vals(tp, ds, None, metric), vals(bl, ds, "PrivTrace_fixedL1", metric)
        if len(a) < 2 or len(b) < 2: rows.append(dict(ds=ds, h=h, missing=True)); continue
        d, p, lo, hi, na, nb = welch(a, b, shift)
        rows.append(dict(ds=ds, h=h, ratio=float(np.exp(d)), ci=[float(lo), float(hi)], p=float(p), n=[na, nb],
                         trajpe=float(np.exp(np.log(a).mean())), comp=float(np.exp(np.log(b).mean()))))
ok = [r for r in rows if not r.get("missing")]; order = sorted(range(len(ok)), key=lambda i: ok[i]["p"]); m = len(ok); prev = 0
for rank, i in enumerate(order):                                      # Holm step-down
    adj = min(1.0, max(prev, (m - rank) * ok[i]["p"])); prev = adj; ok[i]["p_holm"] = adj; ok[i]["reject"] = adj < 0.05
verdict = {h: sum(r.get("reject", False) for r in ok if r["h"] == h) for h in ("H1", "H2")}
out = {"rows": rows, "rejected_per_hypothesis": verdict,
       "H1_supported": verdict["H1"] >= 4, "H2_supported": verdict["H2"] >= 4, "complete": len(ok) == 10}
json.dump(out, open(R + "primary_analysis.json", "w"), indent=1)
for r in rows:
    if r.get("missing"): print(r["ds"], r["h"], "MISSING"); continue
    print(f"{r['ds']:9s} {r['h']}  TrajPE {r['trajpe']:.3f}  comp {r['comp']:.3f}  ratio {r['ratio']:.3f} [{r['ci'][0]:.3f}, {r['ci'][1]:.3f}]  p {r['p']:.2e}  Holm {r.get('p_holm', float('nan')):.2e}  {'REJECT H0' if r.get('reject') else '-'}")
print("H1 supported:", out["H1_supported"], "| H2 supported:", out["H2_supported"], "| complete:", out["complete"])

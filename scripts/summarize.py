"""Tables for the paper: geometric means (10 runs) of every metric per method x dataset x eps, plus the secondary Holm
family of the plan (section 7: two-sided Welch on log error, Traj-PE primary vs the comparator, eps = 1).
Writes results/summary.json and results/summary.md."""
import json, os, numpy as np
from scipy import stats
R = "/home/claude/traj-pe-v2/results/"; DS = ["stockholm", "austin", "sf", "la", "beijing"]
src = {}
for f in os.listdir(R):
    if not f.endswith(".json") or not (f.startswith("trajpe_") or f.startswith("baselines_")): continue
    if f.startswith("baselines_split") or f.startswith("trajpe_split"): continue     # other person splits: analysed separately (analyze_splits.py)
    for k, v in json.load(open(R + f)).items():
        if "error" in v: continue
        p = k.split("|")
        if f.startswith("trajpe_"): ds, e, s = p; m = "TrajPE:" + f[7:-5]
        else: ds, m, e, s = p
        if f == "baselines_other.json" and m == "DPMarkov": m = "DPMarkov_v1_undernoised"    # sensitivity bound was wrong (DEVIATIONS.md); corrected runs are in baselines_markovfix.json
        src.setdefault((m, ds, e), []).append(v)
def gm(rs, met):
    x = [r[met] for r in rs if r.get(met) is not None]
    if not x: return None
    x = np.array(x, float); return float(np.exp(np.log(np.maximum(x, 1e-9)).mean())) if "higher" not in met else float(x.mean())
METS = ["density_jsd", "trip_jsd", "density40_jsd", "density_shift_jsd", "transition_jsd", "range_err", "length_jsd", "diameter_jsd",
        "npoints_jsd", "hour_jsd", "freqpat_f1_higher_better", "rare_recall_higher_better", "nextcell_top5_higher_better"]
table = {f"{m}|{ds}|{e}": {"n": len(rs), **{mt: gm(rs, mt) for mt in METS}} for (m, ds, e), rs in src.items()}
# secondary Holm family (two-sided), eps 1, Traj-PE primary vs PrivTrace fixed L1
fam = []
for ds in DS:
    a, b = src.get(("TrajPE:primary", ds, "eps1"), []), src.get(("PrivTrace_fixedL1", ds, "eps1"), [])
    for mt in METS[2:]:
        x = np.array([r[mt] for r in a if r.get(mt) is not None], float); y = np.array([r[mt] for r in b if r.get(mt) is not None], float)
        if len(x) < 2 or len(y) < 2: continue
        if "higher" not in mt: x, y = np.log(np.maximum(x, 1e-9)), np.log(np.maximum(y, 1e-9))
        t, p = stats.ttest_ind(x, y, equal_var=False); fam.append(dict(ds=ds, metric=mt, diff=float(x.mean() - y.mean()), p=float(p)))
order = sorted(range(len(fam)), key=lambda i: fam[i]["p"]); prev = 0
for r, i in enumerate(order):
    adj = min(1.0, max(prev, (len(fam) - r) * fam[i]["p"])); prev = adj; fam[i]["p_holm"] = adj
    fam[i]["better"] = ("TrajPE" if fam[i]["diff"] < 0 else "PrivTrace") if "higher" not in fam[i]["metric"] else ("TrajPE" if fam[i]["diff"] > 0 else "PrivTrace")
json.dump({"table": table, "secondary_family": fam}, open(R + "summary.json", "w"), indent=1)
L = ["# Results summary (geometric means of 10 runs; errors lower is better)\n"]
for e in ("eps1", "eps0.5", "eps2", "eps4", "eps0"):
    keys = sorted({k.split("|")[0] for k in table if k.endswith("|" + e)})
    if not keys: continue
    L.append(f"\n## {e}  (density / trip)\n\n| method | " + " | ".join(DS) + " |\n|---|" + "---|" * len(DS))
    for m in keys:
        cells = []
        for ds in DS:
            t = table.get(f"{m}|{ds}|{e}")
            cells.append("" if not t or t["density_jsd"] is None else f"{t['density_jsd']:.3f} / {t['trip_jsd']:.3f} ({t['n']})")
        L.append(f"| {m} | " + " | ".join(cells) + " |")
sig = [f for f in fam if f["p_holm"] < 0.05]
L.append(f"\n## Secondary family (eps 1, Traj-PE vs PrivTrace fixed L1, two-sided, Holm over {len(fam)} tests)\n")
L.append(f"Significant: {len(sig)}; Traj-PE better in {sum(f['better']=='TrajPE' for f in sig)}, PrivTrace better in {sum(f['better']=='PrivTrace' for f in sig)}.\n")
for f in sorted(fam, key=lambda f: (f["ds"], f["metric"])):
    L.append(f"- {f['ds']} {f['metric']}: better {f['better']}, Holm p {f['p_holm']:.2g}")
open(R + "summary.md", "w").write("\n".join(L) + "\n"); print("\n".join(L[:60]))

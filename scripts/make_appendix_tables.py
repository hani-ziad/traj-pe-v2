"""Revision 1: full appendix tables from results/summary.json: every method at every privacy level (app_eps.tex),
every prior (voted release, prior alone and data-independent control; app_priors.tex) and the 50 secondary tests
(app_secondary.tex)."""
import json
P = "/home/claude/traj-pe-v2/paper/"; S = json.load(open("/home/claude/traj-pe-v2/results/summary.json")); t = S["table"]
DS = ["stockholm", "austin", "sf", "la", "beijing"]; NM = {"stockholm": "Sto", "austin": "Aus", "sf": "SF", "la": "LA", "beijing": "Bei"}
def cell(k, ds, e):
    v = t.get(f"{k}|{ds}|{e}")
    return "--" if not v or v.get("density_jsd") is None else f"{v['density_jsd']:.3f} / {v['trip_jsd']:.3f}"
# 1. all privacy levels
meth = [("Traj-PE", "TrajPE:primary"), ("PrivTrace, fixed $L_1$", "PrivTrace_fixedL1"), ("PrivTrace, default", "PrivTrace_default"), ("PrivTrace, tuned", "PrivTrace_tuned"),
        ("AdaTrace", "AdaTrace"), ("DP Markov", "DPMarkov"), ("LDPTrace (local)", "LDPTrace"), ("DP-VAE$^\\dagger$", "DPVAE"), ("DPTraj-PM$^\\dagger$", "DPTrajPM")]
L = ["\\section[\\appendixname~\\thesection]{All Privacy Levels}\\label{app:eps}",
     "\\begin{table}[H]\\caption{Density / trip error at every privacy level (geometric means of 10 runs). Central-DP baselines run at $0.95\\,\\varepsilon$ after the $0.05\\,\\varepsilon$ noisy count; LDPTrace runs at $\\varepsilon$ under local DP. $^\\dagger$ Exploratory, added after the frozen plan.\\label{tab:eps}}\\centering\\scriptsize",
     "\\begin{tabular}{ll" + "c" * 5 + "}\\toprule", "$\\varepsilon$ & Method & " + " & ".join(NM[d] for d in DS) + " \\\\ \\midrule"]
for e in ("0.5", "1", "2", "4"):
    for i, (lab, k) in enumerate(meth):
        L.append((e if i == 0 else "") + " & " + lab + " & " + " & ".join(cell(k, d, "eps" + e) for d in DS) + " \\\\")
    L.append("\\midrule" if e != "4" else "")
L += ["\\bottomrule\\end{tabular}\\end{table}"]
open(P + "app_eps.tex", "w").write("\n".join(L) + "\n")
# 2. every prior
rows = [("Primary (union of rep 1)", "TrajPE:primary", "TrajPE:prioronly", "TrajPE:nodata_primary")]
for f in ("claude", "gemini", "deepseek"):
    rows.append((f"{f.capitalize()}, named rep 1", f"TrajPE:fam_{f}_1", f"TrajPE:prioronly_fam_{f}_1", None))
    for r in (2, 3): rows.append((f"{f.capitalize()}, named rep {r}", f"TrajPE:fam_{f}_{r}", None, None))
for f in ("claude", "gemini", "deepseek"):
    rows.append((f"{f.capitalize()}, hidden name", f"TrajPE:hidden_{f}", f"TrajPE:prioronly_hidden_{f}", "TrajPE:nodata_hidden_claude" if f == "claude" else None))
rows.append(("Other city's prior", "TrajPE:swap", "TrajPE:prioronly_swap", None))
for f in ("claude", "gemini"):
    rows.append((f"{f.capitalize()}, hidden, moved 12 km", f"TrajPE:prior_hiddenshift_{f}", f"TrajPE:prioronly_hiddenshift_{f}", None))
rows.append(("Uniform-prior start (no model)", "TrajPE:prior_uniform", "TrajPE:prioronly_uniform", None))
L = ["\\section[\\appendixname~\\thesection]{Every Prior}\\label{app:priors}",
     "\\begin{table}[H]\\caption{Density / trip error at $\\varepsilon = 1$ for every prior: Traj-PE's release (V), the prior alone with one round of the model-free edit and no data (P) and Traj-PE run on uniform random days in place of the private half, the prior kept (U, random-data control). Geometric means of 10 runs.\\label{tab:priors}}\\centering\\scriptsize",
     "\\begin{tabular}{ll" + "c" * 5 + "}\\toprule", "Prior & & " + " & ".join(NM[d] for d in DS) + " \\\\ \\midrule"]
for lab, kv, kp, ku in rows:
    L.append(f"{lab} & V & " + " & ".join(cell(kv, d, "eps1") for d in DS) + " \\\\")
    if kp: L.append(" & P & " + " & ".join(cell(kp, d, "eps0") for d in DS) + " \\\\")
    if ku: L.append(" & U & " + " & ".join(cell(ku, d, "eps1") for d in DS) + " \\\\")
L += ["\\bottomrule\\end{tabular}\\end{table}"]
open(P + "app_priors.tex", "w").write("\n".join(L) + "\n")
# 3. secondary tests
names = {"density40_jsd": "density, $40 \\times 40$", "density_shift_jsd": "density, shifted grid", "transition_jsd": "transitions", "range_err": "range queries",
         "length_jsd": "trip length", "diameter_jsd": "diameter", "npoints_jsd": "points per day", "freqpat_f1_higher_better": "frequent patterns (F1)",
         "rare_recall_higher_better": "rare-cell recall", "nextcell_top5_higher_better": "next-cell top-5"}
fam = S["secondary_family"]
L = ["\\section[\\appendixname~\\thesection]{Secondary Tests}\\label{app:secondary}",
     "\\begin{table}[H]\\caption{The 50 secondary tests at $\\varepsilon = 1$ (Traj-PE vs the comparator, two-sided Welch, on log errors for error metrics and on raw values for F1, recall and accuracy; Holm over all 50). Entry: the better method (T = Traj-PE, P = PrivTrace) and the Holm-adjusted $p$; n.s. = $p \\ge 0.05$. The hour error is not tested because PrivTrace writes no times. As in Table~\\ref{tab:primary}, the $p$-values describe run-to-run randomness for this split and these priors.\\label{tab:secondary}}\\centering\\scriptsize",
     "\\begin{tabular}{l" + "c" * 5 + "}\\toprule", "Outcome & " + " & ".join(NM[d] for d in DS) + " \\\\ \\midrule"]
for m, lab in names.items():
    cells = []
    for d in DS:
        f = next((x for x in fam if x["ds"] == d and x["metric"] == m), None)
        cells.append("--" if not f else ("n.s." if f["p_holm"] >= 0.05 else f"{f['better'][0]} {f['p_holm']:.0e}".replace("e-0", "e-")))
    L.append(lab + " & " + " & ".join(cells) + " \\\\")
L += ["\\bottomrule\\end{tabular}\\end{table}"]
open(P + "app_secondary.tex", "w").write("\n".join(L) + "\n"); print("ok")
# 4. raw secondary values and dispersion (revision 2)
import numpy as np, os
R = "/home/claude/traj-pe-v2/results/"
lab2 = dict(names); lab2["hour_jsd"] = "hour error"
L = ["\\section[\\appendixname~\\thesection]{Secondary Values and Dispersion}\\label{app:raw}",
     "\\begin{table}[H]\\caption{Secondary outcomes at $\\varepsilon = 1$: Traj-PE / prior alone / comparator (geometric means of 10 runs for errors, means for F1, recall and accuracy; -- where a method writes no times).\\label{tab:raw}}\\centering\\tiny",
     "\\begin{tabular}{l" + "c" * 5 + "}\\toprule", "Outcome & " + " & ".join(NM[d] for d in DS) + " \\\\ \\midrule"]
for m in list(names) + ["hour_jsd"]:
    cells = []
    for d in DS:
        vals = []
        for k, e in (("TrajPE:primary", "eps1"), ("TrajPE:prioronly", "eps0"), ("PrivTrace_fixedL1", "eps1")):
            v = t.get(f"{k}|{d}|{e}", {}).get(m); vals.append("--" if v is None else f"{v:.2f}")
        cells.append(" / ".join(vals))
    L.append(lab2[m] + " & " + " & ".join(cells) + " \\\\")
L += ["\\bottomrule\\end{tabular}\\end{table}"]
def runs(f, ds, m, e, met):
    d = json.load(open(R + f)); return np.array([v[met] for k, v in d.items() if k.startswith(ds + "|") and f"|eps{e}|" in k and (m is None or f"|{m}|" in k) and met in v])
sp = json.load(open(R + "splits_analysis.json"))
L += ["\\begin{table}[H]\\caption{Dispersion at $\\varepsilon = 1$: standard deviation over the 10 runs of the frozen split (Traj-PE / comparator) and range of the split-level geometric means over the six splits (Traj-PE).\\label{tab:sd}}\\centering\\scriptsize",
      "\\begin{tabular}{l" + "c" * 5 + "}\\toprule", " & " + " & ".join(NM[d] for d in DS) + " \\\\ \\midrule"]
for met, lab in (("density_jsd", "density"), ("trip_jsd", "trip")):
    L.append(f"SD of {lab} error & " + " & ".join(f"{runs('trajpe_primary.json', d, None, '1', met).std(ddof=1):.3f} / {runs('baselines_pt.json', d, 'PrivTrace_fixedL1', '1', met).std(ddof=1):.3f}" for d in DS) + " \\\\")
    rng_ = []
    for d in DS:
        gms = []
        for K in range(6):
            f = "trajpe_primary.json" if K == 0 else f"trajpe_split{K}.json"; x = runs(f, d, None, "1", met); gms.append(float(np.exp(np.log(x).mean())))
        rng_.append(f"{min(gms):.3f}--{max(gms):.3f}")
    L.append(f"{lab.capitalize()} error over splits & " + " & ".join(rng_) + " \\\\")
L += ["\\bottomrule\\end{tabular}\\end{table}"]
open(P + "app_raw.tex", "w").write("\n".join(L) + "\n"); print("raw ok")

"""Writes paper/app_results.tex (all methods at eps = 1) from results/summary.json."""
import json
t = json.load(open("/home/claude/traj-pe-v2/results/summary.json"))["table"]
DS = ["stockholm", "austin", "sf", "la", "beijing"]; names = {"stockholm": "Sto", "austin": "Aus", "sf": "SF", "la": "LA", "beijing": "Bei"}
rows = [("Traj-PE (primary prior)", "TrajPE:primary"), ("Prior only, no data", "TrajPE:prioronly"), ("Traj-PE, hidden-name prior (Claude)", "TrajPE:hidden_claude"),
        ("Traj-PE, other city's prior", "TrajPE:swap"), ("Traj-PE, one day per person$^\\dagger$", "TrajPE:oneday"), ("PrivTrace, fixed $4 \\times 4$ grid (comparator)", "PrivTrace_fixedL1"),
        ("PrivTrace, default", "PrivTrace_default"), ("PrivTrace, tuned", "PrivTrace_tuned"), ("AdaTrace", "AdaTrace"), ("DP Markov", "DPMarkov"),
        ("LDPTrace (local DP)", "LDPTrace"), ("DP-VAE (DP-SGD)$^\\dagger$", "DPVAE"), ("DPTraj-PM$^\\dagger$", "DPTrajPM"), ("Traj-PE, land-aware edits$^\\dagger$", "TrajPE:landaware"), ("Sampling reference", "TrajPE:floor")]
out = ["\\section[\\appendixname~\\thesection]{All Results at $\\varepsilon = 1$}\\label{app:all}",
       "\\begin{table}[H]\\caption{Density / trip error at $\\varepsilon = 1$ (geometric means of 10 runs; references without budget in italics; $^\\dagger$ exploratory, added after the frozen plan).\\label{tab:all}}\\centering\\scriptsize",
       "\\begin{tabular}{l" + "c" * 5 + "}\\toprule", "Method & " + " & ".join(names[d] for d in DS) + " \\\\ \\midrule"]
for lab, k in rows:
    cells = []
    for d in DS:
        e = "eps0" if k in ("TrajPE:prioronly", "TrajPE:floor") else "eps1"; v = t.get(f"{k}|{d}|{e}")
        cells.append("--" if not v else f"{v['density_jsd']:.3f} / {v['trip_jsd']:.3f}")
    out.append((f"\\textit{{{lab}}}" if k in ("TrajPE:prioronly", "TrajPE:floor") else lab) + " & " + " & ".join(cells) + " \\\\")
import numpy as np
mx = json.load(open("/home/claude/traj-pe-v2/results/prior_mix.json"))
gm = lambda ds, k, m: float(np.exp(np.mean([np.log(mx[f"{ds}|{k}|eps1|s{s}"][m]) for s in range(10)])))
for lab, k in [("PrivTrace + named prior, 25\\% prior$^\\dagger$", "mix_primary_0.25"), ("PrivTrace + named prior, 50\\% prior$^\\dagger$", "mix_primary_0.5"), ("PrivTrace + named prior, 75\\% prior$^\\dagger$", "mix_primary_0.75"),
               ("PrivTrace + hidden-name prior, 50\\% prior$^\\dagger$", "mix_hidden_claude_0.5")]:
    out.append(lab + " & " + " & ".join(f"{gm(d, k, 'density_jsd'):.3f} / {gm(d, k, 'trip_jsd'):.3f}" for d in DS) + " \\\\")
out += ["\\bottomrule\\end{tabular}\\end{table}"]
open("/home/claude/traj-pe-v2/paper/app_results.tex", "w").write("\n".join(out) + "\n")

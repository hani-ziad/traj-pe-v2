"""Writes paper/app_results.tex (all methods at eps = 1) from results/summary.json."""
import json
t = json.load(open("/home/claude/traj-pe-v2/results/summary.json"))["table"]
DS = ["stockholm", "austin", "sf", "la", "beijing"]; names = {"stockholm": "Sto", "austin": "Aus", "sf": "SF", "la": "LA", "beijing": "Bei"}
rows = [("Traj-PE (primary prior)", "TrajPE:primary"), ("Prior only, no data", "TrajPE:prioronly"), ("Traj-PE, hidden-name prior (Claude)", "TrajPE:hidden_claude"),
        ("Traj-PE, other city's prior", "TrajPE:swap"), ("Traj-PE, one day per person", "TrajPE:oneday"), ("PrivTrace, fixed $L_1 = 4$ (comparator)", "PrivTrace_fixedL1"),
        ("PrivTrace, default", "PrivTrace_default"), ("PrivTrace, tuned", "PrivTrace_tuned"), ("AdaTrace", "AdaTrace"), ("DP Markov", "DPMarkov"),
        ("LDPTrace (local DP)", "LDPTrace"), ("DP-VAE (DP-SGD)$^\\dagger$", "DPVAE"), ("DPTraj-PM$^\\dagger$", "DPTrajPM"), ("Traj-PE, land-aware edits$^\\dagger$", "TrajPE:landaware"), ("Sampling reference", "TrajPE:floor")]
out = ["\\section[\\appendixname~\\thesection]{All Results at $\\varepsilon = 1$}\\label{app:all}",
       "\\begin{table}[H]\\caption{Density / trip error at $\\varepsilon = 1$ (geometric means of 10 runs; references without budget in italics; $^\\dagger$ added after the second review round, exploratory).\\label{tab:all}}\\centering\\scriptsize",
       "\\begin{tabular}{l" + "c" * 5 + "}\\toprule", "Method & " + " & ".join(names[d] for d in DS) + " \\\\ \\midrule"]
for lab, k in rows:
    cells = []
    for d in DS:
        e = "eps0" if k in ("TrajPE:prioronly", "TrajPE:floor") else "eps1"; v = t.get(f"{k}|{d}|{e}")
        cells.append("--" if not v else f"{v['density_jsd']:.3f} / {v['trip_jsd']:.3f}")
    out.append((f"\\textit{{{lab}}}" if k in ("TrajPE:prioronly", "TrajPE:floor") else lab) + " & " + " & ".join(cells) + " \\\\")
out += ["\\bottomrule\\end{tabular}\\end{table}"]
open("/home/claude/traj-pe-v2/paper/app_results.tex", "w").write("\n".join(out) + "\n")

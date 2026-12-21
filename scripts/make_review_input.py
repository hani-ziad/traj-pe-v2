"""Builds paper/REVIEW_INPUT_v2.txt: reviewer instructions + the full manuscript source (abstract, body, appendices)."""
P = "/home/claude/traj-pe-v2/paper/"
head = """You are a hostile but fair reviewer for ISPRS International Journal of Geo-Information (MDPI). Review the manuscript below (LaTeX source; the MDPI wrapper is left out). The study is a PRE-REGISTERED, held-out re-test of a method from an earlier exploratory paper; the earlier paper's reviewers asked for (1) a test planned in advance, (2) data from new providers, (3) equal assumptions for baselines, (4) independent priors from more than one model family, (5) scoring on data the method never saw, (6) road-aware / deep baselines and PrivTrace at all privacy levels, (7) an audit where the candidate count varies.
Please give: (a) a recommendation (accept / minor / major / reject) with confidence; (b) the weaknesses ranked by how likely each is to get the paper rejected; (c) for each, what exactly would fix it; (d) whether the earlier reviewers' concerns (1)-(7) are now addressed; (e) any claim not supported by the numbers given, any internal inconsistency, any missing analysis. Be specific and brief.

=== MANUSCRIPT ===
"""
txt = head + open(P + "abstract.tex").read() + "\n" + open(P + "body.tex").read()
for f in ("app_prompts", "app_prereg", "app_dev", "app_results", "app_eps", "app_priors", "app_secondary", "app_raw"): txt += "\n" + open(P + f + ".tex").read()
txt = txt.replace("\\input{fig_maps_v2}", "[Figure 1: density maps of one run in Stockholm and Los Angeles: reference half, Traj-PE, prior alone, PrivTrace; generated from results/maps_v2.json]")
open(P + "REVIEW_INPUT_v2.txt", "w").write(txt); print(len(txt), "chars")

"""Builds paper/REVIEW_INPUT_v2.txt: reviewer instructions + the full manuscript source (abstract, body, appendices)."""
P = "/home/claude/traj-pe-v2/paper/"
head = """You are a strict but fair reviewer for MDPI Applied Sciences (Q2), which judges technical soundness and clarity more than novelty. Review the manuscript below (LaTeX source; the MDPI wrapper is left out). Title: "Is the Language Model Doing the Work? A Frozen-Protocol Test of LLM-Seeded Private Evolution for Trajectory Data".
Please give: (a) a recommendation (accept / minor / major / reject) with confidence 1-5; (b) the weaknesses ranked by how likely each is to get the paper rejected at this journal; (c) for each, what exactly would fix it; (d) any claim not supported by the numbers given, any internal inconsistency, any unclear writing; (e) whether the framing (the model prior does much of the work) is supported. Be specific and brief."""
txt = head + open(P + "abstract.tex").read() + "\n" + open(P + "body.tex").read()
for f in ("app_prompts", "app_prereg", "app_dev", "app_results", "app_eps", "app_priors", "app_secondary", "app_raw", "app_settings"): txt += "\n" + open(P + f + ".tex").read()
txt = txt.replace("\\input{fig_maps_v2}", "[Figure 1: density maps of one run in Stockholm and Los Angeles: reference half, Traj-PE, prior alone, PrivTrace; generated from results/maps_v2.json]")
open(P + "REVIEW_INPUT_v2.txt", "w").write(txt); print(len(txt), "chars")

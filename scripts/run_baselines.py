"""Baselines on the held-out data (plan sections 6 and 8). usage: python3 scripts/run_baselines.py GROUP EPS [EPS...]
GROUP 'pt' = the three PrivTrace configurations (run alone: PrivTrace shares files between runs);
GROUP 'other' = AdaTrace, DP-Markov, LDPTrace. 10 runs per method x dataset x eps; resumable.
Results: results/baselines_<GROUP>.json, one record per run with primary and secondary metrics vs the reference half."""
import sys, os, json, time, pickle, traceback, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import baselines as B, metrics as M
DATA = "/home/claude/v2/data"; DSETS = ["stockholm", "austin", "sf", "la", "beijing"]
group, EPS = sys.argv[1], [float(e) for e in sys.argv[2:]]
OUT = f"/home/claude/traj-pe-v2/results/baselines_{group}.json"
res = json.load(open(OUT)) if os.path.exists(OUT) else {}
def save(): json.dump(res, open(OUT + ".tmp", "w")); os.replace(OUT + ".tmp", OUT)
SPLIT = int(group[5:]) if group.startswith("split") else None      # splitK: comparator only, person split seed 20261221 + K (exploratory)
METHODS = {"pt": ["PrivTrace_fixedL1", "PrivTrace_default", "PrivTrace_tuned"], "other": ["AdaTrace", "DPMarkov", "LDPTrace"], "deep": ["DPVAE", "DPTrajPM"], "markovfix": [None, "DPMarkov"]}.get(group, ["PrivTrace_fixedL1"])
for e in EPS:
    for s in range(10):
        for ds in DSETS:
            d = pickle.load(open(f"{DATA}/{ds}.pkl", "rb"))
            if SPLIT is not None:
                ppl = sorted(set(d["uid"])); g2 = np.random.default_rng(20261221 + SPLIT)
                pv = set(np.array(ppl)[g2.permutation(len(ppl))[: len(ppl) // 2]].tolist()); d["split"] = ["private" if u in pv else "reference" for u in d["uid"]]
            P = [t for t, sp in zip(d["trajs"], d["split"]) if sp == "private"]; U = [u for u, sp in zip(d["uid"], d["split"]) if sp == "private"]
            R = [t for t, sp in zip(d["trajs"], d["split"]) if sp == "reference"]
            one = B.one_day_per_person(P, U, np.random.default_rng(20261221 + s)); n_people = len(one)
            for mi, m in enumerate(METHODS):
                if m is None: continue      # keeps the seed index of the original group
                key = f"{ds}|{m}|eps{e:g}|s{s}"
                if key in res and ('error' not in res[key] or res[key].get('tries', 1) >= 3): continue
                tries = res.get(key, {}).get('tries', 0) + 1 if key in res else 1
                rng = np.random.default_rng([2027000 + s, 7 + mi])
                n_hat, n_out, e_m = B.noisy_size(n_people, e, rng)
                xy = [t[:, :2] for t in one]; t0 = time.time()
                try:
                    if m.startswith("PrivTrace"): syn = B.privtrace(xy, e_m, n_out, m.split("_")[1])
                    elif m == "AdaTrace": syn = B.adatrace(xy, e_m, n_out, rng)
                    elif m == "LDPTrace": syn = B.ldptrace(xy, e, n_out, 2027000 + s, rng)   # local DP: own model, full eps
                    elif m == "DPMarkov" and group == "markovfix": syn = B.dp_markov_fixed(one, e_m, rng, n_out)
                    elif m == "DPMarkov": syn = B.dp_markov(one, e_m, n_out, rng)
                    elif m == "DPVAE": syn = B.dp_vae(one, e_m, n_out, 2027000 + s)
                    elif m == "DPTrajPM": syn = B.dptraj_pm(xy, e_m, n_out, 2027000 + s, rng)
                    syn = [np.c_[t[:, :2], t[:, 2] if t.shape[1] > 2 else np.full(len(t), 12.0)] for t in syn if len(t) >= 1]
                    r = M.primary(R, syn); r.update(M.secondary(R, syn))
                    if all(t.shape[1] == 3 for t in syn) and m not in ("DPMarkov", "DPVAE"): r["hour_jsd"] = None    # no times written
                    r.update(n_hat=n_hat, n_out=len(syn), sec=time.time() - t0)
                except Exception as ex:
                    r = {"error": repr(ex)[-300:]}; traceback.print_exc()
                r["tries"] = tries
                res[key] = r; save(); print(key, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in ("density_jsd", "trip_jsd", "sec", "error")}, flush=True)
print("ALL DONE")

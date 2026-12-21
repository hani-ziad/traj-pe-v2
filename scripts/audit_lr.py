"""Revision 3 (exploratory): the worst-case white-box audit of scripts/audit_worst.py with the exact log-likelihood
ratio as the attack statistic (Laplace parts as before; each vote round adds (2o - 1) / (2 sigma^2), o = noisy count
of the canary's candidate) and 10x more runs. Same neighbours and seeds scheme; threshold on the first half,
95% Clopper-Pearson bound on the second half. usage: AUDIT_N=2500 python3 scripts/audit_lr.py N MODE PART | merge MODE"""
import sys, os, json, numpy as np
sys.argv_saved = list(sys.argv); sys.argv = sys.argv[:1]
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import audit_worst as A
sys.argv = sys.argv_saved
TP = A.TP
def trial(has, seed, mode):
    f = {"bug": 2, "bug10": 10}.get(mode, 1)
    TP.sigma_for = (lambda e, dl=TP.DELTA, T=5: A._sig(e, dl, T) / f) if f > 1 else A._sig
    g = np.random.default_rng(seed); priv = [A.base_day] * A.N_BASE; uid = list(range(A.N_BASE))
    h0 = A.hours_hist(priv, [1.0] * A.N_BASE); h1 = h0 + A.hours_hist([A.can], [1.0])
    if has: priv = priv + [A.can]; uid = uid + ["CANARY"]
    A.calls.clear(); L = A.Listen(g); syn, info = TP.run(priv, uid, A.prior, A.EPS, L)
    (bs, ns), (bh, nzh) = L.laplaces[0], L.laplaces[1]; nh = info["n_hat"]
    stat = (abs(nh - A.N_BASE) - abs(nh - (A.N_BASE + 1))) / bs if nh > 100 else 0.0
    noisy_h = (h1 if has else h0) + nzh; stat += float((np.abs(noisy_h - h0) - np.abs(noisy_h - h1)).sum() / bh)
    sigma = TP.sigma_for(info["eps_votes"], TP.DELTA, info["T"])
    for (a, Ecand), z in zip(A.calls[-info["T"]:], L.normals[-info["T"]:]):
        j = int(A._near(A.Ec, Ecand)[0]); o = (float(a[A.N_BASE] == j) if has else 0.0) + z[j]
        stat += (2 * o - 1) / (2 * sigma ** 2)
    return stat
SFX = "_lr" + A.SFX
if __name__ == "__main__":
    R = A.R
    if sys.argv[1] == "merge":
        mode = sys.argv[2]; P = [np.load(R + f"audit_worst_{mode}{SFX}_p{k}.npz") for k in (0, 1)]
        pos = np.r_[P[0]["pos"], P[1]["pos"]]; neg = np.r_[P[0]["neg"], P[1]["neg"]]
        h = len(pos) // 2; grid = np.quantile(np.r_[pos[:h], neg[:h]], np.linspace(0.5, 0.9995, 400))
        t = max(grid, key=lambda t: A.bound_at(pos[:h], neg[:h], t)[0]); lb, tp, fp = A.bound_at(pos[h:], neg[h:], t)
        res = {"mode": mode, "statistic": "exact log-likelihood ratio", "n_base": A.N_BASE, "claimed": A.EPS, "runs_per_arm": len(pos), "evaluation_runs": len(pos) - h, "threshold": float(t), "tp": tp, "fp": fp, "lower_bound_95": lb}
        print(res); json.dump(res, open(R + f"audit_worst_{mode}{SFX}.json", "w"), indent=1); sys.exit()
    N, mode, part = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); half = N // 2; idx = range(part * half, (part + 1) * half)
    P = [trial(1, 17 * 10 ** 6 + i, mode) for i in idx]; Q = [trial(0, 18 * 10 ** 6 + i, mode) for i in idx]
    np.savez(R + f"audit_worst_{mode}{SFX}_p{part}.npz", pos=np.array(P), neg=np.array(Q)); print("part done", mode, part, flush=True)

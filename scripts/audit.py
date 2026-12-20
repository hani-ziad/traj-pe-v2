"""Plan section 9: end-to-end white-box audit of the frozen v2 mechanism (size step, vote rounds AND hour calibration)
at a size where the candidate count follows n_hat. Neighbours: 2500 persons from the Austin PRIVATE half (all their
days, weights 1/k_u) without / with one extra person whose two days are planted in a corner (weights 1/2 each).
The attacker sees every noisy vote count before thresholding, the released n_hat and the noisy hour histogram, and
sums the log-likelihood-ratio statistics of all three. Threshold chosen on the first half of the runs, 95% Clopper-
Pearson bound (delta subtracted) on the second half.
usage: python3 scripts/audit.py N EPS PART   (PART 0/1 split the runs);  python3 scripts/audit.py merge EPS"""
import sys, os, json, pickle, numpy as np
from scipy.stats import beta
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import trajpe as TP, priors as PR
R = "/home/claude/traj-pe-v2/results/"
d = pickle.load(open("/home/claude/v2/data/austin.pkl", "rb"))
T_all = [t for t, s in zip(d["trajs"], d["split"]) if s == "private"]; U_all = np.array([u for u, s in zip(d["uid"], d["split"]) if s == "private"])
people = np.unique(U_all); prior = PR.primary("austin")
can = [np.array([[28.0, 28.0, 3.0], [28.5, 27.5, 3.5], [27.6, 28.2, 4.0]]), np.array([[28.2, 27.8, 2.5], [27.8, 28.4, 4.5]])]
Ec = TP.embed(can)
calls = []; _near = TP.nearest
def listen(Ep, Ecand, *a, **k):
    r = _near(Ep, Ecand, *a, **k); calls.append((r, Ecand)); return r
TP.nearest = listen
class Listen:
    def __init__(self, g): self.g, self.normals, self.laplaces = g, [], []
    def normal(self, loc=0.0, scale=1.0, size=None):
        x = self.g.normal(loc, scale, size)
        if isinstance(size, (int, np.integer)) and size >= 50: self.normals.append(x)   # vote noise only (m >= 50; edits use <= 13)
        return x
    def laplace(self, loc=0.0, scale=1.0, size=None):
        x = self.g.laplace(loc, scale, size); self.laplaces.append((scale, x)); return x
    def __getattr__(self, k): return getattr(self.g, k)
def hours_hist(T, w):
    h = np.zeros(24)
    for t, wi in zip(T, w): np.add.at(h, (t[:12, 2] % 24).astype(int), wi)
    return h
def trial(eps, has, seed, n=2500):
    g = np.random.default_rng(seed); pick = set(g.choice(people, n, replace=False).tolist())
    idx = [i for i, u in enumerate(U_all) if u in pick]; priv = [T_all[i] for i in idx]; uid = list(U_all[idx])
    w0, _ = TP.person_weights(uid); h0 = hours_hist(priv, w0); h1 = h0 + hours_hist(can, [0.5, 0.5])
    n_traj = len(priv)
    if has: priv = priv + can; uid = uid + ["CANARY", "CANARY"]
    calls.clear(); L = Listen(g); syn, info = TP.run(priv, uid, prior, eps, L)
    (bs, ns), (bh, nzh) = L.laplaces[0], L.laplaces[1]          # size noise, hour noise (in this order)
    nh = info["n_hat"]; stat = (abs(nh - n) - abs(nh - (n + 1))) / bs if nh > 100 else 0.0
    noisy_h = (h1 if has else h0) + nzh; stat += float((np.abs(noisy_h - h0) - np.abs(noisy_h - h1)).sum() / bh)
    sigma = TP.sigma_for(info["eps_votes"], TP.DELTA, info["T"])
    for (a, Ecand), z in zip(calls[-info["T"]:], L.normals[-info["T"]:]):
        j = int(_near(Ec[:1], Ecand)[0]); extra = sum(0.5 for i in range(n_traj, len(a)) if a[i] == j) if has else 0.0
        stat += (extra + z[j]) / sigma
    return stat, info["m"]
def bound_at(pos, neg, t, delta=1e-5, a=0.05):
    tp, fp = int((pos > t).sum()), int((neg > t).sum())
    lo = beta.ppf(a / 2, tp, len(pos) - tp + 1) if tp > 0 else 0.0
    hi = beta.ppf(1 - a / 2, fp + 1, len(neg) - fp) if fp < len(neg) else 1.0
    return float(np.log((lo - delta) / hi)) if lo - delta > 0 else 0.0, tp, fp
if __name__ == "__main__":
    if sys.argv[1] == "merge":
        eps = float(sys.argv[2]); P = [np.load(R + f"audit_eps{eps:g}_p{k}.npz") for k in (0, 1)]
        pos = np.r_[P[0]["pos"], P[1]["pos"]]; neg = np.r_[P[0]["neg"], P[1]["neg"]]; m = np.r_[P[0]["m"], P[1]["m"]]
        h = len(pos) // 2; grid = np.quantile(np.r_[pos[:h], neg[:h]], np.linspace(0.5, 0.999, 200))
        t = max(grid, key=lambda t: bound_at(pos[:h], neg[:h], t)[0]); lb, tp, fp = bound_at(pos[h:], neg[h:], t)
        res = {"claimed": eps, "n_persons": 2500, "runs_per_arm": len(pos), "evaluation_runs": len(pos) - h, "threshold": float(t),
               "tp": tp, "fp": fp, "lower_bound_95": lb, "m_min": int(m.min()), "m_max": int(m.max())}
        print(res); json.dump(res, open(R + f"audit_eps{eps:g}.json", "w"), indent=1); sys.exit()
    N, eps, part = int(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]); half = N // 2
    idx = range(part * half, (part + 1) * half)
    P = [trial(eps, 1, 5 * 10 ** 6 + i) for i in idx]; Q = [trial(eps, 0, 6 * 10 ** 6 + i) for i in idx]
    np.savez(R + f"audit_eps{eps:g}_p{part}.npz", pos=np.array([p[0] for p in P]), neg=np.array([q[0] for q in Q]),
             m=np.array([p[1] for p in P] + [q[1] for q in Q])); print("part done", part, flush=True)

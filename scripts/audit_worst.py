"""Revision 1 (exploratory, asked by both reviewers): a stronger audit and a positive control.
Neighbours: 2500 identical copies of one ordinary Austin day (far from the canary) without / with ONE extra person who
has ONE day of 12 points packed into one hour, placed exactly on a candidate of the prior (weight 1). The attacker sees
every noisy vote count before thresholding, n_hat and the noisy hour histogram (white box), as in scripts/audit.py.
'bug' / 'bug10' = positive controls: the vote noise is divided by 2 or by 10, which breaks the eps = 1 claim; a
powerful enough audit reports a lower bound above 1. Threshold on the first half of the runs, 95% Clopper-Pearson bound on the second half.
usage: python3 scripts/audit_worst.py N MODE PART (MODE ok|bug|bug10; PART 0/1);  python3 scripts/audit_worst.py merge MODE"""
import sys, os, json, pickle, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import trajpe as TP, priors as PR
from scipy.stats import beta
R = "/home/claude/traj-pe-v2/results/"; EPS = 1.0; N_BASE = int(os.environ.get("AUDIT_N", "2500"))
SFX = "" if N_BASE == 2500 else f"_n{N_BASE}"     # AUDIT_N=800: the size where the small-signal rule switches between 1 and 5 rounds (revision 2)
prior = PR.primary("austin")
d = pickle.load(open("/home/claude/v2/data/austin.pkl", "rb"))
base_day = next(t for t, s in zip(d["trajs"], d["split"]) if s == "private" and len(t) >= 3 and t[0, 0] < -10 and t[0, 1] < -10)
pick = prior[int(np.argmax([np.linalg.norm(p[:, :2].mean(0) - base_day[:, :2].mean(0)) for p in prior]))]   # the prior day farthest from the base day
can = np.c_[np.repeat(pick[:1, :2], 12, 0) + np.linspace(0, 0.05, 12)[:, None], np.full(12, 3.5)]          # 12 points, one place, one hour
Ec = TP.embed([can])
calls = []; _near = TP.nearest
def listen(Ep, Ecand, *a, **k):
    r = _near(Ep, Ecand, *a, **k); calls.append((r, Ecand)); return r
TP.nearest = listen
_sig = TP.sigma_for
class Listen:
    def __init__(self, g): self.g, self.normals, self.laplaces = g, [], []
    def normal(self, loc=0.0, scale=1.0, size=None):
        x = self.g.normal(loc, scale, size)
        if isinstance(size, (int, np.integer)) and size >= 50: self.normals.append(x)
        return x
    def laplace(self, loc=0.0, scale=1.0, size=None):
        x = self.g.laplace(loc, scale, size); self.laplaces.append((scale, x)); return x
    def __getattr__(self, k): return getattr(self.g, k)
def hours_hist(T, w):
    h = np.zeros(24)
    for t, wi in zip(T, w): np.add.at(h, (t[:12, 2] % 24).astype(int), wi)
    return h
def trial(has, seed, mode):
    f = {"bug": 2, "bug10": 10}.get(mode, 1)
    TP.sigma_for = (lambda e, dl=TP.DELTA, T=5: _sig(e, dl, T) / f) if f > 1 else _sig
    g = np.random.default_rng(seed); priv = [base_day] * N_BASE; uid = list(range(N_BASE))
    h0 = hours_hist(priv, [1.0] * N_BASE); h1 = h0 + hours_hist([can], [1.0])
    if has: priv = priv + [can]; uid = uid + ["CANARY"]
    calls.clear(); L = Listen(g); syn, info = TP.run(priv, uid, prior, EPS, L)
    (bs, ns), (bh, nzh) = L.laplaces[0], L.laplaces[1]; nh = info["n_hat"]
    stat = (abs(nh - N_BASE) - abs(nh - (N_BASE + 1))) / bs if nh > 100 else 0.0
    noisy_h = (h1 if has else h0) + nzh; stat += float((np.abs(noisy_h - h0) - np.abs(noisy_h - h1)).sum() / bh)
    sigma = TP.sigma_for(info["eps_votes"], TP.DELTA, info["T"])
    for (a, Ecand), z in zip(calls[-info["T"]:], L.normals[-info["T"]:]):
        j = int(_near(Ec, Ecand)[0]); extra = float(a[N_BASE] == j) if has else 0.0
        stat += (extra + z[j]) / sigma
    return stat
def bound_at(pos, neg, t, delta=1e-5, a=0.05):
    tp, fp = int((pos > t).sum()), int((neg > t).sum())
    lo = beta.ppf(a / 2, tp, len(pos) - tp + 1) if tp > 0 else 0.0
    hi = beta.ppf(1 - a / 2, fp + 1, len(neg) - fp) if fp < len(neg) else 1.0
    return float(np.log((lo - delta) / hi)) if lo - delta > 0 else 0.0, tp, fp
if __name__ == "__main__":
    if sys.argv[1] == "merge":
        mode = sys.argv[2]; P = [np.load(R + f"audit_worst_{mode}{SFX}_p{k}.npz") for k in (0, 1)]
        pos = np.r_[P[0]["pos"], P[1]["pos"]]; neg = np.r_[P[0]["neg"], P[1]["neg"]]
        h = len(pos) // 2; grid = np.quantile(np.r_[pos[:h], neg[:h]], np.linspace(0.5, 0.9995, 300))
        t = max(grid, key=lambda t: bound_at(pos[:h], neg[:h], t)[0]); lb, tp, fp = bound_at(pos[h:], neg[h:], t)
        res = {"mode": mode, "n_base": N_BASE, "claimed": EPS, "runs_per_arm": len(pos), "evaluation_runs": len(pos) - h, "threshold": float(t), "tp": tp, "fp": fp, "lower_bound_95": lb}
        print(res); json.dump(res, open(R + f"audit_worst_{mode}{SFX}.json", "w"), indent=1); sys.exit()
    N, mode, part = int(sys.argv[1]), sys.argv[2], int(sys.argv[3]); half = N // 2; idx = range(part * half, (part + 1) * half)
    P = [trial(1, 7 * 10 ** 6 + i, mode) for i in idx]; Q = [trial(0, 8 * 10 ** 6 + i, mode) for i in idx]
    np.savez(R + f"audit_worst_{mode}{SFX}_p{part}.npz", pos=np.array(P), neg=np.array(Q)); print("part done", mode, part, flush=True)

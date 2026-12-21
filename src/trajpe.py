"""Traj-PE v2: the frozen method of PREREGISTRATION.md section 5, in one file.

A trajectory is a float array [x_km, y_km, local_hour] with x, y in [-BOX, BOX]. A person may have several
trajectories; each gets weight 1/k_u, so adding or removing one person changes every vote histogram by at
most 1 (L1 and L2) and the hour histogram by at most 12 (L1, after the 12-point cut).

Budget for a total eps (with hour calibration, the default):
  hours  0.10 eps  Laplace hour histogram, scale 12 / (0.1 eps)
  size   0.05 * 0.90 eps   n_hat = max(100, round(n + Lap(1 / (0.045 eps))))   (n = number of persons)
  votes  0.95 * 0.90 eps   T Gaussian rounds, composed with the analytic Gaussian mechanism, delta = 1e-5
Without hour calibration the size and vote steps get 0.05 eps and 0.95 eps (as in v1: Lap(20/eps)).
"""
import numpy as np
from scipy.stats import norm
from scipy.optimize import brentq

BOX = 30.0
DELTA = 1e-5

# ---------------- privacy accounting ----------------
def delta_of(sigma, eps):
    """delta of the Gaussian mechanism with L2 sensitivity 1 and noise sigma (Balle & Wang 2018)."""
    return norm.cdf(0.5 / sigma - eps * sigma) - np.exp(eps) * norm.cdf(-0.5 / sigma - eps * sigma)

def sigma_for(eps, delta=DELTA, T=5):
    """Per-round noise so that T rounds together are (eps, delta)-DP: sigma_round = sqrt(T) * sigma_eff."""
    s_eff = brentq(lambda s: delta_of(s, eps) - delta, 1e-4, 1e4)
    return s_eff * np.sqrt(T)

def ncand(n): return int(min(2000, max(200, n // 10)))

def small_signal(n_hat, eps_votes, delta=DELTA, thr=150):
    """(T, m): the small-signal rule; uses only n_hat and public settings."""
    s5 = sigma_for(eps_votes, delta, 5)
    if n_hat / s5 >= thr: return 5, ncand(n_hat)
    s1 = sigma_for(eps_votes, delta, 1)
    return 1, int(np.clip(n_hat / s1, 50, ncand(n_hat)))

# ---------------- embedding, nearest candidate, edits (as v1) ----------------
def embed(T, K=6):
    E = np.zeros((len(T), 3 * K + 3))
    for i, t in enumerate(T):
        idx = np.linspace(0, len(t) - 1, K)
        lo = np.floor(idx).astype(int); hi = np.minimum(lo + 1, len(t) - 1); w = (idx - lo)[:, None]
        r = t[lo] * (1 - w) + t[hi] * w
        E[i, :K] = r[:, 0] / 5.0; E[i, K:2 * K] = r[:, 1] / 5.0; E[i, 2 * K:3 * K] = r[:, 2] / 4.0
        E[i, -1] = len(t) / 2.0
        E[i, -2] = np.linalg.norm(np.diff(t[:, :2], axis=0), axis=1).sum() / 5.0
        E[i, -3] = np.sqrt(((t[:, None, :2] - t[None, :, :2]) ** 2).sum(-1)).max() / 5.0
    return E

def nearest(Ep, Ec, step=20000):
    c2 = (Ec ** 2).sum(1)[None]
    return np.concatenate([((Ep[i:i + step] ** 2).sum(1)[:, None] - 2 * Ep[i:i + step] @ Ec.T + c2).argmin(1)
                           for i in range(0, len(Ep), step)])

def vary(t, rng, s_km, s_h):
    """Model-free edit: shift the whole day or one place; small per-stop jitter; maybe drop or add a stop."""
    t = t.copy()
    if rng.random() < 0.5:
        t[:, :2] += rng.normal(0, s_km, 2)
    else:
        j = rng.integers(len(t))
        same = np.linalg.norm(t[:, :2] - t[j, :2], axis=1) < 0.7
        t[same, :2] += rng.normal(0, 2 * s_km, 2)
    t[:, :2] += rng.normal(0, 0.15, t[:, :2].shape)
    t[:, 2] += rng.normal(0, s_h / 2) + rng.normal(0, 0.3, len(t))
    u = rng.random()
    if u < 0.12 and len(t) > 3:
        t = np.delete(t, rng.integers(len(t)), 0)
    elif u < 0.24 and len(t) < 12:
        j = rng.integers(len(t)); new = t[j] + np.r_[rng.normal(0, 0.4, 2), rng.normal(0, 1.0)]
        t = np.insert(t, j + 1, new, 0)
    t[:, :2] = np.clip(t[:, :2], -BOX, BOX); t[:, 2] = np.clip(t[:, 2], 0, 23.99)
    return t[np.argsort(t[:, 2], kind="stable")]

def person_weights(uid):
    """weight 1/k_u for each trajectory of person u."""
    u, inv, cnt = np.unique(np.asarray(uid), return_inverse=True, return_counts=True)
    return 1.0 / cnt[inv], len(u)

# ---------------- the mechanism ----------------
def vote_rounds(Ep, w, prior, eps_votes, rng, T, m, n_out, s_km=(3.0, 0.8), s_h=(1.5, 0.5), log=None):
    sigma = sigma_for(eps_votes, DELTA, T)
    cand = [prior[i] for i in rng.integers(len(prior), size=m)]
    for r in range(T):
        votes = np.bincount(nearest(Ep, embed(cand)), weights=w, minlength=m)
        noisy = np.maximum(votes + rng.normal(0, sigma, m) - sigma, 0)      # threshold at one sigma
        if noisy.sum() <= 0: noisy[:] = 1
        p = noisy / noisy.sum()
        if T == 1: sk, sh = s_km[0], s_h[0] * 0.5                           # single round: first-round sizes (3 km, 0.75 h)
        else:
            f = r / (T - 1); sk = s_km[0] * (1 - f) + s_km[1] * f; sh = s_h[0] * (1 - f) + s_h[1] * f
        last = r == T - 1
        pick = rng.choice(m, size=n_out if last else m, p=p)
        if log is not None: log.append(dict(round=r, sigma=float(sigma), m=m, pmax=float(p.max())))
        new = [vary(cand[i], rng, sk, sh) for i in pick]
        if last: return new
        cand = new

def hour_calibrate(priv, w, syn, eps_h, rng):
    """DP hour histogram (12-point cut, weight 1/k_u per point, Laplace 12/eps_h), then monotone mapping."""
    real = np.zeros(24)
    for t, wi in zip(priv, w):
        np.add.at(real, (t[:12, 2] % 24).astype(int), wi)
    noisy = np.maximum(real + rng.laplace(0, 12 / eps_h, 24), 0)
    if noisy.sum() <= 0: return syn
    cdf = np.r_[0, np.cumsum(noisy) / noisy.sum()]
    H = np.concatenate([t[:, 2] for t in syn])
    u = (np.argsort(np.argsort(H, kind="stable"), kind="stable") + 0.5) / len(H)
    newH = np.interp(u, cdf, np.arange(25)); out, k = [], 0
    for t in syn:
        t = t.copy(); t[:, 2] = np.clip(np.sort(newH[k:k + len(t)]), 0, 23.99); k += len(t); out.append(t)
    return out

def run(priv, uid, prior, eps, rng, hour_cal=True, out_cap=5000, log=None):
    """Release synthetic trajectories under person-level (eps, 1e-5)-DP. Returns (release, info)."""
    w, n = person_weights(uid)
    eps_a = 0.9 * eps if hour_cal else eps
    n_hat = max(100, int(round(n + rng.laplace(0, 1 / (0.05 * eps_a)))))
    eps_v = 0.95 * eps_a
    T, m = small_signal(n_hat, eps_v)
    n_out = min(n_hat, out_cap)
    syn = vote_rounds(embed(priv), w, prior, eps_v, rng, T, m, n_out, log=log)
    if hour_cal: syn = hour_calibrate(priv, w, syn, 0.1 * eps, rng)
    return syn, dict(n_hat=n_hat, T=T, m=m, n_out=n_out, eps_votes=eps_v)

def prior_only(prior, n_out, rng):
    """Reference arm: the prior with the last-round edit, no data used."""
    return [vary(prior[i], rng, 0.8, 0.5) for i in rng.integers(len(prior), size=n_out)]

# ---------------- pure-DP variant (revision 2, exploratory; as in v1) ----------------
def run_pure(priv, uid, prior, eps, rng, hour_cal=True, out_cap=5000):
    """Pure eps-DP: Laplace noise of scale T/eps_v in each of T rounds (L1 sensitivity 1), threshold one scale b;
    size and hours as in run(). Basic composition gives eps in total."""
    w, n = person_weights(uid)
    eps_a = 0.9 * eps if hour_cal else eps
    n_hat = max(100, int(round(n + rng.laplace(0, 1 / (0.05 * eps_a))))); eps_v = 0.95 * eps_a
    T = 5; m = ncand(n_hat); n_out = min(n_hat, out_cap); b = T / eps_v
    Ep = embed(priv); cand = [prior[i] for i in rng.integers(len(prior), size=m)]
    for r in range(T):
        votes = np.bincount(nearest(Ep, embed(cand)), weights=w, minlength=m)
        noisy = np.maximum(votes + rng.laplace(0, b, m) - b, 0)
        if noisy.sum() <= 0: noisy[:] = 1
        f = r / (T - 1); sk = 3.0 * (1 - f) + 0.8 * f; sh = 1.5 * (1 - f) + 0.5 * f
        last = r == T - 1; pick = rng.choice(m, size=n_out if last else m, p=noisy / noisy.sum())
        new = [vary(cand[i], rng, sk, sh) for i in pick]
        if last: cand = new; break
        cand = new
    syn = hour_calibrate(priv, w, cand, 0.1 * eps, rng) if hour_cal else cand
    return syn, dict(n_hat=n_hat, T=T, m=m, n_out=n_out, eps_votes=eps_v)

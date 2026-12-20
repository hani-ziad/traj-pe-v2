"""Privacy unit tests for src/trajpe.py (plan sections 5 and 9). Run: python3 src/test_privacy.py"""
import numpy as np
import trajpe as P

rng = np.random.default_rng(12345)

def rand_traj(g):
    L = g.integers(2, 15)
    return np.c_[g.uniform(-30, 30, (L, 2)), np.sort(g.uniform(0, 24, L))]

# 1. person weights 1/k_u: removing a person moves the vote histogram by <= 1 (L1, L2); replacing, <= sqrt(2) (L2)
w1 = w2 = wr = 0.0
for _ in range(300):
    k = rng.integers(1, 9, 60); owner = np.repeat(np.arange(60), k)
    T = [rand_traj(rng) for _ in range(k.sum())]; w, n = P.person_weights(owner); assert n == 60
    E = P.embed(T); C = P.embed([rand_traj(rng) for _ in range(50)])
    h = np.bincount(P.nearest(E, C), weights=w, minlength=50)
    u, v = rng.integers(60, size=2); keep = owner != u
    h2 = np.bincount(P.nearest(E[keep], C), weights=w[keep], minlength=50)
    d = h - h2; w1 = max(w1, np.abs(d).sum()); w2 = max(w2, np.sqrt((d ** 2).sum()))
    h3 = np.bincount(P.nearest(np.r_[E[keep], E[owner == v]], C), weights=np.r_[w[keep], w[owner == v]], minlength=50)
    wr = max(wr, np.sqrt(((h - h3) ** 2).sum()))
assert w1 <= 1 + 1e-9 and w2 <= 1 + 1e-9 and wr <= np.sqrt(2) + 1e-9, (w1, w2, wr)
print("1. vote sensitivity: L1 %.3f, L2 %.3f (remove), L2 %.3f (replace)  OK" % (w1, w2, wr))

# 2. analytic Gaussian: T rounds at sigma compose to (eps, 1e-5)
for e in (0.1, 0.5, 1.0, 4.0):
    for T in (1, 5):
        s = P.sigma_for(e, 1e-5, T); assert abs(P.delta_of(s / np.sqrt(T), e) - 1e-5) < 1e-7
print("2. analytic Gaussian calibration  OK")

# 3. budget split and size step, with and without hour calibration
seen = {}
real_vr = P.vote_rounds
def spy(Ep, w, prior, eps_v, g, T, m, n_out, **kw):
    seen.update(eps_v=eps_v, T=T, m=m, n_out=n_out); return [prior[0]] * n_out
P.vote_rounds = spy
priv = [rand_traj(rng) for _ in range(3000)]; uid = np.arange(3000)
for hc, ev in ((True, 0.9 * 0.95), (False, 0.95)):
    noise = []
    for i in range(3000):
        g = np.random.default_rng(i); _, info = P.run(priv, uid, [priv[0]], 1.0, g, hour_cal=hc)
        assert abs(seen["eps_v"] - ev) < 1e-12 and seen["n_out"] == min(info["n_hat"], 5000)
        assert (seen["T"], seen["m"]) == P.small_signal(info["n_hat"], ev)
        noise.append(info["n_hat"] - 3000)
    b = np.mean(np.abs(noise)); want = 1 / (0.05 * (0.9 if hc else 1.0))
    assert abs(b - want) < 0.1 * want, (b, want)
    print("3. budget split (hour_cal=%s): votes %.3f eps, size noise scale %.1f (expected %.1f)  OK" % (hc, ev, b, want))
P.vote_rounds = real_vr

# 4. small-signal rule
for n, e in ((500, 0.855), (1000, 0.855), (3000, 0.855), (30000, 0.855), (3000, 0.2)):
    T, m = P.small_signal(n, e); s5, s1 = P.sigma_for(e, 1e-5, 5), P.sigma_for(e, 1e-5, 1)
    if n / s5 < 150: assert T == 1 and m == int(np.clip(n / s1, 50, P.ncand(n)))
    else: assert T == 5 and m == P.ncand(n)
print("4. small-signal rule  OK")

# 5. hour histogram: removing a person moves it by <= 12 in L1 (12-point cut, weights 1/k_u)
worst = 0.0
def hours_hist(T, w):
    h = np.zeros(24)
    for t, wi in zip(T, w): np.add.at(h, (t[:12, 2] % 24).astype(int), wi)
    return h
for _ in range(300):
    k = rng.integers(1, 6, 30); owner = np.repeat(np.arange(30), k); T = [rand_traj(rng) for _ in range(k.sum())]
    w, _ = P.person_weights(owner); u = rng.integers(30); keep = owner != u
    d = hours_hist(T, w) - hours_hist([t for t, kk in zip(T, keep) if kk], w[keep]); worst = max(worst, np.abs(d).sum())
assert worst <= 12 + 1e-9, worst
import inspect; src = inspect.getsource(P.hour_calibrate); assert "t[:12, 2]" in src and "12 / eps_h" in src
print("5. hour histogram sensitivity %.2f <= 12, Laplace scale 12/eps_h  OK" % worst)
print("ALL TESTS PASSED")

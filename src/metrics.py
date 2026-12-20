"""Outcomes of PREREGISTRATION.md section 7. Every metric compares a release with the REFERENCE half.
Errors are Jensen-Shannon divergences (base 2; 0 = identical, 1 = disjoint) unless the name says otherwise."""
import numpy as np
from collections import Counter

BOX = 30.0

def cells(t, G=20, shift=0.0):
    c = np.clip(((t[:, :2] + BOX + shift) / (2 * BOX) * G).astype(int), 0, G - 1)
    return c[:, 0] * G + c[:, 1]

def jsd(p, q):
    p = np.asarray(p, float); q = np.asarray(q, float)
    p = p / max(p.sum(), 1e-12); q = q / max(q.sum(), 1e-12); m = (p + q) / 2
    def kl(a, b):
        k = a > 0
        return float((a[k] * np.log2(a[k] / b[k])).sum())
    return 0.5 * kl(p, m) + 0.5 * kl(q, m)

def _hist(keys, size):
    h = np.zeros(size)
    for k, v in Counter(keys).items(): h[k] = v
    return h

def density(T, G=20, shift=0.0): return _hist([c for t in T for c in cells(t, G, shift)], G * G)

def trips(T, G=20):
    return Counter(int(c[0]) * G * G + int(c[-1]) for c in (cells(t, G) for t in T))

def moves(T, G=20):
    c = Counter()
    for t in T:
        cs = cells(t, G)
        for a, b in zip(cs[:-1], cs[1:]):
            if a != b: c[int(a) * G * G + int(b)] += 1
    return c

def _jsd_counters(a, b):
    keys = sorted(set(a) | set(b))
    if not keys: return 0.0
    return jsd([a.get(k, 0) for k in keys], [b.get(k, 0) for k in keys])

def lengths(T):   return np.array([np.linalg.norm(np.diff(t[:, :2], axis=0), axis=1).sum() for t in T])
def diameters(T): return np.array([np.sqrt(((t[:, None, :2] - t[None, :, :2]) ** 2).sum(-1)).max() for t in T])
def npoints(T):   return np.array([len(t) for t in T])
def hours(T):     return np.concatenate([t[:, 2] for t in T]) % 24
def _binned(a, b, bins): return jsd(np.histogram(a, bins)[0], np.histogram(b, bins)[0])

def range_queries(rng_seed=20261221, n=200):
    g = np.random.default_rng(rng_seed); Q = []
    for _ in range(n):
        w, h = g.uniform(2, 20, 2); x0 = g.uniform(-BOX, BOX - w); y0 = g.uniform(-BOX, BOX - h)
        Q.append((x0, x0 + w, y0, y0 + h))
    return Q
QUERIES = range_queries()

def range_error(ref, syn):
    P = np.concatenate([t[:, :2] for t in ref]); S = np.concatenate([t[:, :2] for t in syn])
    errs = []; b = 0.001 * len(P)
    for x0, x1, y0, y1 in QUERIES:
        a = ((P[:, 0] >= x0) & (P[:, 0] < x1) & (P[:, 1] >= y0) & (P[:, 1] < y1)).sum()
        s = ((S[:, 0] >= x0) & (S[:, 0] < x1) & (S[:, 1] >= y0) & (S[:, 1] < y1)).sum() * len(P) / len(S)
        errs.append(abs(a - s) / max(a, b))
    return float(np.mean(errs))

def freq_patterns(T, G=20, k=100):
    c = Counter()
    for t in T:
        cs = cells(t, G); c.update(set(zip(cs[:-1].tolist(), cs[1:].tolist())))
    return {p for p, _ in c.most_common(k)}

def next_cell_top5(train, test, G=20):
    """First-order model fitted on the release, scored on the reference half (higher is better)."""
    nxt = {}
    for a, b in moves(train, G).items(): nxt.setdefault(a // (G * G), Counter())[a % (G * G)] = b
    top = {a: [k for k, _ in c.most_common(5)] for a, c in nxt.items()}
    hit = tot = 0
    for t in test:
        cs = cells(t, G)
        for a, b in zip(cs[:-1], cs[1:]):
            if a == b: continue
            tot += 1; hit += b in top.get(int(a), [])
    return hit / max(tot, 1)

def primary(ref, syn):
    return {"density_jsd": jsd(density(ref), density(syn)), "trip_jsd": _jsd_counters(trips(ref), trips(syn))}

def secondary(ref, syn):
    r = {}
    r["density40_jsd"] = jsd(density(ref, 40), density(syn, 40))
    r["density_shift_jsd"] = jsd(density(ref, 20, 1.5), density(syn, 20, 1.5))
    r["transition_jsd"] = _jsd_counters(moves(ref), moves(syn))
    r["range_err"] = range_error(ref, syn)
    r["length_jsd"] = _binned(lengths(ref), lengths(syn), np.linspace(0, 80, 41))
    r["diameter_jsd"] = _binned(diameters(ref), diameters(syn), np.linspace(0, 60, 31))
    r["npoints_jsd"] = _binned(npoints(ref), npoints(syn), np.arange(0.5, 14.5))
    r["hour_jsd"] = _binned(hours(ref), hours(syn), np.arange(0, 25))
    a, b = freq_patterns(ref), freq_patterns(syn)
    r["freqpat_f1_higher_better"] = 2 * len(a & b) / max(len(a) + len(b), 1)
    dr, ds = density(ref), density(syn); vis = np.flatnonzero(dr > 0); rare = vis[dr[vis] <= np.median(dr[vis])]
    r["rare_recall_higher_better"] = float((ds[rare] > 0).mean()) if len(rare) else 1.0
    r["nextcell_top5_higher_better"] = next_cell_top5(syn, ref)
    return r

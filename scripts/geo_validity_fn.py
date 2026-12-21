"""Water share helper shared by the geographic-validity scripts (same as in scripts/geo_validity.py)."""
import math, numpy as np, os, sys
from global_land_mask import globe
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src"))
import priors as PR
def water(T, ds):
    lat0, lon0 = PR.CENTRE[ds]; P = np.concatenate([t[:, :2] for t in T])
    lat = lat0 + P[:, 1] / 111.2; lon = lon0 + P[:, 0] / (111.2 * math.cos(math.radians(lat0)))
    return float(1 - globe.is_land(lat, lon).mean())

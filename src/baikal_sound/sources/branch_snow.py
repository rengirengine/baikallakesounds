"""Snow sliding off branches, heard as a rustle and then a soft landing in sync with the bursts in the picture."""
from ..constants import C_AIR, SR
from ..dsp import bp, dist_lp, env, lp
from ..stem import Stem


def branch_snow(ctx):
    lis, rng = ctx.listener, ctx.rng
    stem = Stem('branch')
    count = 0
    for tb, pb in ctx.scene.branch_snow:
        g, pan, dist = lis.spatial_at(tb, pb, 25.0)
        if g < 0.08:
            continue
        n1 = int(0.5 * SR)
        rustle = bp(rng.standard_normal(n1), 1500, 6000) * env(n1, 0.01, 0.16) * 0.5 \
            + bp(rng.standard_normal(n1), 400, 1500) * env(n1, 0.02, 0.25) * 0.4
        stem.put(dist_lp(rustle, dist, 30.0), tb + dist / C_AIR, pan, g)
        n2 = int(0.6 * SR)
        land = lp(rng.standard_normal(n2), 350) * env(n2, 0.008, 0.09) * 2.0 \
            + bp(rng.standard_normal(n2), 1500, 5000) * env(n2, 0.005, 0.25) * 0.3
        stem.put(dist_lp(land, dist, 30.0), tb + rng.uniform(0.8, 1.1) + dist / C_AIR, pan, g)
        count += 1
    ctx.info['branch_whumps'] = count
    return stem

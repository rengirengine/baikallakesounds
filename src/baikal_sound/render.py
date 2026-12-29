"""Render pipeline. The stems are built in order, mixed and summarized in a report."""
from dataclasses import dataclass, field

import numpy as np

from .constants import SR
from .context import RenderContext
from .dsp import db, rms
from .mix import GROUPS, MIX_ORDER, group, mix
from .sources import BUILD_ORDER

DEFAULT_SEED = 505


@dataclass
class Soundtrack:
    L: np.ndarray
    R: np.ndarray
    stems: dict                     # leveled dry Stem objects by name
    info: dict = field(default_factory=dict)

    def stereo(self):
        return np.stack([self.L, self.R], 1)

    def group(self, name):
        """Return the dry sum ``(L, R)`` of the stem group ``name``, either 'train' or 'branch'."""
        return group(self.stems, GROUPS[name])

    def report(self):
        """Return a text report of event counts, horn timing and levels per time window."""
        i = self.info
        lines = [f"joint hits {i['joint_hits']}, branch whumps {i['branch_whumps']}, ice ticks {i['ice_ticks']}, "
                 f"max curvature {i['max_curvature']:.5f} (R {1 / max(i['max_curvature'], 1e-9):.0f} m)",
                 f"gear mesh {i['gear_mesh_hz']:.1f} Hz, typhon at {i['t_horn']:.2f}s "
                 f"(closest pass {i['t_close']:.2f}s, {i['d_close']:.0f} m)"]
        mx = self.stereo()
        for a, b in ((0, 2), (2, 7), (7, 12), (12, 17), (17, 22), (22, 26), (26, 30)):
            seg = mx[int(a * SR):int(b * SR)]
            lines.append(f'{a:5.1f}-{b:5.1f}s  rms {db(rms(seg)):6.1f} dBFS  peak {db(np.abs(seg).max()):6.1f}')
        for st in self.stems.values():
            lines.append(f'  {st.name:8s} rms 0-7 {db(st.rms(0.5, 7)):6.1f}  12-24 {db(st.rms(12, 24)):6.1f}  '
                         f'24-30 {db(st.rms(24, 29.5)):6.1f}  peak {db(st.peak()):6.1f}')
        return '\n'.join(lines)


def build_stems(ctx, log=None):
    """Run the builders in ``BUILD_ORDER`` and return a dictionary of stems by name. The builders share one random stream."""
    stems = {}
    for name, build in BUILD_ORDER:
        if log:
            log(f'  {name}')
        stems[name] = build(ctx)
    return stems


def render(scene=None, seed=DEFAULT_SEED, log=None):
    """Render the soundtrack. The result is deterministic for a given scene and seed."""
    ctx = RenderContext.create(scene, seed)
    stems = build_stems(ctx, log=log)
    L, R = mix(stems, ctx.windows)
    return Soundtrack(L, R, {n: stems[n] for n in MIX_ORDER}, dict(ctx.info))

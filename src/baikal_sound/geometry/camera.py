"""The camera path, which is where the listener is.

The camera is keyed relative to the moving train: each key row gives how far behind
the locomotive's front the camera stands, how far toward the lake, how high, and
where it looks. Columns are interpolated with PCHIP (smooth, no overshoot).
"""
from dataclasses import dataclass, field

import numpy as np
from scipy.interpolate import PchipInterpolator

# t (s), back (m behind the loco front; negative = ahead), lateral (toward the lake),
# height, lead (look-at point behind the front), lift (look-at height above the rails + 2.5 m)
KEYS = (
    (0.0, -170.0, 250.0, 70.0, 50.0, 26.0),
    (7.0, -70.0, 125.0, 44.0, 38.0, 8.0),
    (13.0, -16.0, 48.0, 23.0, 16.0, 0.0),
    (18.0, 10.0, 27.0, 12.5, 10.0, 2.0),
    (23.0, 34.0, 34.0, 11.0, 26.0, 8.0),
    (26.8, 95.0, 34.0, 24.0, -60.0, 5.0),
    (30.5, 190.0, 60.0, 72.0, -300.0, 55.0),
)
COLUMNS = ('t', 'back', 'lateral', 'height', 'lead', 'lift')


@dataclass
class CameraPath:
    """Camera eye and look-at point as functions of time, following a train on ``track``.

    ``front(t)`` is the arc length of the locomotive's front coupler at time t.
    """
    track: object
    s0: float                       # loco front at t = 0 (arc length, m)
    speed: float                    # train speed (m/s)
    keys: tuple = KEYS
    _curves: dict = field(init=False, repr=False)

    def __post_init__(self):
        ts = np.array([k[0] for k in self.keys])
        self._curves = {name: PchipInterpolator(ts, np.array([k[i] for k in self.keys]))
                        for i, name in enumerate(COLUMNS) if i}

    def front(self, t):
        return self.s0 + self.speed * t

    def column(self, name, t):
        """One keyed column ('back', 'lateral', 'height', 'lead', 'lift') at time(s) t."""
        return self._curves[name](t)

    def eye_target(self, t):
        """Eye and look-at positions, each (n, 3), at times ``t`` (n,)."""
        t = np.asarray(t, float)
        back, lat, hgt, lead, lift = (self.column(c, t) for c in COLUMNS[1:])
        sf = self.front(t)
        sc = sf - back
        # a smoothed track direction around the camera's station
        tdir = np.mean([self.track.tangent(sc + d) for d in (-30, -15, 0, 15, 30)], axis=0)
        tdir[..., 1] = 0
        tdir /= np.linalg.norm(tdir, axis=-1, keepdims=True)
        side = np.stack([-tdir[..., 2], np.zeros_like(tdir[..., 0]), tdir[..., 0]], -1)
        up = np.zeros_like(side)
        up[..., 1] = hgt
        eye = self.track.pos(sc) - side * lat[..., None] + up
        target = self.track.pos(sf - lead)
        target[..., 1] += 2.5 + lift
        return eye, target

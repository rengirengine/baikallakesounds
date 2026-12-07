"""The railway along the south shore: a centreline in the xz plane, parametrised by arc length.

World axes: x runs east along the shore, y is up, +z is inland (south); the lake is on -z.
"""
import numpy as np
from scipy.spatial import cKDTree

TRACK_Y = 3.0               # top of the track shelf (m)
RAIL_TOP = TRACK_Y + 0.62   # height of the rail heads (m)


def z_track(x):
    """The shore line the track follows: z (m) as a function of x (m)."""
    return 85.0 * np.sin((x + 40.0) / 140.0) + 10.0 * np.sin(x / 57.0 + 1.0)


class Track:
    """Arc-length parametrised track centreline at rail-top height."""

    def __init__(self, x0=-3200.0, x1=3200.0, samples=90000, z_of_x=z_track, height=RAIL_TOP):
        xs = np.linspace(x0, x1, samples)
        zs = z_of_x(xs)
        seg = np.hypot(np.diff(xs), np.diff(zs))
        s = np.concatenate([[0], np.cumsum(seg)])
        self.height = height
        self.s_tab = s
        self.x_tab, self.z_tab = xs, zs
        self.length = s[-1]
        self.kd = cKDTree(np.stack([xs[::10], zs[::10]], 1))
        self.s_kd = s[::10]

    def s_of_x(self, x):
        """Arc length at the point of the track with this x."""
        return float(np.interp(x, self.x_tab, self.s_tab))

    def pos(self, s):
        """World position(s) (..., 3) at arc length(s) ``s``."""
        x = np.interp(s, self.s_tab, self.x_tab)
        z = np.interp(s, self.s_tab, self.z_tab)
        return np.stack([x, np.full_like(np.asarray(x, float), self.height), z], -1)

    def tangent(self, s):
        """Unit horizontal direction of travel at ``s``."""
        a = self.pos(np.asarray(s) - 0.5)
        b = self.pos(np.asarray(s) + 0.5)
        t = b - a
        t[..., 1] = 0
        return t / np.linalg.norm(t, axis=-1, keepdims=True)

    def frame(self, s):
        """(tangent, side) at ``s``; side points inland (+z) when heading east."""
        t = self.tangent(s)
        side = np.stack([-t[..., 2], np.zeros_like(t[..., 0]), t[..., 0]], -1)
        return t, side

    def curvature(self, s, half_chord=2.0):
        """Curvature (1/m) from the heading change over a short chord."""
        t1 = self.tangent(s - half_chord)
        t2 = self.tangent(s + half_chord)
        a1 = np.arctan2(t1[..., 2], t1[..., 0])
        a2 = np.arctan2(t2[..., 2], t2[..., 0])
        return np.abs(np.angle(np.exp(1j * (a2 - a1)))) / (2 * half_chord)

    def signed_dist(self, X, Z):
        """Distance from the centreline in xz, positive inland (+z side), and the nearest arc length."""
        X, Z = np.asarray(X), np.asarray(Z)
        pts = np.stack([X.ravel(), Z.ravel()], 1)
        d, i = self.kd.query(pts)
        s = self.s_kd[i]
        p = self.pos(s)
        _, side = self.frame(s)
        sign = np.sign((pts[:, 0] - p[:, 0]) * side[:, 0] + (pts[:, 1] - p[:, 2]) * side[:, 2])
        return (d * sign).reshape(X.shape), s.reshape(X.shape)

"""Railway along the south shore, modeled as a centerline in the xz plane and parameterized by arc length.

In world coordinates, x runs east along the shore and y points up. Positive z points
inland to the south, and the lake lies toward negative z.
"""
import numpy as np
from scipy.spatial import cKDTree

TRACK_Y = 3.0               # top of the track shelf (m)
RAIL_TOP = TRACK_Y + 0.62   # height of the rail heads (m)


def z_track(x):
    """Return the z coordinate (m) of the shoreline that the track follows at ``x`` (m)."""
    return 85.0 * np.sin((x + 40.0) / 140.0) + 10.0 * np.sin(x / 57.0 + 1.0)


class Track:
    """Track centerline at rail-top height, parameterized by arc length."""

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
        """Return the arc length at the track point with coordinate ``x``."""
        return float(np.interp(x, self.x_tab, self.s_tab))

    def pos(self, s):
        """Return the world positions, of shape (..., 3), at the arc lengths ``s``."""
        x = np.interp(s, self.s_tab, self.x_tab)
        z = np.interp(s, self.s_tab, self.z_tab)
        return np.stack([x, np.full_like(np.asarray(x, float), self.height), z], -1)

    def tangent(self, s):
        """Return the unit horizontal direction of travel at ``s``."""
        a = self.pos(np.asarray(s) - 0.5)
        b = self.pos(np.asarray(s) + 0.5)
        t = b - a
        t[..., 1] = 0
        return t / np.linalg.norm(t, axis=-1, keepdims=True)

    def frame(self, s):
        """Return ``(tangent, side)`` at ``s``. For eastbound travel, ``side`` points inland toward positive z."""
        t = self.tangent(s)
        side = np.stack([-t[..., 2], np.zeros_like(t[..., 0]), t[..., 0]], -1)
        return t, side

    def curvature(self, s, half_chord=2.0):
        """Return the curvature (1/m), estimated from the change in heading over a short chord."""
        t1 = self.tangent(s - half_chord)
        t2 = self.tangent(s + half_chord)
        a1 = np.arctan2(t1[..., 2], t1[..., 0])
        a2 = np.arctan2(t2[..., 2], t2[..., 0])
        return np.abs(np.angle(np.exp(1j * (a2 - a1)))) / (2 * half_chord)

    def signed_dist(self, X, Z):
        """Return the signed distance from the centerline in the xz plane and the nearest arc length. The distance is positive on the inland side."""
        X, Z = np.asarray(X), np.asarray(Z)
        pts = np.stack([X.ravel(), Z.ravel()], 1)
        d, i = self.kd.query(pts)
        s = self.s_kd[i]
        p = self.pos(s)
        _, side = self.frame(s)
        sign = np.sign((pts[:, 0] - p[:, 0]) * side[:, 0] + (pts[:, 1] - p[:, 2]) * side[:, 2])
        return (d * sign).reshape(X.shape), s.reshape(X.shape)

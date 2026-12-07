"""The travelling wind gust: the one non-periodic gust field shared by the picture and the sound.

In the picture this field bends the trees and streams the drifting snow; in the sound it
drives the wind, the blowing snow and the taiga. This is a float32 NumPy port of the
renderer's ``gust_fn`` (C), so the two stay in step. Values may differ from the compiled
C in the last float32 bit (the renderer is built with -ffast-math).

Gust fronts are blown downwind at about 6.5 m/s. Their spacing and strength vary
(value noise along the wind), and they are warped across the wind.
"""
import numpy as np

F = np.float32
GUST_SPEED = 6.5            # m/s, how fast gust fronts travel downwind


def _hash01(i, seed):
    """Integer hash of (i, seed) to [0, 1) (the renderer's h2f), wrapping in 32 bits."""
    h = i.astype(np.uint32) * np.uint32(374761393) + np.uint32(seed) * np.uint32(668265263)
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
    h ^= h >> np.uint32(16)
    return (h & np.uint32(0xFFFFFF)).astype(F) / F(16777216.0)


def _value_noise_1d(x, seed):
    """Smooth 1-D value noise in [0, 1)."""
    fl = np.floor(x)
    i = fl.astype(np.int64)
    f = x - fl
    u = f * f * (F(3) - F(2) * f)
    return _hash01(i, seed) * (F(1) - u) + _hash01(i + 1, seed) * u


def _smoothstep(e0, e1, x):
    t = np.clip((x - F(e0)) / F(e1 - e0), F(0), F(1))
    return t * t * (F(3) - F(2) * t)


def gust(xz, t, wind):
    """Gust strength in [0, 1] at points ``xz`` (n, 2) and times ``t`` (n,) for a unit
    wind direction ``wind`` = (wx, wz)."""
    xz = np.asarray(xz, F).reshape(-1, 2)
    t = np.broadcast_to(np.asarray(t, F), (len(xz),))
    x, z = xz[:, 0], xz[:, 1]
    wx, wz = F(wind[0]), F(wind[1])
    with np.errstate(over='ignore'):
        along = x * wx + z * wz
        cross = z * wx - x * wz
        xi = along - F(GUST_SPEED) * t
        warp = F(1.1) * _value_noise_1d(cross * F(0.0055) + F(0.37), 7)
        g = (F(0.58) * _value_noise_1d(xi * F(0.0098) + warp, 3)
             + F(0.29) * _value_noise_1d(xi * F(0.026) + F(1.3) * warp + F(4.1), 5)
             + F(0.13) * _value_noise_1d(xi * F(0.061) + F(8.3), 9))
    return _smoothstep(0.30, 0.80, g)

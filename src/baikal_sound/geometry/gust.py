"""Traveling wind gust, the non-periodic gust field shared by the picture and the sound.

The renderer uses this field to bend the trees and to move the drifting snow. In the
sound, the field sets the gain of the wind, the blowing snow and the taiga. This module
is a float32 NumPy port of the renderer's C function ``gust_fn``, which keeps the sound
in sync with the picture. Because the renderer is compiled with -ffast-math, values may
differ from it in the last float32 bit.

Gust fronts travel downwind at about 6.5 m/s. Their spacing and strength follow value
noise along the wind direction. The fronts are also warped across the wind.
"""
import numpy as np

F = np.float32
GUST_SPEED = 6.5            # speed at which gust fronts travel downwind (m/s)


def _hash01(i, seed):
    """Hash ``i`` and ``seed`` to values from 0 up to but excluding 1, with 32-bit wraparound, as the renderer's ``h2f`` does."""
    h = i.astype(np.uint32) * np.uint32(374761393) + np.uint32(seed) * np.uint32(668265263)
    h = (h ^ (h >> np.uint32(13))) * np.uint32(1274126177)
    h ^= h >> np.uint32(16)
    return (h & np.uint32(0xFFFFFF)).astype(F) / F(16777216.0)


def _value_noise_1d(x, seed):
    """Return smooth one-dimensional value noise from 0 up to but excluding 1."""
    fl = np.floor(x)
    i = fl.astype(np.int64)
    f = x - fl
    u = f * f * (F(3) - F(2) * f)
    return _hash01(i, seed) * (F(1) - u) + _hash01(i + 1, seed) * u


def _smoothstep(e0, e1, x):
    t = np.clip((x - F(e0)) / F(e1 - e0), F(0), F(1))
    return t * t * (F(3) - F(2) * t)


def gust(xz, t, wind):
    """Return the gust strength, from 0 to 1, at points ``xz`` of shape (n, 2) and times ``t`` of shape (n,).

    ``wind`` is the unit wind direction ``(wx, wz)``.
    """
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

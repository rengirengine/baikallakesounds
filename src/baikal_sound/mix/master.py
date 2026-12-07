"""Master bus: fades, rumble filter, loudness, lookahead limiter, final peak."""
import math

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d

from ..constants import DURATION, SR, audio_times
from ..dsp import hp, rms, sstep
from ..score import FADE_IN, FADE_OUT

TARGET_RMS_DB = -19.0       # programme RMS (dBFS) over 0.8-29 s, before limiting
CEILING = 0.89              # final peak (-1 dBFS)
HIGHPASS = 25.0             # Hz


def limit(L, R, thr=CEILING, look=0.004, rel=0.12):
    """Stereo-linked lookahead peak limiter (``look`` s lookahead, ``rel`` s release)."""
    a = np.maximum(np.abs(L), np.abs(R))
    w = int(look * SR) * 2 + 1
    gr = 1.0 - np.minimum(1.0, thr / (maximum_filter1d(a, w) + 1e-9))
    k = math.exp(-1 / (rel * SR))
    gr = np.maximum(gr, signal.lfilter([1 - k], [1, -k], gr))
    g = 1.0 - uniform_filter1d(maximum_filter1d(gr, w), w)
    return L * g, R * g


def master(L, R):
    """Fade with the picture, remove sub-rumble, set loudness, limit and normalise the peak."""
    tt = audio_times()
    fade = sstep(tt / FADE_IN) * sstep((DURATION - tt) / FADE_OUT)
    L = hp(L * fade, HIGHPASS)
    R = hp(R * fade, HIGHPASS)
    a, b = int(0.8 * SR), int(29 * SR)
    k = 10 ** (TARGET_RMS_DB / 20) / rms(np.concatenate([L[a:b], R[a:b]]))
    L, R = limit(L * k, R * k)
    pk = max(np.abs(L).max(), np.abs(R).max())
    return L / pk * CEILING, R / pk * CEILING

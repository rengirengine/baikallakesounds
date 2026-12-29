"""Master bus processing with fades, a rumble filter, loudness, a lookahead limiter and the final peak."""
import math

import numpy as np
from scipy import signal
from scipy.ndimage import maximum_filter1d, uniform_filter1d

from ..constants import DURATION, SR, audio_times
from ..dsp import hp, rms, sstep
from ..score import FADE_IN, FADE_OUT

TARGET_RMS_DB = -19.0       # program RMS (dBFS) from 0.8 to 29 s, before limiting
CEILING = 0.89              # final peak (minus 1 dBFS)
HIGHPASS = 25.0             # rumble high-pass cutoff (Hz)


def limit(L, R, thr=CEILING, look=0.004, rel=0.12):
    """Apply a stereo-linked peak limiter with ``look`` seconds of lookahead and ``rel`` seconds of release."""
    a = np.maximum(np.abs(L), np.abs(R))
    w = int(look * SR) * 2 + 1
    gr = 1.0 - np.minimum(1.0, thr / (maximum_filter1d(a, w) + 1e-9))
    k = math.exp(-1 / (rel * SR))
    gr = np.maximum(gr, signal.lfilter([1 - k], [1, -k], gr))
    g = 1.0 - uniform_filter1d(maximum_filter1d(gr, w), w)
    return L * g, R * g


def master(L, R):
    """Fade with the picture, remove rumble, set the loudness, limit and normalize the peak."""
    tt = audio_times()
    fade = sstep(tt / FADE_IN) * sstep((DURATION - tt) / FADE_OUT)
    L = hp(L * fade, HIGHPASS)
    R = hp(R * fade, HIGHPASS)
    a, b = int(0.8 * SR), int(29 * SR)
    k = 10 ** (TARGET_RMS_DB / 20) / rms(np.concatenate([L[a:b], R[a:b]]))
    L, R = limit(L * k, R * k)
    pk = max(np.abs(L).max(), np.abs(R).max())
    return L / pk * CEILING, R / pk * CEILING

"""Envelopes, smooth steps and seeded noise generators."""
import numpy as np
from scipy import signal

from ..constants import CONTROL_RATE, CONTROL_TIMES, N, SR
from .filters import lp
from .levels import unit


def env(n, att, dec):
    """Return an envelope with a linear attack of ``att`` seconds followed by an exponential decay with time constant ``dec``."""
    t = np.arange(n) / SR
    return np.minimum(1.0, t / max(att, 1e-5)) * np.exp(-np.maximum(0.0, t - att) / dec)


def sstep(x):
    """Return the smoothstep of ``x`` after clamping it to the interval from 0 to 1."""
    x = np.clip(x, 0.0, 1.0)
    return x * x * (3 - 2 * x)


def pink(n, seed, tilt=1.0):
    """Return noise whose power falls as ``1 / f ** tilt``, scaled to unit RMS."""
    r = np.random.default_rng(seed)
    X = np.fft.rfft(r.standard_normal(n))
    f = np.fft.rfftfreq(n, 1.0 / SR)
    f[0] = f[1]
    X /= f ** (tilt / 2)
    y = np.fft.irfft(X, n)
    return unit(y - y.mean())


def lfo(cut, seed, n=len(CONTROL_TIMES), fs=CONTROL_RATE):
    """Return smooth random modulation at control rate, peak-normalized to the range from minus 1 to 1."""
    r = np.random.default_rng(seed)
    y = signal.sosfiltfilt(signal.butter(2, cut, fs=fs, output='sos'), r.standard_normal(n + 600))[300:300 + n]
    return y / (np.abs(y).max() + 1e-9)


def lfo_audio(cut, seed, n=N):
    """Return smooth random modulation at audio rate for flutter, peak-normalized to the range from minus 1 to 1."""
    r = np.random.default_rng(seed)
    y = lp(lp(r.standard_normal(n), cut), cut)
    return y / (np.abs(y).max() + 1e-9)


def smooth(a, cut, fs=CONTROL_RATE):
    """Apply a zero-phase low-pass filter to a control signal."""
    return signal.sosfiltfilt(signal.butter(2, cut, fs=fs, output='sos'), a)

"""Level measurement and normalisation."""
import math

import numpy as np


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))) + 1e-12)


def unit(x):
    """Scale to unit RMS."""
    return x / rms(x)


def peaknorm(x, p=1.0):
    """Scale so the absolute peak is ``p``."""
    return x * (p / (np.abs(x).max() + 1e-12))


def db(x):
    """Amplitude ratio to decibels (floored at -240 dB)."""
    return 20 * math.log10(max(x, 1e-12))

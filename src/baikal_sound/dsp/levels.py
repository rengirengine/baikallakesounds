"""Level measurement and normalization."""
import math

import numpy as np


def rms(x):
    return float(np.sqrt(np.mean(np.square(x))) + 1e-12)


def unit(x):
    """Scale ``x`` to unit RMS."""
    return x / rms(x)


def peaknorm(x, p=1.0):
    """Scale ``x`` so that its absolute peak equals ``p``."""
    return x * (p / (np.abs(x).max() + 1e-12))


def db(x):
    """Convert an amplitude ratio to decibels, with a floor of minus 240 dB."""
    return 20 * math.log10(max(x, 1e-12))

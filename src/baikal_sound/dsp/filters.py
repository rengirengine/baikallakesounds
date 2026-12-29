"""Fixed Butterworth filters.

Cutoff frequencies stay constant over time because a moving cutoff produces an audible "whoosh".
"""
from scipy import signal

from ..constants import SR


def butter_sos(kind, f, order=2):
    return signal.butter(order, f, btype=kind, fs=SR, output='sos')


def bp(x, lo, hi, order=2):
    """Apply a band-pass filter between ``lo`` and ``hi`` (Hz)."""
    return signal.sosfilt(butter_sos('band', [lo, hi], order), x)


def lp(x, f, order=2):
    """Apply a low-pass filter at ``f`` (Hz)."""
    return signal.sosfilt(butter_sos('low', f, order), x)


def hp(x, f, order=2):
    """Apply a high-pass filter at ``f`` (Hz)."""
    return signal.sosfilt(butter_sos('high', f, order), x)


def dist_lp(s, dist, ref=60.0, top=15000.0, floor=300.0):
    """Model the loss of high frequencies with distance.

    The low-pass filter represents air absorption and the snow-covered ground. Within
    ``ref`` meters the cutoff is ``top``. Beyond that distance it falls in proportion to
    ``(ref / dist) ** 0.85`` and does not drop below ``floor``. Sources with a cutoff
    close to ``top`` pass unfiltered.
    """
    fc = float(min(max(top * (ref / max(dist, 1.0)) ** 0.85, floor), top))
    return lp(s, fc) if fc < top * 0.98 else s

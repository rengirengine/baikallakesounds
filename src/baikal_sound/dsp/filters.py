"""Fixed Butterworth filters (no filter frequency ever moves: that is what keeps the design free of "whoosh")."""
from scipy import signal

from ..constants import SR


def butter_sos(kind, f, order=2):
    return signal.butter(order, f, btype=kind, fs=SR, output='sos')


def bp(x, lo, hi, order=2):
    """Band-pass between lo and hi (Hz)."""
    return signal.sosfilt(butter_sos('band', [lo, hi], order), x)


def lp(x, f, order=2):
    """Low-pass at f (Hz)."""
    return signal.sosfilt(butter_sos('low', f, order), x)


def hp(x, f, order=2):
    """High-pass at f (Hz)."""
    return signal.sosfilt(butter_sos('high', f, order), x)


def dist_lp(s, dist, ref=60.0, top=15000.0, floor=300.0):
    """Air absorption plus the snow-covered ground: highs fall away with distance.

    The cutoff is ``top`` within ``ref`` metres and falls as (ref / dist)^0.85,
    never below ``floor``. Near sources pass unfiltered.
    """
    fc = float(min(max(top * (ref / max(dist, 1.0)) ** 0.85, floor), top))
    return lp(s, fc) if fc < top * 0.98 else s

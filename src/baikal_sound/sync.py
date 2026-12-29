"""Synchronization check of a finished mix against this render, based on cross-correlation of matching layers.

Subtracting the lake-only render from the delivered film mix leaves the train. The
check compares that difference with the train group of this package. A lag of 0 ms
indicates that the sound and the picture agree.
"""
import numpy as np
from scipy import signal
from scipy.io import wavfile


def load_mono(path):
    """Return ``(sample rate, mono float signal)`` for a 16-bit WAV."""
    sr, x = wavfile.read(path)
    x = x.astype(np.float64) / 32768.0
    return sr, (x.mean(1) if x.ndim == 2 else x)


def band(x, sr, lo, hi):
    sos = signal.butter(4, [lo, hi], btype='band', fs=sr, output='sos')
    return signal.sosfiltfilt(sos, x)


def envelope(x, sr, ms=10.0):
    e = np.abs(signal.hilbert(x))
    k = max(1, int(sr * ms / 1000))
    return np.convolve(e, np.ones(k) / k, mode='same')


def xlag(a, b, sr, max_lag=0.5):
    """Return the lag of ``b`` relative to ``a`` at the normalized cross-correlation peak within ``max_lag``.

    The lag is in seconds and is positive when ``b`` is late. The result is
    ``(lag, peak, 50th-highest correlation)``.
    """
    n = len(a)
    A = np.fft.rfft(a - a.mean(), 2 * n)
    B = np.fft.rfft(b - b.mean(), 2 * n)
    c = np.fft.irfft(np.conj(A) * B, 2 * n)
    c = np.concatenate([c[-n + 1:], c[:n]]) / (np.std(a) * np.std(b) * n + 1e-12)
    lags = np.arange(-n + 1, n)
    m = np.abs(lags) <= int(max_lag * sr)
    i = np.argmax(c[m])
    return lags[m][i] / sr, c[m][i], np.sort(c[m])[-50]


TRAIN_WINDOWS = ((2, 8), (8, 14), (14, 20), (20, 26), (24, 29.5))


def check(mix, lake, ice, train, branch):
    """Compare a delivered mix with the renders of this package and return a text report.

    mix:    the full soundtrack            lake:   the same mix without the train
    ice:    the ice layer alone            train:  the train group from ``render --groups``
    branch: the branch-snow group from ``render --groups``
    """
    sr, mix = load_mono(mix)
    _, lake = load_mono(lake)
    _, ice = load_mono(ice)
    _, tr = load_mono(train)
    _, br = load_mono(branch)
    n = min(len(mix), len(lake), len(ice), len(tr), len(br))
    mix, lake, ice, tr, br = mix[:n], lake[:n], ice[:n], tr[:n], br[:n]
    out = [f'soundtrack: {n / sr:.3f} s at {sr} Hz']

    # compare the mix minus the lake-only render with the train group, over the pass-by and per window
    train_mix = band(mix - lake, sr, 150, 4000)
    tr = band(tr, sr, 150, 4000)
    w = slice(int(10 * sr), int(28 * sr))
    lag, peak, p50 = xlag(tr[w], train_mix[w], sr)
    out.append(f'train (10-28 s): lag {lag * 1000:+.1f} ms, correlation {peak:.3f} (50th-highest {p50:.3f})')
    for a, b in TRAIN_WINDOWS:
        ww = slice(int(a * sr), int(b * sr))
        l2, p2, _ = xlag(tr[ww], train_mix[ww], sr, 0.2)
        out.append(f'   {a:4.1f}-{b:4.1f} s: lag {l2 * 1000:+.1f} ms, corr {p2:.3f}')

    # compare branch-snow envelopes in the band from 1.5 to 6 kHz
    lag_b, pb, pb50 = xlag(envelope(band(br, sr, 1500, 6000), sr), envelope(band(lake, sr, 1500, 6000), sr), sr, 0.5)
    out.append(f'branch snow (envelope, 1.5-6 kHz): lag {lag_b * 1000:+.1f} ms, correlation {pb:.3f} (50th-highest {pb50:.3f})')

    # For a sharper branch-snow test, take the weather-only part (lake minus ice) and remove
    # its slow level changes. Then compare the correlation at zero lag with the correlations
    # at offsets of 0.5 to 3 s.
    win = int(0.5 * sr)
    eb = envelope(band(br, sr, 300, 6000), sr, 20.0)
    ew = envelope(band(lake - ice, sr, 300, 6000), sr, 20.0)
    eb -= np.convolve(eb, np.ones(win) / win, mode='same')
    ew -= np.convolve(ew, np.ones(win) / win, mode='same')
    dec = 48
    a2, b2 = eb[::dec], ew[::dec]
    srd = sr / dec
    c0 = np.corrcoef(a2, b2)[0, 1]
    ks = range(int(0.5 * srd), int(3 * srd), 7)
    others = [np.corrcoef(a2[k:], b2[:-k])[0, 1] for k in ks] + [np.corrcoef(a2[:-k], b2[k:])[0, 1] for k in ks]
    out.append(f'branch snow vs weather-only part: corr at 0 ms {c0:.3f}; '
               f'at 0.5-3 s offsets mean {np.mean(others):.3f}, max {np.max(others):.3f}')
    return '\n'.join(out)

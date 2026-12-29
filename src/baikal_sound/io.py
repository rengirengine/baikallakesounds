"""Output of WAV files and the spectrogram."""
import os

import numpy as np
from scipy import signal
from scipy.io import wavfile

from .constants import SR


def write_pcm16(path, L, R):
    """Write a stereo 16-bit WAV of signals that already lie between minus 1 and 1."""
    _mkdir(path)
    wavfile.write(path, SR, (np.stack([L, R], 1) * 32767).astype(np.int16))


def write_normalised(path, L, R, peak=0.9):
    """Write a stereo 16-bit WAV, peak-normalized to ``peak``."""
    pk = max(np.abs(L).max(), np.abs(R).max()) + 1e-12
    _mkdir(path)
    wavfile.write(path, SR, (np.stack([L, R], 1) / pk * peak * 32767).astype(np.int16))


def write_float(path, L, R):
    """Write a stereo 32-bit float WAV without changing levels. Stems written this way can be layered again in a DAW."""
    _mkdir(path)
    wavfile.write(path, SR, np.stack([L, R], 1).astype(np.float32))


def save_spectrogram(path, L, R):
    """Save a spectrogram PNG of the mono sum. This function requires matplotlib."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    f, t, Sxx = signal.spectrogram((L + R) / 2, SR, nperseg=2048, noverlap=1536)
    plt.figure(figsize=(14, 5))
    plt.pcolormesh(t, f, 10 * np.log10(Sxx + 1e-12), shading='auto', vmin=-130, vmax=-40, cmap='magma')
    plt.yscale('symlog', linthresh=200)
    plt.ylim(30, 16000)
    plt.xlabel('s')
    plt.ylabel('Hz')
    plt.tight_layout()
    _mkdir(path)
    plt.savefig(path, dpi=80)
    plt.close()


def _mkdir(path):
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)

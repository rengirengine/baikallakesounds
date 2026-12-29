"""Stereo stem, which holds one layer of the soundtrack such as the wind or the ice."""
import math

import numpy as np

from .constants import N, SR


class Stem:
    def __init__(self, name, n=N):
        self.name = name
        self.L = np.zeros(n)
        self.R = np.zeros(n)

    def put(self, sig, t0, pan=0.0, gain=1.0):
        """Add a mono event at ``t0`` seconds with constant-power panning, where ``pan`` runs from minus 1 (left) to 1 (right)."""
        n = len(self.L)
        i0 = int(round(t0 * SR))
        if i0 >= n or i0 + len(sig) <= 0:
            return
        s0 = max(0, -i0)
        i0 = max(0, i0)
        seg = sig[s0:s0 + (n - i0)] * gain
        a = (min(max(pan, -1.0), 1.0) + 1) * math.pi / 4
        self.L[i0:i0 + len(seg)] += seg * math.cos(a)
        self.R[i0:i0 + len(seg)] += seg * math.sin(a)

    def full(self, y, pan):
        """Add a full-length mono signal with a constant or time-varying pan."""
        a = (np.clip(pan, -1, 1) + 1) * math.pi / 4
        self.L += y * np.cos(a)
        self.R += y * np.sin(a)

    def rms(self, a, b):
        """Return the RMS of both channels between ``a`` and ``b`` seconds."""
        s = slice(int(a * SR), int(b * SR))
        return math.sqrt((np.mean(self.L[s] ** 2) + np.mean(self.R[s] ** 2)) / 2) + 1e-12

    def peak(self):
        return max(np.abs(self.L).max(), np.abs(self.R).max()) + 1e-12

    def scale(self, k):
        self.L *= k
        self.R *= k

    def level_rms(self, a, b, target_db):
        """Scale the stem so that its RMS between ``a`` and ``b`` seconds equals ``target_db`` dBFS."""
        self.scale(10 ** (target_db / 20) / self.rms(a, b))

    def level_peak(self, target):
        """Scale the stem so that its absolute peak equals ``target``."""
        self.scale(target / self.peak())

    def stereo(self):
        return np.stack([self.L, self.R], 1)

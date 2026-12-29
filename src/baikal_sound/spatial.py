"""Placement of sources around the listener, which is the camera.

Each source receives the distance gain ``1 / (1 + d / ref)``, a pan from its bearing
and an air delay at the speed of sound. Moving sources are read through a variable
delay line, so their Doppler shift follows from the physics.
"""
import math

import numpy as np

from .constants import C_AIR, CONTROL_TIMES, PRE, SR, audio_times
from .dsp.filters import lp


class Listener:
    """Camera position and orientation, sampled at control rate."""

    def __init__(self, times, eye, forward, right):
        self.times, self.eye, self.forward, self.right = times, eye, forward, right
        self.t_audio = audio_times()

    @classmethod
    def from_camera(cls, camera, times=CONTROL_TIMES):
        eye, target = camera.eye_target(times)
        fw = target - eye
        fw /= np.linalg.norm(fw, axis=-1, keepdims=True)
        rt = np.cross(fw, [0.0, 1.0, 0.0])
        rt /= np.linalg.norm(rt, axis=-1, keepdims=True)
        return cls(times, eye, fw, rt)

    # -- control-rate helpers --------------------------------------------------
    def up(self, a):
        """Interpolate a control-rate signal to audio rate."""
        return np.interp(self.t_audio, self.times, a)

    def shift(self, a, s):
        """Delay a control-rate signal by ``s`` seconds."""
        return np.interp(self.times - s, self.times, a)

    def index(self, t):
        """Return the control-rate index of time ``t``, clamped to the shot."""
        return int(min(max(t, 0.0), self.times[-1]) * 100)

    # -- placement -------------------------------------------------------------
    def spatial(self, P, ref):
        """Return the gain, pan and distance over the shot for a source path ``P`` of shape (n, 3)."""
        d = np.asarray(P, float) - self.eye
        dist = np.linalg.norm(d, axis=-1)
        az = np.arctan2((d * self.right).sum(-1), (d * self.forward).sum(-1))
        return 1.0 / (1.0 + dist / ref), np.clip(1.45 * np.sin(az), -0.9, 0.9), dist

    def spatial_at(self, t, P, ref):
        """Return the gain, pan and distance at time ``t`` for a fixed point ``P``."""
        t = min(max(t, 0.0), 30.0)
        i = min(int(t * 100), len(self.times) - 2)
        w = t * 100 - i
        e = self.eye[i] * (1 - w) + self.eye[i + 1] * w
        f = self.forward[i] * (1 - w) + self.forward[i + 1] * w
        r = self.right[i] * (1 - w) + self.right[i + 1] * w
        d = np.asarray(P, float) - e
        dist = float(np.linalg.norm(d))
        az = math.atan2(float(d @ r), float(d @ f))
        return 1.0 / (1.0 + dist / ref), float(np.clip(1.45 * math.sin(az), -0.9, 0.9)), dist

    def moving(self, stem, sig, P, ref, gain=1.0, absorb=150.0, lpf=1100.0):
        """Render a moving source into ``stem``.

        ``sig`` is the source signal with ``PRE`` samples of pre-roll, and ``P`` is its
        path at control rate. The signal is delayed by distance, which produces the
        Doppler shift. It is also attenuated and dulled by a cross-fade to a low-passed
        copy that reaches full strength at ``absorb`` meters.
        """
        g, pan, dist = self.spatial(P, ref)
        idx = (self.t_audio - self.up(dist) / C_AIR) * SR + PRE
        y = np.interp(idx, np.arange(len(sig), dtype=float), sig, left=0.0, right=0.0)
        w = self.up(np.clip(dist / absorb, 0, 1) ** 0.7)
        y = y * (1 - w) + lp(y, lpf) * w
        stem.full(y * self.up(g) * gain, self.up(pan))

    def lake_point(self, t, dist, az_deg, track):
        """Return a point on the open ice ``dist`` meters from the camera at bearing ``az_deg``.

        The search tries bearings that fan out from ``az_deg`` until it finds a point at
        least 25 m lakeward of the track. If the search fails, the point lies directly
        behind the camera.
        """
        i = self.index(t)
        f = self.forward[i].copy()
        f[1] = 0
        f /= np.linalg.norm(f)
        r = self.right[i].copy()
        r[1] = 0
        r /= np.linalg.norm(r)
        for k in range(14):
            a = math.radians(az_deg + (k + 1) // 2 * 25 * (1 if k % 2 else -1))
            p = self.eye[i] + (math.cos(a) * f + math.sin(a) * r) * dist
            sd, _ = track.signed_dist(np.array([p[0]]), np.array([p[2]]))
            if sd[0] < -25:
                p[1] = 0.0
                return p
        p = self.eye[i] - f * dist
        p[1] = 0.0
        return p

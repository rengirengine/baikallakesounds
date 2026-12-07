"""Global audio constants shared by every module.

The whole design is fixed at 48 kHz and 30 s (the length of the shot). Control
signals (camera path, gusts, distances) are sampled at 100 Hz and interpolated
up to audio rate where needed.
"""
import numpy as np

SR = 48_000                 # audio sample rate (Hz)
DURATION = 30.0             # length of the shot (s)
N = int(SR * DURATION)      # samples in the soundtrack
PRE = SR                    # pre-roll for moving sources, so propagation delay has signal to read
C_AIR = 319.0               # speed of sound at about -20 C (m/s)

CONTROL_RATE = 100.0                            # control-signal rate (Hz)
CONTROL_TIMES = np.arange(3001) / CONTROL_RATE  # 0.00 .. 30.00 s


def audio_times() -> np.ndarray:
    """Time of every output sample (s)."""
    return np.arange(N) / SR

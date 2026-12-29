"""Global audio constants shared across the package.

The design uses a fixed sample rate of 48 kHz and a fixed length of 30 s, which
matches the shot. Control signals such as the camera path and the gust strength are
sampled at 100 Hz and interpolated to audio rate where needed.
"""
import numpy as np

SR = 48_000                 # audio sample rate (Hz)
DURATION = 30.0             # length of the shot (s)
N = int(SR * DURATION)      # number of samples in the soundtrack
PRE = SR                    # pre-roll that gives the propagation delay of moving sources a signal to read
C_AIR = 319.0               # speed of sound at about minus 20 degrees Celsius (m/s)

CONTROL_RATE = 100.0                            # control-signal rate (Hz)
CONTROL_TIMES = np.arange(3001) / CONTROL_RATE  # 0.00 to 30.00 s


def audio_times() -> np.ndarray:
    """Return the time of each output sample in seconds."""
    return np.arange(N) / SR

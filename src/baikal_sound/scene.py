"""Shot description for the sound, set on the south shore of Lake Baikal at sunset in late winter.

The ``Scene`` object gathers the information about the picture that the synthesis
requires. It holds the track, the train and its speed, the camera path, the wind and
the trees that shed snow. To place the same sound design in a different shot, replace
any of these fields.
"""
from dataclasses import dataclass, field
from importlib import resources

import numpy as np

from .geometry.camera import KEYS, CameraPath
from .geometry.track import Track
from .geometry.train import Consist

TRAIN_SPEED = 14.0          # m/s (about 50 km/h)
START_X = -250.0            # x coordinate of the locomotive front at time zero (m)
WIND_DIR = (0.83, 0.0, 0.55)  # wind direction, roughly along the shore and toward the camera side


def _data(name):
    return resources.files('baikal_sound').joinpath('data', name)


def load_trees():
    """Load the positions (x, y, z) of the 197 trees that shed snow in the picture. The forest layer also uses them for proximity and trunk creaks."""
    with _data('branch_snow_trees.npy').open('rb') as f:
        return np.load(f)


def load_branch_snow_events():
    """Load the 40 bursts of snow that slide off branches in the picture as a list of ``(t, position)`` pairs."""
    with _data('branch_snow_events.csv').open('r') as f:
        ev = np.loadtxt(f, delimiter=',', skiprows=1)
    return [(float(r[0]), r[1:4]) for r in ev]


def _wind_xz(direction):
    v = np.asarray(direction, np.float64)
    v = v / np.linalg.norm(v)
    w = np.array([v[0], v[2]], np.float32)       # match the renderer, which stores the wind as float32
    return float(w[0]), float(w[1])


@dataclass
class Scene:
    track: Track = field(default_factory=Track)
    consist: Consist = field(default_factory=Consist)
    train_speed: float = TRAIN_SPEED
    start_x: float = START_X
    camera_keys: tuple = KEYS
    wind: tuple = field(default_factory=lambda: _wind_xz(WIND_DIR))
    trees: np.ndarray = field(default_factory=load_trees)
    branch_snow: list = field(default_factory=load_branch_snow_events)

    def __post_init__(self):
        self.s0 = self.track.s_of_x(self.start_x)
        self.camera = CameraPath(self.track, self.s0, self.train_speed, self.camera_keys)

    def front(self, t):
        """Return the arc length of the locomotive's front coupler at the times ``t``."""
        return self.s0 + self.train_speed * t

    @classmethod
    def baikal(cls):
        """Return the 30-second Baikal shot."""
        return cls()

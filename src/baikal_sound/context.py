"""Shared state for one render: the scene, the listener, the random stream and diagnostics."""
from dataclasses import dataclass, field

import numpy as np

from .scene import Scene
from .spatial import Listener


@dataclass
class RenderContext:
    scene: Scene
    listener: Listener
    rng: np.random.Generator
    info: dict = field(default_factory=dict)      # counts and times reported after the render
    windows: dict = field(default_factory=dict)   # named time windows (s) the mix levels against
    cache: dict = field(default_factory=dict)     # control signals shared by several stems

    @classmethod
    def create(cls, scene=None, seed=505):
        scene = scene or Scene.baikal()
        return cls(scene, Listener.from_camera(scene.camera), np.random.default_rng(seed))

    @property
    def front(self):
        """Arc length of the loco front at every control time."""
        return self.scene.front(self.listener.times)

    def on_track(self, off, h=0.0):
        """Path (control rate) of a point ``off`` metres behind the loco front, ``h`` above the rails."""
        P = self.scene.track.pos(self.front - off)
        P[:, 1] += h
        return P

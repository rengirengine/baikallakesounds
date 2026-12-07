import importlib.util
import os

import numpy as np

from baikal_sound.scene import load_branch_snow_events, load_trees

TOOL = os.path.join(os.path.dirname(__file__), '..', 'tools', 'replay_branch_snow.py')


def test_replay_reproduces_shipped_events():
    spec = importlib.util.spec_from_file_location('replay_branch_snow', TOOL)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    ev = mod.replay(load_trees())
    shipped = load_branch_snow_events()
    assert len(ev) == len(shipped) == 40
    for row, (t, p) in zip(ev, shipped):
        assert row[0] == t
        assert np.array_equal(row[1:], p)

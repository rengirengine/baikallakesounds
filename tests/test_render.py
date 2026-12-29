"""Regression tests that compare the full render with the values printed by the original soundtrack script."""
import numpy as np
import pytest

from baikal_sound import SR, render
from baikal_sound.dsp import db, rms

pytestmark = pytest.mark.slow

# program level of the reference render per time window (dBFS RMS)
REF_WINDOWS = {(0, 2): -27.4, (2, 7): -27.1, (7, 12): -22.1, (12, 17): -19.3,
               (17, 22): -15.9, (22, 26): -19.6, (26, 30): -17.7}
# RMS from 12 to 24 s and peak of each stem after leveling (dB)
REF_STEMS = {'wind': (-21.7, -8.1), 'snow': (-29.4, -5.4), 'forest': (-25.8, -8.1), 'rolling': (-24.1, -8.3),
             'joints': (-21.3, 5.8), 'flange': (-40.0, -18.0), 'loco': (-25.8, -10.5), 'panto': (-40.8, -24.4),
             'horn': (-22.2, -1.2), 'ice': (-32.5, -1.4), 'branch': (-41.7, -18.4)}


@pytest.fixture(scope='module')
def st():
    return render()


def test_events(st):
    i = st.info
    assert i['joint_hits'] == 924
    assert i['branch_whumps'] == 39
    assert i['ice_ticks'] == 30
    assert i['t_horn'] == pytest.approx(16.63)
    assert i['t_close'] == pytest.approx(17.63)
    assert i['d_close'] == pytest.approx(29.16, abs=0.01)
    assert i['gear_mesh_hz'] == pytest.approx(292.34, abs=0.01)
    assert 1 / i['max_curvature'] == pytest.approx(173, abs=1)


def test_master(st):
    mix = st.stereo()
    assert mix.shape == (30 * SR, 2)
    assert np.isfinite(mix).all()
    assert np.abs(mix).max() == pytest.approx(0.89)
    for (a, b), ref in REF_WINDOWS.items():
        assert db(rms(mix[a * SR:b * SR])) == pytest.approx(ref, abs=0.06), (a, b)


def test_stem_levels(st):
    assert list(st.stems) == list(REF_STEMS)
    for name, (r1224, pk) in REF_STEMS.items():
        s = st.stems[name]
        assert db(s.rms(12, 24)) == pytest.approx(r1224, abs=0.06), name
        assert db(s.peak()) == pytest.approx(pk, abs=0.06), name


def test_reproducible_and_seeded():
    a = render()
    b = render()
    assert np.array_equal(a.L, b.L) and np.array_equal(a.R, b.R)
    c = render(seed=1)
    assert not np.allclose(a.L, c.L)
    assert c.info['joint_hits'] == a.info['joint_hits']     # timing follows the picture and does not depend on the seed


def test_groups(st):
    L, R = st.group('train')
    assert L.shape == (30 * SR,) and np.abs(L).max() > 0
    bl, _ = st.group('branch')
    assert np.array_equal(bl, st.stems['branch'].L)

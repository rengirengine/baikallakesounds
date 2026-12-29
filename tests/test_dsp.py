import numpy as np
import pytest

from baikal_sound.constants import SR
from baikal_sound.dsp import db, dist_lp, env, lfo, pink, rms, sstep, unit
from baikal_sound.mix import limit, make_ir
from baikal_sound.stem import Stem


def test_pink_is_unit_rms_and_tilted():
    x = pink(SR * 4, seed=1, tilt=1.0)
    assert rms(x) == pytest.approx(1.0, rel=1e-6)
    spec = np.abs(np.fft.rfft(x)) ** 2
    f = np.fft.rfftfreq(len(x), 1 / SR)
    lo = spec[(f > 100) & (f < 200)].mean()
    hi = spec[(f > 1000) & (f < 2000)].mean()
    assert db(np.sqrt(lo / hi)) == pytest.approx(10.0, abs=1.5)     # minus 3 dB per octave over 3.3 octaves


def test_seeded_noise_is_reproducible():
    assert np.array_equal(pink(1000, 5), pink(1000, 5))
    assert np.array_equal(lfo(1.0, 3), lfo(1.0, 3))
    assert np.abs(lfo(1.0, 3)).max() == pytest.approx(1.0, abs=1e-6)


def test_env_and_sstep():
    e = env(SR, 0.01, 0.1)
    assert e[0] == 0.0 and e.max() == pytest.approx(1.0, abs=1e-3)
    assert int(np.argmax(e)) == pytest.approx(0.01 * SR, abs=2)
    assert sstep(np.array([-1.0, 0.0, 0.5, 1.0, 2.0])).tolist() == [0.0, 0.0, 0.5, 1.0, 1.0]


def test_dist_lp_passes_near_sources_and_dulls_far_ones():
    x = np.random.default_rng(0).standard_normal(SR)
    assert dist_lp(x, 10.0) is x
    far = dist_lp(x, 2000.0)
    assert rms(far) < 0.5 * rms(x)


def test_stem_put_pan_and_levels():
    st = Stem('t', n=SR)
    st.put(np.ones(100), 0.5, pan=-1.0)
    assert st.R.max() == pytest.approx(0.0, abs=1e-12)
    assert st.L[int(0.5 * SR)] == pytest.approx(1.0)
    st.put(np.ones(10), -1.0)               # lies entirely before the start and is ignored
    st.put(np.ones(SR), 0.99)               # extends past the end and is clipped
    st.level_peak(0.5)
    assert st.peak() == pytest.approx(0.5)
    st.level_rms(0.0, 1.0, -20.0)
    assert db(st.rms(0.0, 1.0)) == pytest.approx(-20.0, abs=1e-6)


def test_limiter_holds_the_ceiling():
    x = np.random.default_rng(1).standard_normal(SR) * 0.5
    x[SR // 2] = 4.0
    L, R = limit(x, -x)
    assert np.abs(L).max() <= 0.89 + 1e-6 and np.abs(R).max() <= 0.89 + 1e-6


def test_impulse_response_is_unit_energy():
    h = make_ir(1.2, 0.7, 4500.0, 83, ((0.045, 0.6),))
    assert np.sum(h ** 2) == pytest.approx(1.0)
    assert len(h) == int(1.2 * SR)
    assert unit(h).shape == h.shape

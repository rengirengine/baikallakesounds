import numpy as np
import pytest

from baikal_sound.constants import CONTROL_TIMES
from baikal_sound.geometry import RAIL_TOP, Consist, Track, gust
from baikal_sound.scene import Scene
from baikal_sound.spatial import Listener


@pytest.fixture(scope='module')
def scene():
    return Scene.baikal()


def test_consist_layout():
    c = Consist()
    assert len(c.layout) == 13                      # locomotive and 12 cars
    axles = c.axles()
    assert len(axles) == 6 + 12 * 4                 # two three-axle bogies on the locomotive and two two-axle bogies per car
    assert sum(loco for _, loco in axles) == 6
    assert axles == sorted(axles)
    assert len(c.bogies()) == 26
    assert c.length() == pytest.approx(2 * 10.40 + 12 * 24.54)


def test_track_frame():
    tr = Track()
    s = np.linspace(100.0, 6000.0, 50)
    p = tr.pos(s)
    assert np.allclose(p[:, 1], RAIL_TOP)
    t, side = tr.frame(s)
    assert np.allclose(np.linalg.norm(t, axis=-1), 1.0)
    assert np.allclose((t * side).sum(-1), 0.0)
    # points 50 m toward the lake have a negative signed distance
    lake = p - side * 50.0
    sd, _ = tr.signed_dist(lake[:, 0], lake[:, 2])
    assert np.all(sd < -45.0)


def test_start_and_camera(scene):
    assert scene.s0 == pytest.approx(3231.3515106624227, abs=1e-9)
    lis = Listener.from_camera(scene.camera)
    # reference values from the original renderer's camera
    assert lis.eye[0] == pytest.approx([51.848600486986854, 73.62, -241.07444275305772], abs=1e-9)
    assert lis.eye[1500] == pytest.approx([-33.739779082958165, 21.30021052631579, -37.962199241735846], abs=1e-9)
    assert lis.eye[3000] == pytest.approx([1.2619393135378623, 66.93025882994995, -34.42170222197323], abs=1e-9)
    assert np.allclose(np.linalg.norm(lis.forward, axis=-1), 1.0)
    assert np.allclose(lis.right[:, 1], 0.0)
    assert len(lis.times) == len(CONTROL_TIMES)


def test_gust_matches_renderer(scene):
    # reference values from the renderer's gust_fn, compiled in C with -ffast-math
    xz = [[0, 0], [-250, 40], [120.5, -300.25], [-1500, 2000], [800, 77.7], [33.3, -12.1], [-4000, -9000], [2500, 150]]
    t = [0.0, 3.7, 12.25, 29.99, 17.6, 8.0, 21.4, 1.0]
    ref = [0.9962676763534546, 0.6499624848365784, 0.22711466252803802, 0.19244201481342316,
           0.007711074780672789, 0.40547841787338257, 0.9999635219573975, 0.6989187002182007]
    assert scene.wind == pytest.approx((0.8335921764373779, 0.552380383014679))
    g = gust(xz, t, scene.wind)
    assert g.dtype == np.float32
    assert np.allclose(g, ref, atol=2e-6)


def test_gust_range_and_travel(scene):
    rng = np.random.default_rng(0)
    xz = rng.uniform(-3000, 3000, (5000, 2))
    g = gust(xz, rng.uniform(0, 30, 5000), scene.wind)
    assert g.min() >= 0.0 and g.max() <= 1.0
    # the field is frozen in a frame moving downwind at 6.5 m/s
    w = np.array(scene.wind)
    a = gust(xz, 0.0, scene.wind)
    b = gust(xz + w * 6.5 * 4.0, 4.0, scene.wind)
    assert np.allclose(a, b, atol=1e-3)


def test_branch_snow_events(scene):
    ev = scene.branch_snow
    assert len(ev) == 40
    assert all(0.0 <= t <= 30.0 for t, _ in ev)
    # each burst is centered near one of the trees
    for _, p in ev:
        assert np.min(np.linalg.norm(scene.trees - p, axis=1)) < 1.0

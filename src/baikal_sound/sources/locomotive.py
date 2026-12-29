"""Locomotive machinery and pantograph, rendered as moving sources with physical Doppler shift."""
import math

import numpy as np

from ..constants import CONTROL_TIMES, N, PRE, SR
from ..dsp import bp, env, hp, lfo, lp, peaknorm, pink, unit
from ..geometry.train import (GEAR_TEETH, L_CPL, MACHINERY_HEIGHT, PANTO_HEIGHT, PANTO_OFFSET,
                              R_WHEEL)
from ..score import ARC_TIMES, COMPRESSOR_ON
from ..stem import Stem

FAN_BLADE_PASS = 24.2 * 10      # blade-pass frequency of the traction-motor fan at 1450 rpm with 10 blades (Hz)
HUM_F0 = 100.0                  # fundamental of the transformer hum series (Hz)
COMPRESSOR_RPM = 850            # speed of the three-cylinder air compressor (rpm)


def _source_time():
    return (np.arange(N + PRE) - PRE) / SR


def machinery(ctx):
    """Render the locomotive machinery.

    The fan roar of the traction motors carries a faint blade-pass band. The transformer
    adds a hum series on 100 Hz. The gear mesh at 82 teeth per wheel revolution stays
    very low in the mix so that listeners do not hear it as a whine. The air compressor
    runs during part of the shot.
    """
    rng, speed = ctx.rng, ctx.scene.train_speed
    n = N + PRE
    tl = _source_time()
    f_wheel = speed / (math.pi * 2 * R_WHEEL)
    f_mesh = GEAR_TEETH * f_wheel
    fan = unit(bp(pink(n, 71, 0.7), 160, 3200))
    fan *= 1 + 0.05 * np.interp(tl, CONTROL_TIMES, lfo(0.8, 41))
    fan_tone = unit(bp(rng.standard_normal(n), FAN_BLADE_PASS / 1.05, FAN_BLADE_PASS * 1.05)) * 0.12
    hum = np.zeros(n)
    for k in range(1, 18):
        hum += k ** -1.2 * (1.6 if k in (2, 6) else 1.0) * np.sin(2 * np.pi * HUM_F0 * k * tl + rng.uniform(0, 2 * np.pi))
    hum = unit(lp(hum, 1800))
    mesh = np.zeros(n)
    for k, a in ((1, 1.0), (2, 0.25), (3, 0.08)):
        jit = np.cumsum(rng.standard_normal(n)) * 2e-5
        mesh += a * np.sin(2 * np.pi * k * f_mesh * tl + jit) * (1 + 0.3 * np.interp(tl, CONTROL_TIMES, lfo(3.0, 50 + k)))
    mesh = unit(mesh)
    comp = _compressor(rng, n, tl)
    src = fan + fan_tone + hum * 0.14 + mesh * 0.035 + comp * 0.30
    stem = Stem('loco')
    ctx.listener.moving(stem, src, ctx.on_track(L_CPL, MACHINERY_HEIGHT), 22.0)
    ctx.info['gear_mesh_hz'] = f_mesh
    return stem


def _compressor(rng, n, tl):
    """Return the piston thumps of the three-cylinder compressor, active during COMPRESSOR_ON."""
    comp = np.zeros(n)
    cyc = COMPRESSOR_RPM / 60.0
    t_on, t_off = COMPRESSOR_ON
    tp = t_on
    while tp < t_off:
        for c in range(3):
            i0 = PRE + int((tp + c / (3 * cyc)) * SR)
            m = int(0.05 * SR)
            if 0 <= i0 < n - m:
                amp = (1.0, 0.7, 0.55)[c] * rng.uniform(0.85, 1.1)
                comp[i0:i0 + m] += lp(rng.standard_normal(m), 420) * env(m, 0.002, 0.012) * amp
        tp += 1.0 / cyc
    return unit(comp) * np.interp(tl, [t_on - 0.5, t_on + 0.5, t_off - 1.0, t_off], [0, 1, 1, 0])


def pantograph(ctx):
    """Render the steady hiss of the pantograph on the frosty contact wire.

    A few short arcs add crackle and a 100 Hz buzz.
    """
    rng = ctx.rng
    n = N + PRE
    hiss = unit(bp(rng.standard_normal(n), 2500, 9000)) * 0.25
    arcs = np.zeros(n)
    for ta in ARC_TIMES:
        i0 = PRE + int(ta * SR)
        m = int(rng.uniform(0.08, 0.18) * SR)
        tm = np.arange(m) / SR
        cr = (rng.random(m) < 0.06) * rng.standard_normal(m)
        buzz = np.sign(np.sin(2 * np.pi * 100 * tm)) * 0.15
        a = hp(cr * 3.0 + buzz * rng.standard_normal(m) * 0.5, 600) * env(m, 0.002, m / SR / 2.5)
        arcs[i0:i0 + m] += a
    stem = Stem('panto')
    ctx.listener.moving(stem, hiss + peaknorm(arcs, 0.9), ctx.on_track(PANTO_OFFSET, PANTO_HEIGHT), 18.0,
                        absorb=120.0, lpf=2500.0)
    return stem

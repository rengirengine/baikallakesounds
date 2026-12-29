"""Regenerate src/baikal_sound/data/branch_snow_events.csv.

In the picture, snow slides off branches in 40 bursts. The particle emitter of the
renderer draws these bursts from one random stream (seed 9), after the draws for the
snow dust at the bogies and the smoke from the village chimneys. This script replays
the stream by making the same random calls in the same order. The replay requires the
number of vehicles, the number of chimneys and the tree positions. It does not require
the renderer.

Each burst consists of 26 snow particles around one tree. The sound places its rustle
at the mean particle position, at the time of the first particle.

Usage: python tools/replay_branch_snow.py [--check]
"""
import argparse
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, '..', 'src', 'baikal_sound', 'data')

FRAMES = range(-60, 30 * 30 + 1)    # frames of the picture at 30 fps, including 2 s of pre-roll
N_VEHICLES = 13                     # locomotive and 12 cars, with two bogies each
N_CHIMNEYS = 5                      # chimneys of the log village beside the line
N_BURSTS = 40
PER_BURST = 26


def replay(trees, n_vehicles=N_VEHICLES, n_chimneys=N_CHIMNEYS, seed=9):
    rng = np.random.default_rng(seed)
    # 1. Snow dust at each bogie in each frame, replayed for its random draws alone
    for _ in FRAMES:
        for _ in range(2 * n_vehicles):
            if rng.random() < 0.55:
                continue
            rng.choice([-1, 1])
            for _ in range(9):
                rng.uniform()
    # 2. Chimney smoke
    for _ in range(n_chimneys):
        t = -8.0
        while t < 31:
            rng.normal(0, 0.1, 3)
            for _ in range(4):
                rng.uniform()
            t += rng.uniform(0.12, 0.22)
    # 3. Snow sliding off branches
    events = []
    for _ in range(N_BURSTS):
        t = rng.uniform(0, 30)
        p = trees[int(rng.integers(len(trees)))]
        pts = []
        for _ in range(PER_BURST):
            pts.append(p + rng.normal(0, 0.5, 3))
            rng.uniform(0.5, 2.0)
            rng.normal(0, 0.4, 3)
            rng.uniform()
            rng.uniform()
        events.append((t, *np.mean(pts, axis=0)))
    return np.array(events)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--check', action='store_true', help='compare with the shipped CSV instead of writing it')
    a = ap.parse_args()
    trees = np.load(os.path.join(DATA, 'branch_snow_trees.npy'))
    ev = replay(trees)
    path = os.path.join(DATA, 'branch_snow_events.csv')
    if a.check:
        old = np.loadtxt(path, delimiter=',', skiprows=1)
        ok = np.array_equal(old, ev)
        print('branch_snow_events.csv is', 'up to date' if ok else 'STALE')
        sys.exit(0 if ok else 1)
    np.savetxt(path, ev, delimiter=',', fmt='%.17g', header='t_s,x_m,y_m,z_m', comments='')
    print(f'wrote {len(ev)} bursts to {os.path.relpath(path)}')


if __name__ == '__main__':
    main()

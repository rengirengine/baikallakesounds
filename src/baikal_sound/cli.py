"""Command-line entry point for ``baikal-sound render`` and ``baikal-sound check-sync``."""
import argparse
import os
import sys
import time

from . import io
from .mix import GROUPS
from .render import DEFAULT_SEED, render


def _render(a):
    t0 = time.time()
    log = (lambda m: print(m, flush=True)) if a.verbose else None
    print('rendering stems ...', flush=True)
    st = render(seed=a.seed, log=log)
    out = a.out
    mix_path = os.path.join(out, 'baikal_mix.wav')
    io.write_pcm16(mix_path, st.L, st.R)
    written = [mix_path]
    if a.groups:
        for name in GROUPS:
            p = os.path.join(out, f'baikal_{name}.wav')
            io.write_normalised(p, *st.group(name))
            written.append(p)
    if a.stems:
        for name, s in st.stems.items():
            p = os.path.join(out, 'stems', f'{name}.wav')
            io.write_float(p, s.L, s.R)
            written.append(p)
    if not a.no_spectrogram:
        p = os.path.join(out, 'baikal_spectrogram.png')
        try:
            io.save_spectrogram(p, st.L, st.R)
            written.append(p)
        except ImportError:
            print('spectrogram skipped: matplotlib is not installed (pip install "baikal-sound[plot]")')
    print(st.report())
    print(f'wrote {len(written)} files to {out}/ in {time.time() - t0:.1f}s')
    for p in written:
        print('  ' + os.path.relpath(p))


def _check_sync(a):
    from .sync import check
    print(check(a.mix, a.lake, a.ice, a.train, a.branch))


def main(argv=None):
    ap = argparse.ArgumentParser(prog='baikal-sound', description='Baikal ice, wind, taiga and train: a physically placed soundtrack.')
    sub = ap.add_subparsers(dest='cmd', required=True)

    r = sub.add_parser('render', help='render the 30 s soundtrack')
    r.add_argument('-o', '--out', default='out', help='output folder (default: out)')
    r.add_argument('--seed', type=int, default=DEFAULT_SEED, help=f'random seed (default {DEFAULT_SEED}: the reference render)')
    r.add_argument('--stems', action='store_true', help='also write every leveled, dry stem as 32-bit float WAV')
    r.add_argument('--groups', action='store_true', help='also write the train and branch-snow groups (for check-sync)')
    r.add_argument('--no-spectrogram', action='store_true', help='skip the spectrogram PNG')
    r.add_argument('-v', '--verbose', action='store_true', help='print each stem as it is built')
    r.set_defaults(func=_render)

    c = sub.add_parser('check-sync', help='check a delivered mix against this render')
    c.add_argument('--mix', required=True, help='the full soundtrack WAV')
    c.add_argument('--lake', required=True, help='the same mix without the train')
    c.add_argument('--ice', required=True, help='the ice layer alone')
    c.add_argument('--train', default='out/baikal_train.wav', help='train group from "render --groups"')
    c.add_argument('--branch', default='out/baikal_branch.wav', help='branch-snow group from "render --groups"')
    c.set_defaults(func=_check_sync)

    a = ap.parse_args(argv)
    a.func(a)
    return 0


if __name__ == '__main__':
    sys.exit(main())

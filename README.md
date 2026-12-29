# Baikal lake sounds

This project is a procedural soundtrack for a 30-second shot on the south shore of Lake Baikal at sunset in late winter, at about -20 °C. The soundtrack contains wind, snow blowing over clear ice, the taiga and the ice sheet cracking as it cools. It also contains an electric locomotive with twelve passenger cars passing on jointed rail.

There are no samples and no music. Every sound is synthesized from noise and placed in space from the camera's path: distance gain, pan, air delay and air absorption, and physical Doppler for the moving train.

![Spectrogram of the mix](docs/spectrogram.png)

## Quick start

```bash
pip install -e ".[plot]"
```

```bash
baikal-sound render
```

This writes `out/baikal_mix.wav` (48 kHz, 16-bit stereo, 30.000 s) and `out/baikal_spectrogram.png` in about 10 seconds. Options:

| Option | Effect |
|---|---|
| `--stems` | Also writes every layer, levelled and dry, as 32-bit float WAV to `out/stems/`, ready to re-layer in a DAW. |
| `--groups` | Also writes the train and branch-snow groups (`baikal_train.wav`, `baikal_branch.wav`). |
| `--seed N` | Renders another evening: the same events at the same times, with different noise. The default, 505, is the reference render. |
| `-o DIR` | Writes to another folder. |

From Python:

```python
from baikal_sound import render

st = render()                 # Soundtrack
st.L, st.R                    # the final mix
st.stems['ice'].L             # any layer, levelled and dry
print(st.report())            # event counts, horn timing, levels per window and per stem
```

## What you hear

| Stem | What it is | How it is made |
|---|---|---|
| `wind` | Wind over the ice | Decorrelated pink noise per ear. Three fixed bands (dark hush, body, bright edge) are cross-faded by gust strength, so loudness and tilt change but no filter ever sweeps. The right ear lags by 0.35 s. |
| `snow` | Snow streaming over the ice | Grain impacts whose density rises steeply past a saltation threshold, plus a high drift hiss. Softer when the camera is high. |
| `forest` | Wind in spruce and pine; two frozen trunks creaking | Needle hiss with a granular flutter, loud only when the camera is near the trees and the gust is in them. The creaks are stick-slip pulses through broad wood resonances. |
| `branch` | Snow sliding off branches | A rustle, then a soft landing, at the 40 moments and places it happens in the picture. |
| `ice` | Baikal ice at sunset | Four distant booms that roll on. Six near cracks: a rifle-shot snap, a tearing run and a thud. Three pressure-ridge groans. Poisson micro-cracks. All are placed on the open ice. |
| `joints` | Every axle over every 25 m rail joint (924 hits) | Click, metallic edge, unsprung-mass thump and sleeper knock, all from band-limited noise with no ringing partials. The bogie geometry gives the rhythm: "ta-ta-tam" from the Co-Co loco, "ta-tam" pairs from the cars. |
| `rolling` | Rolling roar, rumble and snow hiss | One per bogie, each with its own slow swell. |
| `flange` | Flange rub on the tighter curves | Broadband rub, gated, never a tonal squeal. |
| `loco` | Locomotive machinery | Traction-motor fan roar, the 100 Hz transformer hum series, gear mesh at 82 teeth (292 Hz at 14 m/s, kept very low) and an air compressor cycling. A moving source with physical Doppler. |
| `panto` | The pantograph on a frosty contact wire | Steady hiss with four short frost arcs (crackle and a 100 Hz buzz). |
| `horn` | The typhon (370 Hz) | A diaphragm-horn model: Rosenberg flow pulses that start flat and rise to pitch as the pressure builds, then radiate through a horn bell. One 2 s "attention" blast starts 1 s before the engine's closest pass, and echoes come back off the cutting and the hills. |

The layers are mixed as follows:
1. Each stem is set to a target RMS over a time window, or to a target peak.
2. The stems are sent to two reverbs: a short room for the train, and a long, dark space for the ice and the horn.
3. The master fades with the picture (0.8 s in, 0.9 s out), high-passes at 25 Hz, normalises to -19 dBFS RMS and runs a lookahead limiter, ending with peaks at -1 dBFS.

[docs/sound-design.md](docs/sound-design.md) has the design rules and the reasoning behind each layer.

## How it is built

```
scene  ──►  listener (camera path at 100 Hz)
  │
  ├─► sources/*  one builder per stem, sharing one random stream  ──►  Stem (stereo)
  │
  └─► mix/       levels ─► dry sum + reverb sends ─► master  ──►  L, R
```

| Module | Role |
|---|---|
| `constants.py` | Sample rate (48 kHz), length (30 s), control rate (100 Hz), speed of sound at -20 °C. |
| `dsp/` | Fixed Butterworth filters, distance low-pass, envelopes, seeded pink noise and LFOs, level helpers. |
| `geometry/` | Pure NumPy, nothing rendered: `track` (the shoreline railway, arc-length parametrised), `camera` (keyed camera path), `train` (consist layout, axles, bogies), `gust` (the travelling gust field that also bends the trees in the picture). |
| `scene.py` | The shot: track, train, speed, camera keys, wind, the trees, and the branch-snow events (`data/`). |
| `spatial.py` | `Listener`: distance gain, pan, air delay, moving sources through a variable delay line, and points on the lake ice. |
| `score.py` | **Every hand-placed event in one place**: ice booms, cracks and groans, micro-crack rate, frost-arc times, creaks, compressor window, horn lead, fades. |
| `sources/` | One module per family: `rail`, `locomotive`, `horn`, `weather`, `branch_snow`, `ice`. `BUILD_ORDER` lists the builders. |
| `stem.py` | `Stem`: one stereo layer with `put` (an event), `full` (a continuous signal), and RMS and peak levelling. |
| `mix/` | `mixer` (the `LEVELS` table, `MIX_ORDER`, groups), `reverb` (the two send buses), `master` (fades, limiter). |
| `render.py` | The pipeline and the `Soundtrack` result. |
| `sync.py` | Checks a delivered mix against this render by cross-correlation (`baikal-sound check-sync`). |
| `cli.py` | The `baikal-sound` command. |

## Changing things

| To change | Edit |
|---|---|
| When the ice cracks, how far away, how big | `score.py`: `BOOMS`, `CRACKS`, `GROANS`, `TICK_*`. |
| How loud a layer sits in the mix | `mix/mixer.py`: `LEVELS`. Each entry is a target dBFS RMS over a window, or a linear peak. |
| How much of a layer goes to which reverb | `mix/reverb.py`: the `sends` of `SHORT` and `LONG`. |
| Horn timing, frost arcs, creaks, compressor | `score.py`. |
| The sound of one event | Its function in `sources/`, for example `ice.boom`, `rail.joint_hit` or `horn.typhon`. |
| Train speed, length, start, camera path, wind | `Scene(...)`: pass your own values, or edit `scene.py` and `geometry/camera.py`. |
| Another evening with the same score | `--seed`. |

Keep the design rules when changing sounds:
- no music, chimes, bells or tonal pads;
- no filter whose frequency moves, because that is what reads as "whoosh";
- everything broadband and placed from the scene.

## Reproducibility

The builders share one random stream (`seed`, default 505) in the fixed `BUILD_ORDER`. The same seed therefore gives the same result, while reordering the builders changes the noise in every later stem (but not its timing or level). `typhon`, the wind, snow and forest noise, the rolling roar's base and the reverbs have their own fixed seeds.

This package reproduces the original project's v4 soundtrack script (`audio_v4ref.py`):
- **Bit-identical:** the camera path, the branch-snow events and 8 of 11 stems (joints, rolling, flange, loco, panto, horn, branch, ice). The train and branch-snow group WAVs have the same SHA-256 as the original's.
- **Within 2.4e-8:** the three gust-driven stems (wind, snow, forest). The gust field is a NumPy port of the renderer's C function, which was compiled with `-ffast-math`.
- **Final 16-bit mix:** 81 of 2,880,000 samples differ, each by 1 LSB.

Run the tests with:

```bash
pip install -e ".[dev]"
```

```bash
pytest
```

The full-render regression takes about 20 s.

## Checking against a delivered mix

`check-sync` compares a delivered film mix with this render. The mix minus its lake-only render leaves the train, which is cross-correlated with this package's train group, window by window. Branch snow is compared by envelope.

```bash
baikal-sound render --groups
```

```bash
baikal-sound check-sync --mix film_mix.wav --lake film_mix_lake_no_train.wav --ice film_mix_ice_only.wav
```

A lag of 0 ms in every window means the sound lines up with the picture. Against the v5.1 film mix, this render gives a train correlation of 0.850 at 0 ms (0.57-0.88 per window).

## Where it came from

This is the sound part of a 30-second animation of a train along Lake Baikal. The rendering code (meshes, rasterizer, textures, particles) is left out. What the sound needed from the picture has been reduced to plain data and small NumPy modules:
- the camera path;
- the track curve;
- the train layout;
- the gust field;
- the 197 trees snow slides off;
- the 40 branch-snow bursts. `tools/replay_branch_snow.py` derives these by replaying the picture's particle emitter, without the renderer.

The synthesis is the v3/v4 sound design. The later v5.1 mix (a physical model of the ice plus five CC BY 4.0 field recordings) was made in a separate package that is not part of this repository.

## Requirements

- Python 3.10+
- NumPy
- SciPy
- matplotlib (optional, for the spectrogram)

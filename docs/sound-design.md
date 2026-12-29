# Sound design

Effects only. The shot is set on the south shore of Lake Baikal, beside a railway that follows the shoreline. It is late winter at sunset, about -20 °C, and a cold wind blows down from the mountains along the shore. The camera flies over the ice:
- it starts 250 m out from the track and 74 m up;
- it comes down to 27-34 m from the track and about 15 m up as the train passes (18-23 s);
- it climbs away at the end.

## Design rules

- **Realistic, not designed.** No music, chimes, bell-like tones or synth pads.
- **No "whoosh".** An earlier wind used a band-pass whose centre frequency rode up and down with each gust, plus resonant "howl" filters. It read as a repeated synthetic "fwoooo" about every 6 s.
  - Here every filter is fixed. Gusts change gain and spectral tilt only, by cross-fading fixed bands.
  - There is no long dispersive "pew" sweep on the ice either.
  - The gear mesh is kept far too low to read as a whine.
- **Weather and ice stay prominent.** The train is the event, but the place is the lake.
- **Everything is placed.** Every source has a position:
  - it gets a gain of `1 / (1 + d / ref)`, a pan from its bearing, air delay at 319 m/s and a distance low-pass;
  - moving sources go through a variable delay line, so their Doppler shift is physical.
- **Picture sync by construction.**
  - Rail joints sit where the picture's joints are.
  - The gust that bends the trees drives the wind.
  - Snow slides off branches at the picture's particle bursts.
  - Frost arcs flash at the same times as the sound's arcs.
  - The horn is timed from the engine's closest pass.

## Weather

**Wind.** Decorrelated pink noise per ear, filtered into three fixed Butterworth bands:
- dark hush, below 320 Hz;
- body, 220-1700 Hz;
- bright edge, 1.5-6.5 kHz.

The bands are cross-faded by gust strength, with exponents that tilt the spectrum brighter in strong gusts. The gust is `geometry.gust`, the same travelling field that bends the trees in the picture, sampled at the camera and mixed with a slow random component. The right ear hears it 0.35 s later, and a slow audio-rate flutter adds life.

**Blowing snow.** Grains hit the smooth ice at a rate of `3200 · (g - 0.12)^2.2 + 60` per second, so it is nearly silent until the gust passes a saltation threshold. There is also a high drift hiss. The layer gets quieter as the camera climbs.

**Taiga.** Needle hiss (550 Hz-6 kHz) with a granular flutter. Its swell is the gust at the forest edge times the camera's proximity to the trees, so it is loud only when the camera is near the forest and the gust is in it. Two frozen trunks creak, each at the tree nearest the camera at that moment: irregular stick-slip pulses through broad wood resonances (300-900 Hz and 700-1800 Hz).

**Branch snow.** At each burst there is a rustle (1.5-6 kHz and 400-1500 Hz), then about a second later a soft, low landing.

## Baikal ice

At sunset the sheet cools and contracts, so it cracks.
- **Booms.** Distant cracks in the main sheet, 450-1100 m away: a low cannon thump (below 110 Hz), a longer roll (below 70 Hz) and 3-5 late rumbles, with a faint snap on top.
- **Near cracks.** 140-320 m away, each with three parts:
  - a rifle-shot snap;
  - a tearing run of micro-fractures lasting 0.15-0.45 s, decaying as the crack travels;
  - a dull thud from the plate.

  At these distances dispersion is too small to make the long "pew" sweep, so there is none.
- **Pressure ridges.** Irregular stick-slip pulses through broad low bands (60-220 Hz and 200-600 Hz), with grit.
- **Micro-cracks.** A Poisson process (1.4/s) of 1-2 ms clicks, 25-160 m away.

Every ice source is placed on the open ice: `Listener.lake_point` fans out from the requested bearing until the point is at least 25 m lakeward of the track. The ice sends heavily to the long reverb, the bay and the hills.

## The train

The train consists of an electric locomotive and 12 cars. It travels at 14 m/s (about 50 km/h) on 25 m rails with aligned joints.

**Joints.** Every one of the 54 axles crosses every joint. Each hit has four parts:
- the step-up click;
- a 1.3-5.2 kHz metallic edge (noise, no sine partials);
- the unsprung mass thumping down (below 170 Hz, heavier under the loco);
- the sleeper and ballast knock.

The bogie geometry gives the rhythm: the loco's Co-Co bogies (2.3 m axle spacing) go "ta-ta-tam", and the cars' 2.4 m bogies go "ta-tam" in pairs.

**Rolling.** Every bogie adds roar (300-2600 Hz), low rumble (below 120 Hz) and snow hiss (2.8-9 kHz), with its own slow swell.

**Flange.** On curves tighter than about 420 m radius, a gated broadband rub (1.8-6 kHz).

**Machinery.** A moving source at the loco's centre, 3 m up:
- traction-motor fan roar with a faint 242 Hz blade-pass band;
- the 100 Hz transformer hum series (2nd and 6th harmonics stronger);
- gear mesh at 82 teeth (292 Hz at 14 m/s) with slight jitter;
- an air compressor: three-cylinder thumps at 850 rpm, cycling from 11 to 26 s.

**Pantograph.** Steady 2.5-9 kHz hiss with four frost arcs (13.2, 15.9, 17.4, 20.6 s): sparse crackle plus a 100 Hz buzz.

**Typhon.** The air horn has a 370 Hz fundamental and is modeled as a diaphragm valve:
- Rosenberg-type flow pulses: slow opening, quick closing;
- pitch starts about 7.5% flat and rises as the pressure builds, with period jitter and shimmer;
- a rough fall-off as the pressure collapses (alternate cycles weaker);
- radiated through the bell: high-passed, with a broad lift and no narrow resonance.

One 2 s blast starts 1 s before the engine's closest pass (16.63 s in this cut). Echoes come back off the forested cutting (0.42 s), the forest edge (1.15 s) and the hills (2.6 s), each darker than the last.

## Mix

| Stem | Target | Short send | Long send |
|---|---|---|---|
| wind | -21.5 dBFS RMS, 0.5-29.5 s | | |
| snow | -29.0 dBFS RMS, 0.5-29.5 s | | |
| forest | -26.0 dBFS RMS, 12-28 s | 0.04 | |
| rolling | -23.5 dBFS RMS, 15-22 s | 0.05 | |
| joints | -20.5 dBFS RMS, 15-22 s | 0.10 | 0.03 |
| flange | -40.0 dBFS RMS, 12-24 s | 0.05 | |
| loco | -26.0 dBFS RMS, 13-18 s | 0.08 | |
| panto | peak 0.06 | 0.10 | |
| horn | -14.5 dBFS RMS over the blast | | 0.30 |
| ice | peak 0.85 | | 0.50 |
| branch | peak 0.12 | 0.20 | |

The two reverbs are:
- **Short:** 1.2 s, T60 0.7 s, dark above 4.5 kHz, early reflections at 45 and 110 ms, returned at 0.6.
- **Long:** 3.5 s, T60 2.6 s, dark above 2.5 kHz, early reflections at 210, 470 and 830 ms, returned at 0.7.

The master then:
1. fades in over 0.8 s and out over 0.9 s;
2. high-passes at 25 Hz;
3. sets the programme to -19 dBFS RMS;
4. runs a 4 ms lookahead limiter with a 120 ms release;
5. normalises peaks to 0.89 (-1 dBFS).

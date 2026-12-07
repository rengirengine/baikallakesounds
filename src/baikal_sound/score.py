"""The score: every hand-placed event, in film seconds. Retime the sound here.

Events that follow the picture by construction (rail joints, branch snow, the horn's
closest pass, gusts) are computed from the scene instead and are not listed here.
"""

# --- the train ---------------------------------------------------------------
COMPRESSOR_ON = (11.0, 26.0)            # KT-6 compressor cycling (fades in over 1 s around the start, out over the last 1 s)
ARC_TIMES = (13.2, 15.9, 17.4, 20.6)    # frost arcs at the pantograph (the picture flashes at the same times)
HORN_SEARCH = (11.0, 22.0)              # window searched for the engine's closest pass
HORN_LEAD = 1.0                         # the typhon starts this long before the closest pass
HORN_DURATION = 2.0                     # one long "attention" blast

# --- weather -------------------------------------------------------------------
CREAK_TIMES = (17.6, 21.4)              # frozen trunks creaking (the nearest tree at that moment)

# --- Baikal ice ------------------------------------------------------------------
# Distances (m) and bearings (deg, 0 = where the camera looks, + = right) are from the
# camera at that moment; Listener.lake_point keeps every source on the ice.
BOOMS = (   # (t, distance, size, bearing): distant cracks in the main sheet
    (1.4, 1100, 1.0, 35),
    (8.9, 650, 0.85, -70),
    (19.6, 800, 0.75, 120),
    (26.2, 450, 1.1, -30),
)
CRACKS = (  # (t, distance, bearing): near rifle-shot cracks with a short tearing run
    (3.3, 190, 25),
    (6.4, 280, -45),
    (11.9, 140, 70),
    (21.9, 210, -110),
    (24.4, 320, 150),
    (28.1, 240, 10),
)
GROANS = (  # (t, distance, duration, bearing): pressure ridges grinding
    (4.6, 150, 2.4, -20),
    (13.5, 170, 1.8, 100),
    (23.4, 160, 2.2, -60),
)
TICK_START = 0.2                        # scattered micro-cracks: a Poisson process
TICK_END = 29.5
TICK_RATE = 1.4                         # per second
TICK_DISTANCE = (25.0, 160.0)           # m
TICK_BEARING = (-150.0, 150.0)          # deg

# --- master ----------------------------------------------------------------------
FADE_IN = 0.8                           # s, matching the picture
FADE_OUT = 0.9

"""Score of the hand-placed events, with times in film seconds.

Edit this module to retime the sound. Events that follow the picture by construction,
such as rail joints, branch snow, gusts and the closest pass of the horn, are computed
from the scene and do not appear here.
"""

# --- the train ---------------------------------------------------------------
COMPRESSOR_ON = (11.0, 26.0)            # air compressor running time (s), with a 1 s fade-in around the start and a 1 s fade-out at the end
ARC_TIMES = (13.2, 15.9, 17.4, 20.6)    # frost arcs at the pantograph, matching the flashes in the picture
HORN_SEARCH = (11.0, 22.0)              # time window searched for the locomotive's closest pass
HORN_LEAD = 1.0                         # time from the start of the horn to the closest pass (s)
HORN_DURATION = 2.0                     # length of the single long warning blast (s)

# --- weather -------------------------------------------------------------------
CREAK_TIMES = (17.6, 21.4)              # creaks of frozen trunks, each placed at the tree nearest the camera

# --- Baikal ice ------------------------------------------------------------------
# Distances (m) and bearings (degrees) are measured from the camera at the time of the
# event. A bearing of 0 points where the camera looks, and positive bearings turn right.
# Listener.lake_point ensures that each source lies on the ice.
BOOMS = (   # distant cracks in the main sheet as (t, distance, size, bearing)
    (1.4, 1100, 1.0, 35),
    (8.9, 650, 0.85, -70),
    (19.6, 800, 0.75, 120),
    (26.2, 450, 1.1, -30),
)
CRACKS = (  # nearby cracks with a rifle-shot snap and a short tearing run, as (t, distance, bearing)
    (3.3, 190, 25),
    (6.4, 280, -45),
    (11.9, 140, 70),
    (21.9, 210, -110),
    (24.4, 320, 150),
    (28.1, 240, 10),
)
GROANS = (  # grinding pressure ridges as (t, distance, duration, bearing)
    (4.6, 150, 2.4, -20),
    (13.5, 170, 1.8, 100),
    (23.4, 160, 2.2, -60),
)
TICK_START = 0.2                        # scattered micro-cracks, timed as a Poisson process
TICK_END = 29.5
TICK_RATE = 1.4                         # mean events per second
TICK_DISTANCE = (25.0, 160.0)           # m
TICK_BEARING = (-150.0, 150.0)          # degrees

# --- master ----------------------------------------------------------------------
FADE_IN = 0.8                           # fade-in length matching the picture (s)
FADE_OUT = 0.9

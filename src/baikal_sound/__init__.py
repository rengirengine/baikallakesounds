"""baikal_sound: a procedural, physically placed soundtrack for a winter Lake Baikal shot.

    from baikal_sound import render
    st = render()            # Soundtrack: st.L, st.R, st.stems, st.info
    print(st.report())

Layers: Kultuk wind, blowing snow, taiga, snow sliding off branches, Baikal ice (booms,
cracks, ridge groans, micro-cracks), and a VL60PK train (rail joints, rolling, flange,
machinery, pantograph, typhon), each placed from the camera path, layered with target
levels and two reverbs, then mastered.
"""
from .constants import DURATION, SR
from .render import Soundtrack, render
from .scene import Scene

__all__ = ['DURATION', 'SR', 'Soundtrack', 'render', 'Scene']
__version__ = '0.1.0'

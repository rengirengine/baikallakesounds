"""Procedural, physically placed soundtrack for a winter shot of Lake Baikal.

    from baikal_sound import render
    st = render()            # Soundtrack with st.L, st.R, st.stems and st.info
    print(st.report())

The soundtrack contains wind, blowing snow, the taiga, snow sliding off branches and
the lake ice with booms, cracks, ridge groans and micro-cracks. It also contains an
electric train with rail joints, rolling noise, flange rub, machinery, the pantograph
and an air horn. Each layer is placed relative to the camera path and set to a target
level. The leveled layers are summed with two reverb returns before mastering.
"""
from .constants import DURATION, SR
from .render import Soundtrack, render
from .scene import Scene

__all__ = ['DURATION', 'SR', 'Soundtrack', 'render', 'Scene']
__version__ = '0.1.0'

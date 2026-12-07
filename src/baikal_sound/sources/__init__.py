"""Sound sources. Each builder takes a RenderContext and returns one Stem.

The builders share the context's random stream, so BUILD_ORDER is part of the design:
reordering them changes the noise in every later stem (not the timing or levels).
"""
from .branch_snow import branch_snow
from .horn import horn
from .ice import ice
from .locomotive import machinery, pantograph
from .rail import flange, joints, rolling
from .weather import forest, snow, wind

BUILD_ORDER = (
    ('joints', joints),
    ('rolling', rolling),
    ('flange', flange),
    ('loco', machinery),
    ('panto', pantograph),
    ('horn', horn),
    ('wind', wind),
    ('snow', snow),
    ('forest', forest),
    ('branch', branch_snow),
    ('ice', ice),
)

__all__ = ['BUILD_ORDER', 'branch_snow', 'horn', 'ice', 'machinery', 'pantograph', 'flange', 'joints',
           'rolling', 'forest', 'snow', 'wind']

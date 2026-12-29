"""Sound sources. Each builder takes a RenderContext and returns one Stem.

The builders share the random stream of the context. For this reason, BUILD_ORDER is
part of the design. Reordering the builders changes the noise in later stems, while the
timing and the levels stay the same.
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

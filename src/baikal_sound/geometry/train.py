"""Train layout as a sound source, with an electric locomotive and passenger cars.

The module models the bogie and axle positions behind the locomotive's front coupler.
Offsets are in meters, measured backward along the track.
"""
from dataclasses import dataclass

# locomotive
L_CPL = 10.40               # half the length over the coupler axes (20.8 m)
BOGIE_X = 5.20              # distance of each bogie pivot from the body center (m)
AXLE_DX = 2.30              # axle spacing in the three-axle (Co-Co) bogies (m)
R_WHEEL = 0.625             # wheel radius for 1250 mm wheels (m)
GEAR_TEETH = 82             # teeth on the axle gear, for a gear ratio of 82 to 30

# passenger cars
CAR_CPL = 12.27             # half the length over the couplers (24.54 m)
CAR_BOGIE = 8.50            # half the distance between bogie pivots (17 m)
CAR_AXLE = 1.20             # half the bogie wheelbase (2.4 m)
GAP = 0.0                   # gap between couplers (m)
CAR_PITCH = 2 * CAR_CPL

HORN_OFFSET = L_CPL - 8.75  # air horn position, near the front of the cab
HORN_HEIGHT = 4.55
PANTO_OFFSET = L_CPL + 6.4  # position of the pantograph's contact strip
PANTO_HEIGHT = 6.0
MACHINERY_HEIGHT = 3.0      # height of the traction motors, fans and transformer (m)


@dataclass(frozen=True)
class Consist:
    """Consist of one locomotive followed by ``n_cars`` passenger cars."""
    n_cars: int = 12

    @property
    def layout(self):
        """Return ``(name, front pivot offset, rear pivot offset)`` for each vehicle, from front to back."""
        items = [('loco', L_CPL - BOGIE_X, L_CPL + BOGIE_X)]
        for i in range(self.n_cars):
            c = 2 * L_CPL + GAP + CAR_CPL + i * (CAR_PITCH + GAP)
            items.append(('car%d' % i, c - CAR_BOGIE, c + CAR_BOGIE))
        return items

    def axles(self):
        """Return ``(offset, is_locomotive)`` for each axle, sorted from front to back."""
        out = [(L_CPL + b + a, True) for b in (-BOGIE_X, BOGIE_X) for a in (-AXLE_DX, 0.0, AXLE_DX)]
        for _, a, b in self.layout[1:]:
            out += [(p + d, False) for p in (a, b) for d in (-CAR_AXLE, CAR_AXLE)]
        return sorted(out)

    def bogies(self):
        """Return ``(pivot offset, is_locomotive)`` for the front pivots of all vehicles, followed by their rear pivots."""
        lay = self.layout
        return [(a, n == 'loco') for n, a, _ in lay] + [(b, n == 'loco') for n, _, b in lay]

    def length(self):
        return 2 * L_CPL + self.n_cars * (CAR_PITCH + GAP)

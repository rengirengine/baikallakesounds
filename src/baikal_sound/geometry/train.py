"""The train as a sound source: a VL60PK electric locomotive and Soviet passenger cars.

Only what the sound needs: where every bogie and axle sits behind the locomotive's
front coupler. All offsets are in metres, measured backwards along the track.
"""
from dataclasses import dataclass

# VL60PK locomotive
L_CPL = 10.40               # half length over the coupler axes (20.8 m)
BOGIE_X = 5.20              # bogie pivots from the body centre
AXLE_DX = 2.30              # Co-Co bogie: axles 2.3 m apart
R_WHEEL = 0.625             # wheel radius (1250 mm wheels)
GEAR_TEETH = 82             # VL60PK gear ratio 82:30

# passenger cars
CAR_CPL = 12.27             # half length over couplers (24.54 m)
CAR_BOGIE = 8.50            # 17 m between bogie pivots
CAR_AXLE = 1.20             # 2.4 m bogie wheelbase
GAP = 0.0                   # couplers meet
CAR_PITCH = 2 * CAR_CPL

HORN_OFFSET = L_CPL - 8.75  # the typhon sits near the cab front
HORN_HEIGHT = 4.55
PANTO_OFFSET = L_CPL + 6.4  # the pantograph's contact strip
PANTO_HEIGHT = 6.0
MACHINERY_HEIGHT = 3.0      # traction motors, fans, transformer


@dataclass(frozen=True)
class Consist:
    """A locomotive followed by ``n_cars`` passenger cars."""
    n_cars: int = 12

    @property
    def layout(self):
        """(name, front pivot offset, rear pivot offset) for every vehicle, front to back."""
        items = [('loco', L_CPL - BOGIE_X, L_CPL + BOGIE_X)]
        for i in range(self.n_cars):
            c = 2 * L_CPL + GAP + CAR_CPL + i * (CAR_PITCH + GAP)
            items.append(('car%d' % i, c - CAR_BOGIE, c + CAR_BOGIE))
        return items

    def axles(self):
        """(offset, is_locomotive) for every axle, sorted front to back."""
        out = [(L_CPL + b + a, True) for b in (-BOGIE_X, BOGIE_X) for a in (-AXLE_DX, 0.0, AXLE_DX)]
        for _, a, b in self.layout[1:]:
            out += [(p + d, False) for p in (a, b) for d in (-CAR_AXLE, CAR_AXLE)]
        return sorted(out)

    def bogies(self):
        """(pivot offset, is_locomotive): every front pivot, then every rear pivot."""
        lay = self.layout
        return [(a, n == 'loco') for n, a, _ in lay] + [(b, n == 'loco') for n, _, b in lay]

    def length(self):
        return 2 * L_CPL + self.n_cars * (CAR_PITCH + GAP)

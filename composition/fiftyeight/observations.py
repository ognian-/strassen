"""LVIII. When information can be paid for after a prefix."""

from time import perf_counter

from . import _observations_digits as digits
from . import _observations_exchange as exchange
from . import _observations_faces as faces
from . import _observations_guards as guards
from . import _observations_harmonics as harmonics
from . import _observations_incidence as incidence
from . import _observations_lifts as lifts
from . import _observations_north as north
from . import _observations_rdic as rdic
from . import _observations_six as six
from . import _observations_transport as transport
from . import _observations_union as union


def run(times=None, inputs=None):
    if times is None:
        times = {}
    out = {}
    for name, panel in (
        ("lifts", lifts.run),
        ("harmonics", harmonics.run),
        ("digits", digits.run),
        ("faces", faces.run),
        ("paths", six.run),
        ("rdic", rdic.run),
        ("union", union.run),
        ("incidence", incidence.run),
        ("transport", transport.run),
        ("rights", guards.run),
        ("north", north.run),
        ("exchange", exchange.solve),
    ):
        start = perf_counter()
        out[name] = panel()
        if name == "north":
            out["joint"] = [north.nested(A) for A in out["north"]]
            out["return"] = north.edit(out["north"])
        times[name] = perf_counter() - start
    return out

"""LVII. Measurements retained before a tariff, interruption or error."""

from . import observations_digits as digits
from . import observations_exchange as exchange
from . import observations_faces as faces
from . import observations_harmonics as harmonics
from . import observations_lifts as lifts
from . import observations_paths as paths
from . import observations_rdic as rdic
from . import observations_transport as transport
from . import observations_union as union


def run(times=None, inputs=None):
    return {
        "transport": transport.controls(),
        "faces": faces.witnesses(),
        "paths": paths.prices(),
        "incidence": paths.deadline_split(),
        "digits": {"cuts": digits.cuts(), "trial": digits.trial()},
        "union": union.panels(),
        "lifts": {"spread": lifts.optimal(), "gate": lifts.bridge()},
        "rdic": {"forest": rdic.forest(), "controller": rdic.controller()},
        "harmonics": {
            "common": harmonics.common(),
            "second": harmonics.second(),
            "products": harmonics.products(),
        },
        "exchange": exchange.evaluate(),
    }

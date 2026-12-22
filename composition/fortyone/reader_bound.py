"""Match a scaled LP certificate to the actual chronological reader."""

from .common import get
from .certificate import verify


def run(times, inputs):
    z = get("certificate", inputs)
    v = verify(z["dual"], z["scale"])
    plan = get("readers", inputs)["plan"]
    profile = [sum(len(t[1]) == j for t in plan) for j in [1, 2, 3]]
    assert (
        sum(profile) == 83
        and v == z["bound"]
        and (profile[-1] - 1) * z["scale"] < v <= profile[-1] * z["scale"]
    )
    return dict(cost=profile[-1], cheaper=False, counts=profile, rows=len(z["dual"]))

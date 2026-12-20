"""Also permit equality in the pre-edit upper bound."""

from concurrent.futures import ProcessPoolExecutor
from .representations import scan
from .common import get
from .domains import across
from .finish import exhaust


def collect(z):
    return scan({}, None, 304 - z, [z])["orders"][z]


def augment(old, extra):
    return {
        str(z): [x + y for x, y in zip(old[str(z)], e, strict=True)]
        for z, e in extra.items()
    }


def run(times, inputs):
    old = get("ceiling", inputs)
    extra = {}
    with ProcessPoolExecutor(3) as pool:
        for z, current in zip(range(3, 6), pool.map(collect, range(3, 6)), strict=True):
            additions = []
            for g, h in zip(old[str(z)], current, strict=True):
                assert [v for v in h if v[1] < 303 - z] == g
                additions.append([v for v in h if v[1] == 303 - z])
            extra[str(z)] = additions
    panel = augment(old, extra)
    tests = across(panel, 304)
    jobs = [(t["z"], i, j, 304 - t["z"]) for t in tests for i, j, *v in t["remaining"]]
    result = exhaust(inputs, jobs, 0, panel)
    return dict(extra=extra, tests=tests, result=result)

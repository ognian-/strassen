from ..thirtythree.delay import cohorts, scan, held
from .common import get


def run(times, inputs):
    panel = cohorts(11, 17, budget=5)
    for d, length, n, h, _ in get("delay")["scan"]["cuts"]:
        roots = [i for i, (_, e) in panel[d, length].items() if len(e) <= 4]
        assert len(roots) == n and len(set(held(roots, length // 2)[-1])) == h
    return scan(panel, 11, 17)

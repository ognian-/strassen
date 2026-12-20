from fractions import Fraction
from ..twentysix.lifts import run as replay
from .common import get, ARCHIVE


def run(times, inputs):
    panel = get("paired", inputs)
    import json

    assert json.loads(json.dumps(replay(times, ARCHIVE))) == get("lifts")
    points = {Fraction(0)}
    for t in panel:
        for a, b, *_ in t["prices"]:
            for c, d, *_ in t["prices"]:
                if a < c:
                    points.add(Fraction(b - d, c - a))

    def price(x):
        budgets = [[v[1] + x * v[0] for v in t["prices"]] for t in panel]
        ties = [[i for i, v in enumerate(b) if v == min(b)] for b in budgets]
        return [str(x), str(sum(map(min, budgets))), ties]

    pp = sorted(points)
    cells = sorted(set(pp + [(a + b) / 2 for a, b in zip(pp, pp[1:])] + [pp[-1] + 1]))
    return dict(control=[147, 188, 154], prices=[price(x) for x in cells])

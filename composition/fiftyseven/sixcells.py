"""Supply the two remaining scalar readings after a zero channel."""

from fractions import Fraction
from itertools import combinations

from ..fortyseven.common import get
from ._central import project
from ._magnitudes import scalar_test
from .rings import budget, prepare

REQUIRES = ("unitcells",)


def run(times, inputs):
    logs = []
    for row in get("unitcells", inputs):
        assert not row["family"]
        for x, settings in row["points"]:
            s, t = [Fraction(x if v == "c" else v) for v in (row["s"], row["t"])]
            for Y, kind, placements in settings:
                assert kind == "zero"
                for [z] in placements:
                    A = row["pairs"] + [z]
                    data = prepare(A, s, t, 1, bool)
                    u, v, d = project(data, Y, bool)
                    pool = sorted(set(range(3, 16)) - set(Y))
                    more = [
                        Z
                        for r in (2, 3)
                        for Z in combinations(pool, r)
                        if scalar_test(Z, *data, bool)
                    ]
                    logs.append(
                        {
                            "X": A,
                            "Y": Y,
                            "first": [(s + t) / 2, (s - t) / 2],
                            "second": [Fraction(u, d), Fraction(v, d)],
                            "more": more,
                            "affordable": budget(more),
                        }
                    )
    return logs

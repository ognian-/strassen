"""Charge restoration separately when the crossing saturates the owner packing."""

import json

from ..fiftyfour._borrow import Routes
from ..fiftysix import firstvacancy as F
from ..fiftysix import latepacking as L
from ..fiftythree.owners import sources
from .movement import read

REQUIRES = ("movement",)


def inspect(j, B, earlier):
    P, _, T = F.supplies(B)
    I = set(L.INDEPENDENT)
    assert len(I) == len(P) == 83
    assert P[36] == {22, 155, 166} and P[2] == {22, 162, 190}
    assert [m for m in P + T if len(m & I) > 1] == [P[2], P[36]]
    assert not {22, 208} & I
    critical = [(155, 36), (166, 36), (162, 2), (190, 2)]
    for x, i in critical:
        assert x in I and [u for u, m in enumerate(P) if x in m] == [i]
        assert B.H[B.P[i]] not in B.unused
    assert [m for m in T if 155 in m] == [{155}]
    assert [m for m in T if 190 in m] == [{190}]
    assert sorted(sorted(m) for m in T if 162 in m) == [[22, 162], [162]]
    assert sorted(sorted(m) for m in T if 166 in m) == [[45, 166], [166]]
    assert all(not (m & {22, 155, 166, 162, 190}) for m in P[78:])
    assert [(i, sorted(m)) for i, m in enumerate(P) if m & {147, 78}] == [
        (53, [45, 147]),
        (74, [78, 116]),
        (75, [78, 84, 211]),
    ]
    assert sorted(sorted(m) for m in T if m & {78, 147}) == [[78], [78, 147], [147]]
    out = []
    for (path, edited, _, prices, both), row in zip(
        read("firstvacancy")[j]["rows"], earlier["paths"], strict=True
    ):
        C = set(both[-1])
        a = path.index(45)
        assert path[a : a + 3] == [45, 147, 78]
        assert {2, 36} <= set(edited)
        assert not C & {45, 166, 87, 112, 78, 147}
        assert {155, 162, 190} <= C
        assert prices[-1] == row[-2]
        # Both displaced, sole double mask at 36, sole double mask at 2.
        out.append([prices[-1] + d for d in (3, 3, 4)])
    return out


def run(times, inputs):
    z = json.loads((inputs / "movement.json").read_text())
    original, rosters = sources()
    result = [
        inspect(j, Routes(original, r), z["transfer"]["rosters"][j])
        for j, r in enumerate(rosters)
    ]
    assert min(min(row) for study in result for row in study) == 111
    return {"minimum": 111, "charges": result}

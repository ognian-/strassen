"""Replay a finite nonnegative combination for every six-sector pattern."""

import json
from fractions import Fraction
from itertools import combinations
from pathlib import Path

from ..fortyseven.common import get
from . import _threeprices as t
from .coregraph import transport

REQUIRES = ("coregraph", "sevenplus")


def demands(boards, images):
    return {
        tuple(sorted(v))
        for _, _, sites in boards
        for perm in images
        for v in combinations([perm[i] for i in sites], 3)
    }


def certify(z, graph, triples, group, certificate, cap=109, thin=()):
    no = set()
    out = []
    assert certificate
    for j, (v, required, w) in enumerate(certificate):
        assert type(v) is int and -1 <= v < t.OFFSET
        assert (v == -1) == (j + 1 == len(certificate))
        yes = [] if v == -1 else [divmod(v, 3)]
        for a in required:
            assert len(a) == 3 and all(y % 3 == k for k, y in enumerate(a))
            assert tuple(sorted(y // 3 for y in a)) in triples
        extra = [([], a, -1) for a in required]
        rows = t.system(z, graph, cap, yes=yes, no=no, extra=extra, thin=thin)
        if isinstance(rows, str):
            assert rows == w
            out.append([v, 0, 0, w])
        else:
            f, g = t.bound(rows, w)
            assert f > cap * g
            out.append([v, len(required), len(w), str(Fraction(f, g))])
        if yes:
            no.update(t.orbit(yes[0], group))
    return out


def cases():
    with Path(__file__).with_name("_coreprices.json").open() as f:
        return json.load(f)


def run(times, inputs):
    images = transport()[1]
    core = get("coregraph", inputs)[0]
    graph = core["graph"]
    t.geometry(graph)
    D = demands(core["details"], images)
    profiles = {}
    for z, (name, proof) in zip(t.words(), cases(), strict=True):
        assert name == "".join(map(str, z))
        group = list(t.stabilizer(z, images))
        profiles[name] = certify(z, graph, D, group, proof)
    assert len(profiles) == 95
    extra = get("sevenplus", inputs)
    assert len(extra["panels"]) == 3 and all(len(p) == 110 for p in extra["panels"])
    assert extra["both"]["tables"][-1] == 0
    return {"minimum": 110, "triples": len(D), "cases": profiles}

"""Replay incoming closures before requiring fixed exterior destinations."""

from .common import get
from ..thirtythree import union
from functools import partial


def scan(catalogue, arrivals, groups, graph, domain, allowed, cover):
    new, ref = catalogue
    cases = []
    for (j, core, tests), old in zip(new, ref, strict=True):

        def replay(q):
            if not q:
                return None
            before = []
            after = []
            for v, H in q:
                pack = domain(v)[2]
                for i, (z, packet) in enumerate(arrivals[v]):
                    if z not in core:
                        before.append(
                            [
                                v,
                                i,
                                z,
                                next(
                                    (
                                        k
                                        for k, m in enumerate(H)
                                        if pack(packet) & ~m == 0
                                    ),
                                    -1,
                                ),
                            ]
                        )
                for i, (z, targets) in enumerate(domain(v)[4]):
                    if z not in core:
                        for k, m in enumerate(H):
                            after.append(
                                [
                                    v,
                                    i,
                                    z,
                                    k,
                                    next(
                                        (
                                            left
                                            for left, r in enumerate(targets)
                                            if m & ~r == 0
                                        ),
                                        -1,
                                    ),
                                ]
                            )
            assert all(t[-1] >= 0 for t in before)
            fail = [t for t in after if t[-1] < 0]
            return [len(before), len(after), len(fail), fail[:1]]

        for (edge, fixed, *_), (e, _, w) in zip(tests, old[-1], strict=True):
            assert edge == e
            cases.append([j, e, replay(w), replay(fixed)])
    return cases


def run(times, inputs):
    z = get("union", inputs)
    trials = union.run(
        times,
        inputs,
        [partial(scan, (v, t)) for v, (_, t) in zip(z, get("union"), strict=True)],
    )
    return [t["records"] for t in trials]

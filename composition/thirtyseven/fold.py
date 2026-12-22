"""Simultaneous obstruction for every literal partition in both orientations."""

from ..thirtytwo.fold import initial, BITS, ok
from ..thirtysix.certificate import certify
from .common import get, past
from math import prod
from functools import cache
from itertools import product


def run(times, inputs):
    result = []
    jobs = [q for q in past(35, "packets") if q[0][2]]
    for job, record in zip(jobs, get("certificate"), strict=True):
        import json

        assert json.loads(json.dumps(certify(job))) == record
        (x, y, _), arms, _ = job
        maximal = initial(x, y, candidates=True)
        owners = [[i for i, g in enumerate(maximal) if t in g] for t in range(512)]
        private = [[v for v in group if len(owners[v]) == 1] for group in maximal]
        assert len(private) == 228 and all(private)
        assert [
            tuple(sorted(set(t for t in h if len(owners[t]) == 1)))
            for h in arms[0]["proof"][0][:-1]
        ] == list(map(tuple, private))
        proof = certify(job, private)
        assert all(
            private[i] == list(maximal[i]) for i in proof["hosts"] + [proof["spare"]]
        )

        @cache
        def domain(a, b):
            return any(ok(tuple(sorted(set(g) | {a, b}))) for g in private)

        shortest = []
        for a, b, *_ in proof["edges"]:
            w = next(
                w
                for k in range(3)
                for w in product(BITS, repeat=k)
                if not domain(a | mask(w), b | mask(w))
            )
            shortest.append([a, b, w])
        result.append(
            dict(
                order=[x, y],
                maximal=maximal,
                private=private,
                choices=[[v, t] for v, t in enumerate(owners) if len(t) > 1],
                count=prod(map(len, owners)),
                proof=proof,
                shortest=shortest,
            )
        )
    return result


def mask(w):
    a = 0
    for v in w:
        a |= v
    return a

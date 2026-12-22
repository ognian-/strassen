"""All seven-input quadratic disclosures. Fingerprints reject, exact masks accept."""

from .common import get
from ..thirtythree.disclosure import signals
from ..thirtytwo.disclosure import coloring
from ._price import pricing
from collections import Counter, defaultdict
from itertools import combinations
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from random import Random
from math import comb


def screen(vectors, edges, cuts):
    masks = sorted({tuple(e) for cut in cuts for e in cut})
    membership = [
        sum(1 << j for j, t in enumerate(cuts) if list(e) in t) for e in masks
    ]
    rng = Random(3907)
    samples = []
    for e in masks:
        m = edges[e]
        row = []
        for _ in range(24):
            w = rng.getrandbits(m.bit_length()) & m
            if w.bit_count() % 2 == 0:
                w ^= m & -m
            row.append(w)
        samples.append(row)
    terms = {1 << j: x for j, x in vectors.items()}
    for a, b in combinations(vectors, 2):
        terms[(1 << a) | (1 << b)] = vectors[a] & vectors[b]
    raw = [str(len(masks)), str(len(terms)), str(len(cuts)), *map(str, membership)]
    for k, v in terms.items():
        raw.append(str(k))
        raw.extend(
            str(sum(((w & v).bit_count() % 2) << j for j, w in enumerate(row)))
            for row in samples
        )
    with TemporaryDirectory() as d:
        exe = Path(d) / "screen"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-fopenmp",
                Path(__file__).with_name("screen.cpp"),
                "-o",
                exe,
            ]
        )
        from os import environ

        log = check_output(
            [exe],
            input=" ".join(raw),
            text=True,
            env=dict(environ, OMP_NUM_THREADS="5"),
        )
    candidates = sorted(tuple(map(int, line.split())) for line in log.splitlines())
    a, b, total = candidates.pop(0)
    assert a == b == 0 and total == comb(len(vectors), 7) * (
        1 + 21 * 4 + 105 * 8 + 105 * 16
    )
    assert len(set(candidates)) == len(candidates)
    return total, candidates


def optimize(g, *_):
    W = Counter(x for x, a, b in g)
    A = sorted(W)
    idx = {v: i for i, v in enumerate(A)}
    edges = defaultdict(int)
    for x, a, b in g:
        edges[a, b] |= 1 << idx[x]
    full = (1 << len(A)) - 1
    cols = {}
    for j in range(64):
        v = sum(((x >> j) & 1) << i for i, x in enumerate(A))
        if v not in (0, full) and full ^ v not in cols:
            cols.setdefault(v, j)
    vectors = {v: k for k, v in cols.items()}
    cuts = get("harmonics")["cuts"]
    for row in cuts:
        nodes = sorted({v for e in row for v in e})
        assert len(nodes) == 14 and list(combinations(nodes, 2)) == list(
            map(tuple, row)
        )
    total, candidates = screen(vectors, edges, cuts)
    return finish(total, candidates, A, W, full, vectors, edges, cuts)


def finish(total, candidates, A, W, full, vectors, edges, cuts):
    quote = pricing(A, W)
    groups = defaultdict(list)
    passed = 0

    @cache
    def score(E):
        return coloring(E)

    for singles, a, b in candidates:
        active = tuple(i for i in vectors if (singles | a | b) >> i & 1)
        assert len(active) == 7
        sol = [(i,) for i in active if singles >> i & 1] + sorted(
            tuple(i for i in active if x >> i & 1) for x in [a, b] if x
        )
        mask = 0
        for t in sol:
            mask ^= vectors[t[0]] & vectors[t[-1]]
        if any(
            all(edges[tuple(e)] & v for e in cut)
            for v in [mask, mask ^ full]
            for cut in cuts
        ):
            continue
        passed += 1
        cert = []
        for v in [mask, mask ^ full]:
            z = score(tuple(sorted(e for e, m in edges.items() if m & v)))
            if z[0] > 13:
                break
            cert.append(z)
        if len(cert) == 2:
            groups[active].append(
                [quote(mask, active), quote(mask, (*active, 10)), sol, cert]
            )
    return dict(
        examined=total,
        screened=len(candidates),
        passed=passed,
        cuts=cuts,
        supports=[[k, len(v), sorted(v)] for k, v in sorted(groups.items())],
    )


def run(times, inputs):
    return signals(optimize)

"""All eight-input quadratic disclosures. Fingerprints reject, exact masks accept."""

from ..thirtynine.common import get
from ..thirtythree.disclosure import signals
from ..thirtytwo.disclosure import coloring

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
        src = Path(__file__).parents[1] / "thirtynine/screen.cpp"
        code = src.read_text()
        # Four untouched linear terms, up to two possibly overlapping products.
        code = code.replace(
            "tails.push_back(", "for(auto d:single) if(d.mask>c.mask) tails.push_back("
        )
        code = code.replace("| c.mask, a.mask,", "| c.mask | d.mask, a.mask,").replace(
            "^ c.sig}", "^ c.sig ^ d.sig}"
        )
        file = Path(d) / "all.cpp"
        file.write_text(code)
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-fopenmp",
                file,
                "-o",
                exe,
            ]
        )
        from os import environ

        log = check_output(
            [exe],
            input=" ".join(raw),
            text=True,
            env=dict(environ, OMP_NUM_THREADS="6"),
        )
    candidates = sorted(tuple(map(int, line.split())) for line in log.splitlines())
    a, b, total = candidates.pop(0)
    assert a == b == 0 and total == comb(len(vectors), 8) * (
        1 + 28 * 4 + 168 * 8 + 210 * 16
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
    from .common import get as control

    seven = {
        tuple(sorted(map(tuple, s)))
        for _, _, z in control("harmonics")["supports"]
        for _, _, s, _ in z
    }
    answers = []
    order = sorted(edges)

    @cache
    def score(E):
        return coloring(tuple(e for i, e in enumerate(order) if E >> i & 1))

    passed = 0
    graphs = {}
    banks = [[edges[tuple(e)] for e in cut] for cut in cuts]
    for singles, a, b in candidates:
        active = [i for i in vectors if (singles | a | b) >> i & 1]
        assert len(active) == 8
        terms = sorted(
            [(j,) for j in active if singles >> j & 1]
            + [tuple(j for j in active if m >> j & 1) for m in [a, b] if m]
        )
        mask = 0
        for t in terms:
            mask ^= vectors[t[0]] & vectors[t[-1]]
        if any(all(m & r for m in cut) for r in (mask, mask ^ full) for cut in banks):
            continue
        passed += 1
        E = tuple(
            sum(1 << j for j, e in enumerate(order) if v & edges[e])
            for v in [mask, mask ^ full]
        )
        if all(score(e)[0] <= 13 for e in E):
            parents = [
                t[0]
                for t in terms
                if len(t) == 1 and tuple(z for z in terms if z != t) in seven
            ]
            answers.append([terms, parents, graphs.setdefault(E, len(graphs))])
    return dict(
        total=total,
        candidates=len(candidates),
        passed=passed,
        edges=order,
        graphs=[[k, [score(e) for e in k]] for k in graphs],
        answers=answers,
    )


def run(times, inputs):
    return signals(optimize)

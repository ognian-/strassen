"""All nine-input quadratic disclosures. Fingerprints reject, exact masks accept."""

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


def screen(vectors, edges, cuts, wide):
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
        code = Path(__file__).with_name("index.cpp").read_text()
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
        runs = {}
        for degree in [0] if wide else [8, 9]:
            log = check_output([exe, str(degree)], input=" ".join(raw), text=True)
            rows = iter(log.splitlines())
            values = [tuple(map(int, line.split())) for line in rows]
            a, b, cores, consistent, nodes = values.pop()
            assert a == b == 0 and cores == 198766
            if wide:
                hist = [u[-1] for u in values[:37]]
                values = values[37:]
            candidates = sorted((x, min(i, j), max(i, j)) for x, i, j in values)
            assert len(set(candidates)) == len(candidates)
            if wide:
                return [cores, consistent, nodes], hist, candidates
            r = degree
            total = comb(len(vectors), r) * (
                1 + comb(r, 2) * 4 + 3 * comb(r, 3) * 8 + 3 * comb(r, 4) * 16
            )
            runs[r] = ((total, [cores, consistent, nodes]), candidates)
    return runs


def optimize(g, *_, wide=False):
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
    runs = screen(vectors, edges, cuts, wide)
    if wide:
        index, hist, candidates = runs
        bands = []
        for r in [6, 7, 23, 24, 25]:
            subset = [
                (a, b, c) for a, b, c in candidates if (a | b | c).bit_count() == r
            ]
            assert len(subset) == hist[r]
            result = finish((0, index), subset, full, vectors, edges, cuts, r, set())
            bands.append(
                [
                    r,
                    result["passed"],
                    len(result["graphs"]),
                    [z[:3] for z in result["answers"]],
                ]
            )
        return dict(index=index, hist=hist, bands=bands)
    from .common import get as control

    eight = {tuple(map(tuple, s)) for s, *_ in control("eighth")["answers"]}

    def encode(terms):
        return (
            sum(1 << j[0] for j in terms if len(j) == 1),
            *sorted((1 << i[0]) | (1 << i[1]) for i in terms if len(i) == 2),
        )

    chk = finish(*runs[8], full, vectors, edges, cuts, 8, eight)
    assert {tuple(row[:3]) for row in chk["answers"]} == set(map(encode, eight))
    out = finish(*runs[9], full, vectors, edges, cuts, 9, eight)
    out["control"] = [
        chk["total"],
        chk["candidates"],
        chk["passed"],
        len(chk["answers"]),
    ]
    return out


def finish(total, candidates, full, vectors, edges, cuts, degree, eight):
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
        assert len(active) == degree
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
                if len(t) == 1 and tuple(z for z in terms if z != t) in eight
            ]
            answers.append(
                [
                    singles,
                    a,
                    b,
                    sum(1 << j for j in parents),
                    graphs.setdefault(E, len(graphs)),
                ]
            )
    return dict(
        total=total[0],
        index=total[1],
        candidates=len(candidates),
        passed=passed,
        edges=order,
        graphs=list(graphs),
        answers=answers,
    )


def run(times, inputs):
    return signals(optimize)

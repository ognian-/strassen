"""Minimum stock and earliest release for balanced first questions."""

from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftynine.spiralrights import windows
from .rightsets_common import emit

# Rational dual candidates. Every inequality is rechecked using integers.
WEIGHTS = {
    (51, 2, 2): (
        26,
        180,
        {
            (1, 9): 4,
            (1, 14): 8,
            (3, 10): 10,
            (6, 14): 12,
            (10, 14): 14,
            (0, 2): 1,
            (0, 11): 1,
            (0, 12): 2,
            (2, 4): 1,
            (2, 11): 2,
            (4, 11): 1,
            (4, 13): 4,
            (4, 15): 6,
            (8, 11): 2,
            (11, 13): 2,
            (18154,): 12,
            (47381,): 8,
        },
    ),
    (51, 2, 0): (
        12,
        78,
        {
            (1, 9): 2,
            (1, 14): 6,
            (3, 10): 2,
            (5, 6): 1,
            (5, 9): 2,
            (5, 14): 1,
            (6, 14): 7,
            (10, 14): 8,
            (2, 11): 3,
            (2, 15): 1,
            (4, 11): 1,
            (4, 15): 3,
            (8, 11): 2,
        },
    ),
    (51, 3, 0): (
        12,
        117,
        {
            (1, 9): 2,
            (1, 14): 6,
            (3, 6): 3,
            (3, 10): 5,
            (5, 6): 1,
            (5, 9): 2,
            (5, 14): 1,
            (6, 14): 4,
            (10, 14): 5,
            (2, 11): 3,
            (2, 15): 1,
            (4, 11): 1,
            (4, 15): 3,
            (8, 11): 2,
        },
    ),
    (78, 2, 2): (
        6,
        40,
        {
            (2, 4): 1,
            (2, 15): 1,
            (3, 10): 2,
            (4, 15): 1,
            (5, 14): 2,
            (6, 14): 2,
            (10, 14): 4,
            (0, 8): 1,
            (0, 11): 1,
            (8, 11): 1,
            (50300,): 4,
        },
    ),
    (78, 2, 0): (
        50,
        292,
        {
            (2, 4): 5,
            (2, 5): 5,
            (2, 15): 10,
            (3, 10): 22,
            (4, 5): 5,
            (4, 15): 10,
            (5, 14): 7,
            (5, 15): 3,
            (6, 14): 7,
            (6, 15): 1,
            (10, 14): 28,
            (0, 8): 7,
            (0, 11): 7,
            (1, 9): 6,
            (1, 11): 8,
            (8, 11): 13,
            (11, 13): 2,
        },
    ),
    (78, 3, 0): (
        38,
        348,
        {
            (3, 6): 5,
            (3, 10): 13,
            (5, 14): 6,
            (6, 14): 7,
            (10, 14): 15,
            (1, 9): 2,
            (1, 11): 6,
            (11, 13): 2,
            (2, 4, 15): 8,
            (2, 5, 15): 4,
            (4, 5, 15): 4,
            (6, 14, 15): 2,
            (0, 8, 11): 12,
            (1, 9, 11): 2,
            (8, 11, 13): 4,
        },
    ),
    (79, 2, 2): (
        10,
        68,
        {
            (1, 9): 2,
            (1, 14): 5,
            (3, 4): 1,
            (4, 15): 2,
            (6, 14): 6,
            (9, 14): 2,
            (10, 14): 6,
            (2, 11): 2,
            (2, 12): 1,
            (8, 11): 2,
            (8, 12): 1,
            (50778,): 4,
        },
    ),
    (79, 2, 0): (
        4,
        26,
        {
            (1, 9): 1,
            (1, 14): 2,
            (3, 6): 1,
            (3, 10): 2,
            (4, 15): 1,
            (6, 14): 1,
            (9, 15): 1,
            (10, 14): 2,
            (2, 11): 1,
            (8, 11): 1,
        },
    ),
    (79, 3, 0): (
        4,
        39,
        {
            (1, 9): 1,
            (1, 14): 2,
            (3, 6): 1,
            (3, 10): 2,
            (4, 15): 1,
            (6, 14): 1,
            (9, 15): 1,
            (10, 14): 2,
            (2, 11): 1,
            (8, 11): 1,
        },
    ),
}
TAB, PHYS = windows()


def indices(word):
    while word:
        yield (word & -word).bit_length() - 1
        word &= word - 1


def obligations(i, d, b):
    halves = [TAB[i], 65535 ^ TAB[i]]
    labels = [p for h in halves for p in combinations(indices(h), 2)] + [
        (h,) for h in halves
    ]
    active = [j for j in range(len(TAB)) if PHYS[j] != PHYS[i]]
    cap, price, W = WEIGHTS[i, d, b]
    req = {p: d if len(p) == 2 else b for p in labels}
    for v in W:
        if len(v) == 3:
            assert d == 3 and all(p in req for p in combinations(v, 2))
            req[v] = 5
        assert v in req and W[v] > 0
    assert sum(req[v] * x for v, x in W.items()) == price

    def covers(v, j):
        if len(v) == 1:
            return (v[0] & TAB[j]).bit_count() == 4
        return len({TAB[j] >> a & 1 for a in v}) == 2

    raw = {}
    for j in active:
        z = sum(1 << l for l, v in enumerate(labels) if covers(v, j))
        slack = cap - sum(x for v, x in W.items() if covers(v, j))
        assert slack >= 0
        raw[j] = (z, slack)
    return raw, labels, (price + cap - 1) // cap


def census(i, d, b, stop, extra=0):
    raw, labels, n = obligations(i, d, b)
    n += extra
    cap, price, W = WEIGHTS[i, d, b]
    order = sorted(raw, key=lambda j: (raw[j][1], -raw[j][0].bit_count()))
    cuts = [
        sum(1 << k for k, j in enumerate(order) if raw[j][0] >> l & 1)
        for l in range(58)
    ]
    visited = [0] * (n + 1)
    out = []

    def visit(triple, double, open_, avail, k, slack, selected):
        visited[k] += 1
        if not open_:
            assert not k or extra
            solution = tuple(sorted(selected))
            out.append(solution)
            return stop(solution)
        if not k or (k < 2 and double or k < 3 and triple):
            return
        if k <= 3:
            for z in indices((open_, double, triple)[k - 1]):
                avail &= cuts[z]
        choices = min(
            (avail & cuts[z] for z in indices(triple or double or open_)),
            key=int.bit_count,
        )
        if choices.bit_count() < 1 + int(bool(double)) + int(bool(triple)):
            return
        for ell in indices(choices):
            avail ^= 1 << ell
            j = order[ell]
            z, fee = raw[j]
            if fee > slack:
                break
            fee += sum(W.get(labels[l], 0) for l in indices(z & ~open_))
            if fee <= slack and visit(
                triple & ~z,
                (double & ~z) | triple,
                (open_ & ~z) | double,
                avail,
                k - 1,
                slack - fee,
                selected + (j,),
            ):
                return True

    init = (1 << (58 if b else 56)) - 1
    visit(
        init if d == 3 else 0,
        init,
        init | ((3 << 56) if d == 3 else 0),
        (1 << len(order)) - 1,
        n,
        cap * n - price,
        (),
    )
    return visited, out


def tree(i, stock, d, fixed=False, release=False):
    lie = d == 3
    k = 4 + 2 * lie + int(fixed or release)

    def mass(c, s, n):
        return c.bit_count() * (1 + (n if lie else int(n > 0))) + s.bit_count()

    @cache
    def rec(c, s, n, bank, force=None):
        if (c | s).bit_count() <= 1:
            return (c | s).bit_length() - 1
        if n <= 0:
            return None
        queue = []
        for j in bank if force is None else [force]:
            x = TAB[j]
            kids = [(c & z, (s & z) | (c & ~z if lie else 0)) for z in (x, 65535 ^ x)]
            if c:
                kids.append((0, c))
            update = tuple(q for q in bank if PHYS[q] != PHYS[j])
            maxcost = max(mass(a, b, n - 1) for a, b in kids)
            if maxcost > 1 << (n - 1):
                continue
            queue.append((maxcost, j, kids, update))
        for _, j, children, update in sorted(queue):
            T = []
            for a, b in children:
                v = rec(a, b, n - 1, update)
                if v is None:
                    break
                T.append(v)
            else:
                return [j, *T]

    for root in stock if fixed else [None]:
        out = [rec(h, 0, k, tuple(stock), root) for h in (TAB[i], 65535 ^ TAB[i])]
        if None not in out:
            return out


def enlarge():
    with TemporaryDirectory() as d:
        path = Path(d) / "silence"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name("rightsets_silence.cpp")),
                "-o",
                str(path),
            ]
        )
        raw, labels, n = obligations(79, 2, 2)
        assert n == 7
        order = sorted(raw, key=lambda j: (raw[j][1], -raw[j][0].bit_count()))
        cap, price, W = WEIGHTS[79, 2, 2]
        out = []
        for k in (8, 9):
            A = [
                [len(order), k, k * cap - price, TAB[79]],
                [W.get(v, 0) for v in labels],
            ]
            A.extend([j, raw[j][1], raw[j][0], PHYS[j], TAB[j]] for j in order)
            payload = "".join(" ".join(map(str, row)) + "\n" for row in A)
            visits, covers, works, *S = map(
                int, check_output([path], input=payload.encode()).split()
            )
            out.append([k, visits, covers, S])
            print(k, visits, covers, S, flush=True)
            if works:
                assert len(S) == k
                return out
    raise AssertionError(out)


def replay(i, S, d, T, fixed):
    assert len(S) == len(set(S)) and all(PHYS[j] != PHYS[i] for j in S)
    assert not fixed or T[0][0] == T[1][0]
    depth = 5 + (d == 3) * 2 + fixed
    paths = []
    for x in range(16):
        for fault in [0, 1, -1] if d == 3 else [0, -1]:
            for lost in range(1, depth) if fault else [0]:
                v = T[1 - (TAB[i] >> x & 1)]
                W = [i]
                used = {PHYS[i]}
                while isinstance(v, list):
                    j = v[0]
                    assert j in S and PHYS[j] not in used
                    used.add(PHYS[j])
                    a = 1 - (TAB[j] >> x & 1)
                    if len(W) == lost:
                        a = 1 - a if fault == 1 else 2
                    W.append(j)
                    v = v[1 + a]
                assert x == v and len(W) <= depth
                if lost < len(W):
                    paths.append([x, lost, fault, W])
    assert max(len(t[-1]) for t in paths) == depth
    return paths


def run():
    roots = [i for i, q in enumerate(TAB) if q.bit_count() == 8]
    assert roots == [51, 78, 79] and len(TAB) == 144
    extra = enlarge()
    best = [
        [
            (1, 7, 43, 67, 80, 83, 93, 131),
            (29, 43, 80, 83, 93, 132, 141),
            (4, 7, 43, 70, 78, 83, 93, 131, 132, 142),
            (0, 7, 8, 70, 78, 83, 93, 131, 132, 142),
        ],
        [
            (60, 131, 9, 4, 127, 62, 7, 100),
            (0, 4, 35, 93, 110, 131),
            (131, 61, 4, 60, 8, 132, 93, 7, 127, 6),
        ],
        [
            extra[-1][-1],
            (29, 35, 43, 70, 77, 127, 142),
            (0, 12, 35, 67, 74, 82, 93, 131, 132, 141),
            (0, 12, 35, 70, 74, 78, 93, 131, 132, 141),
        ],
    ]
    rows = []
    for i, stocks in zip(roots, best, strict=True):
        vals = []
        for d, b in [(2, 2), (2, 0), (3, 0)]:
            keys, _, k = obligations(i, d, b)
            cap, price, W = WEIGHTS[i, d, b]
            vals.append([d, b, k, price, cap, sorted(W.items())])
        full = tuple(keys)
        halved = [
            [j for j in full if (TAB[j] & v).bit_count() == 4]
            for v in (TAB[i], TAB[i] ^ 65535)
        ]
        assert not set.intersection(*map(set, halved))
        if i != 78:
            assert not tree(i, full, 3)
        visits, short = census(i, 2, 2, lambda _: False)
        assert not any(tree(i, q, 2) for q in short)
        # Old minimum-depth stocks may also be used after a release.
        records = []
        for d, fixed, candidates in [
            (2, False, stocks[:1]),
            (2, True, stocks[1:2]),
            (3, False, stocks[2:]),
            (3, True, stocks[2:]),
        ]:
            for S in candidates:
                T = tree(i, S, d, fixed)
                if T:
                    records.append([d, fixed, S, T, replay(i, S, d, T, fixed)])
                    break
            else:
                assert i != 78 and d == 3 and not fixed, (i, d, fixed)
        rows.append(
            {
                "root": i,
                "halves": halved,
                "certificates": vals,
                "nodes": visits,
                "short": short,
                "attained": records,
            }
        )
    legacy = (15, 61, 4, 32, 7, 127, 132)
    assert not tree(78, legacy, 2)
    assert tree(78, legacy, 2, release=True)
    bad = [
        [x, y]
        for x, y in combinations(range(16), 2)
        if (TAB[78] >> x ^ TAB[78] >> y) & 1 == 0
        and sum((TAB[j] >> x ^ TAB[j] >> y) & 1 for j in legacy) < 3
    ]
    assert bad
    return {"results": rows, "extended": extra, "legacy": bad}


if __name__ == "__main__":
    emit(run)

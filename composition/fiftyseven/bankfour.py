"""Exact simultaneous tests on all equal four-bank placements of the first alphabet."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftysix.threebanks import worlds
from .shelltwo import checkout


def mask(t):
    return sum(1 << x for x in t)


def bits(x):
    while x:
        v = x & -x
        yield v.bit_length() - 1
        x ^= v


def families(T):
    assert set().union(*T) == set(range(32))
    I = [mask(t) for t in T]
    full = [v for v in I if v.bit_count() == 16]
    assert len(full) == 11
    intervals = [mask(range(i, i + 16)) for i in [7, *range(9, 17)]]
    assert all(v in full for v in intervals)
    maxima = [
        u
        for i, u in enumerate(I)
        if 5 <= u.bit_count() < 16 and not any(u & t == u for t in I[:i])
    ]
    B = []
    for A in combinations(range(7, 23), 4):
        # Equality in the sliding saturated windows gives 9..15 = 25..31.
        # The first move is of size two. It only equates the counts.
        x = mask(A)
        required = (x & 384).bit_count()
        other = x | ((x & 65024) << 16)
        for last in combinations((23, 24), required):
            y = other | mask(last)
            for low in range(128):
                v = y | low
                if any((v & t).bit_count() != 4 for t in full[:2]):
                    continue
                assert all((v & t).bit_count() == 4 for t in full)
                if all((v & t).bit_count() <= 4 for t in maxima):
                    B.append(v)
    B.sort()
    assert len(set(B)) == len(B)
    P = defaultdict(list)
    for i, x in enumerate(B):
        for y in B[i + 1 :]:
            if not (x & y):
                P[x | y].append((x, y))
    U = (1 << 32) - 1
    R = [
        (a, b, c, d)
        for t in P
        if (U ^ t) in P
        for a, b in P[t]
        for c, d in P[U ^ t]
        if b < c
    ]
    return I, B, R


def indep(V):
    span = {0}
    for v in V:
        if v in span:
            return False
        span.update([v ^ t for t in span])
    return True


def even(x):
    return x | (x.bit_count() % 2 << 4)


def optimal(V):
    # All four columns are even. For each desired column find the
    # unique potential of weight two, allowing complementary readings.
    cuts = []
    for i in range(4):
        h = next(
            (
                z
                for z in range(32)
                if z.bit_count() == 2
                and mask(j for j, v in enumerate(V) if (z & v).bit_count() % 2)
                == 1 << i
            ),
            None,
        )
        if h is None:
            return False
        cuts.append(h)
    assert indep(cuts)
    return any(
        s.bit_count() == 2 and all((s & h).bit_count() == 1 for h in cuts)
        for s in range(32)
    )


def legal(name, A):
    if name == "colours":
        return True
    if name == "anchors":
        try:
            for j in range(len(A)):
                checkout(4, A, j)
        except AssertionError:
            return False
        return True
    if name == "edges":
        return indep(tuple(mask(e) for e in A))
    assert name in ("independent", "tight")
    return indep(A) and (name == "independent" or len(A) < 4 or optimal(A))


@cache
def catalog(name):
    if name == "colours":
        options = list(range(4))
    elif name == "anchors":
        options = [(i, j) for i, j in combinations(range(5), 2) if (i - j) % 2]
    elif name == "edges":
        options = list(combinations(range(5), 2))
    else:
        options = [even(i) for i in range(1, 16)]
    valid = {
        mask(row)
        for t in range(1, 5)
        for row in combinations(range(len(options)), t)
        if legal(name, [options[v] for v in row])
    }
    assert all(
        (v ^ (1 << t)) in valid for v in valid if v.bit_count() > 1 for t in bits(v)
    )
    full = sorted(v for v in valid if v.bit_count() == 4)
    if name in ("colours", "independent"):
        seed = [tuple(bits(full[0]))]
    elif name == "anchors":
        seed = [p for v in full for p in permutations(bits(v))]
    else:
        moves = []
        for g in permutations(range(5)):
            if name == "edges":
                image = [tuple(sorted(g[x] for x in v)) for v in options]
            else:
                image = [mask(g[x] for x in bits(v)) for v in options]
            moves.append([options.index(e) for e in image])
        done = set()
        seed = []
        for v in full:
            for p in permutations(bits(v)):
                if p not in done:
                    seed.append(p)
                    done.update(tuple(g[x] for x in p) for g in moves)
        assert len(done) == 24 * len(full)
    return options, valid, seed


TESTS = ("colours", "anchors", "edges", "independent", "tight")


def examine(I, T):
    lines = [[len(I), len(T), len(TESTS)], I]
    for name in TESTS:
        choices, ok, seed = catalog(name)
        lines.extend([[len(choices), len(ok), len(seed)], sorted(ok), *seed])
    text = "\n".join(" ".join(map(str, v)) for v in [*lines, T]) + "\n"
    with TemporaryDirectory() as h:
        f = Path(h) / "check"
        check_call(
            [
                "g++",
                "-O3",
                "-std=c++20",
                Path(__file__).with_name("_bankfour.cpp"),
                "-o",
                f,
            ]
        )
        report = check_output([f], input=text, text=True)
    data = {}
    for ln in report.splitlines():
        v, *ans = ln.split()
        assert len(ans) == len(TESTS)
        data[int(v)] = dict(zip(TESTS, ans, strict=True))
    assert list(data) == T
    return data


def assignment(name, x, code):
    assert x.bit_count() == len(code)
    options = catalog(name)[0]
    return {i: options[int(v, 16)] for i, v in zip(bits(x), code, strict=True)}


def run(times, inputs):
    T = sorted(set(worlds()[1]), key=lambda x: (-len(x), x))
    I, B, R = families(T)
    U = sorted({x for p in R for x in p})
    data = examine(I, U)
    stats = {}
    for nm in TESTS:
        A = {x for x in U if data[x][nm] != "-"}
        winners = [p for p in R if all(x in A for x in p)]
        v = min(
            winners or [[]], key=lambda p: (max([x.bit_count() for x in p] or [0]), p)
        )
        sample = [[list(bits(x)), data[x][nm]] for x in v]
        for x in v:
            a = assignment(nm, x, data[x][nm])
            for t in T:
                sub = [a[w] for w in t if w in a]
                assert len(set(sub)) == len(sub) and legal(nm, sub)
        opt, ok, seed = catalog(nm)
        stats[nm] = {
            "options": opt,
            "subsets": len(ok),
            "seeds": len(seed),
            "accepted": len(A),
            "partitions": len(winners),
            "sample": sample,
        }
    profiles = Counter("".join(str(int(data[x][a] != "-")) for a in TESTS) for x in U)
    return {
        "size": len(T),
        "candidates": len(B),
        "used": len(U),
        "partitions": len(R),
        "checks": stats,
        "profiles": dict(sorted(profiles.items())),
    }

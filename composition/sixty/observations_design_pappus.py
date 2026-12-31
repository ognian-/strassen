"""One-slice entropy prices on every Pappus purchase and assignment."""

from collections import Counter
from itertools import combinations, permutations, product
from math import prod

from ..fiftynine.parity import ASKS, LINES, RADII

PRICE = {
    "r": 152815,
    "d": 9234,
    "b": 5023,
    "a": 100482,
    "A": 126697,
    "f": 50932,
    "F": 40394,
    "s": 90909,
}
N = 10**6
US = tuple("abcdefghi")
PARENTS = tuple("".join(c) for c in combinations(US, 6))


def price(P):
    parts = sorted((set(P) & set(a) for a in RADII), key=len)
    shape = tuple(map(len, parts))
    live = [l for l in ASKS if len(set(l) & set(P)) >= 2]
    if shape == (0, 3, 3):
        return {l: ("r" if len(l) == 2 else "d") for l in live}
    if shape == (2, 2, 2):
        return dict.fromkeys(live, "s")
    assert shape == (1, 2, 3)
    c = next(iter(parts[0]))
    b = next(next(iter(set(g) - parts[1])) for g in RADII if set(g) > parts[1])
    row = next(l for l in LINES if b in l and c in l)
    h = next(a for a in row if a not in (b, c))
    out = {}
    for l in live:
        if len(l) == 2:
            tag = "r" if set(l) <= parts[2] else "b"
        elif c in l:
            tag = "a" if h in l else "A"
        else:
            tag = "f" if h in l else "F"
        out[l] = tag
    assert Counter(out.values()) == Counter(r=3, b=1, a=1, A=2, f=2, F=2)
    return out


def letters(O):
    return [t for t in ASKS if len(set(t) & set(O)) >= 2]


def local():
    report = Counter()
    for P in PARENTS:
        tags = price(P)
        assert sum(PRICE[v] for v in tags.values()) <= N
        for O in combinations(P, 3):
            touched = letters(O)
            same = [t for t in touched if len(t) == 2]
            exc = [t for t in touched if len(t) == 3]
            v = [tags[t] for t in touched]
            report[tuple(sorted(v))] += 1
            if len(same) == 3:
                assert v == ["r"] * 3
            if len(exc) == 3:
                assert sorted(v) in (sorted("aAf"), sorted("AAF"), ["s"] * 3)
            if "b" in v:
                assert len(same) == 1 and len(exc) == 2
                assert prod(PRICE[tags[t]] for t in exc) >= PRICE["f"] ** 2
            if "d" in v:
                assert len(same) == 1 and len(exc) == 2
    return [[list(k), v] for k, v in sorted(report.items())]


def six():
    for H in combinations(
        [
            o
            for o in combinations(US, 3)
            if len(letters(o)) == 3 and all(len(t) == 3 for t in letters(o))
        ],
        3,
    ):
        if len({t for h in H for t in letters(h)}) == 9:
            return [*RADII, *map("".join, H)]
    raise AssertionError


def install(o, T, tags, kind):
    for p in PARENTS:
        if not set(o) <= set(p):
            continue
        z = price(p)
        if kind == "right" and "d" not in z.values():
            continue
        if kind == "left" and "b" not in z.values():
            continue
        if sorted(z[t] for t in T) == sorted(tags):
            return [p, o, T, tags]
    raise AssertionError((o, T, tags, kind))


def reconstruct():
    base = six()
    choices = []
    for o in base:
        T = letters(o)
        if o in RADII:
            opts = [install(o, T, "rrr", k) for k in ("right", "left")]
        else:
            opts = [install(o, T, k, "left") for k in ("aAf", "AAF")]
        choices.append(opts)
    special = []
    for j in (2, 3):
        plans = []
        for i, (O, indices) in enumerate(
            zip(
                ("adb", "age", "dgh", "bed", "bhf", "eha"),
                ((0, 5), (3, 8), (2, 7), (1,), (6,), (4,)),
                strict=True,
            )
        ):
            T = [*map(LINES.__getitem__, indices), O[:2]]
            tags = "rdd" if i < j else ("bff" if i == 2 else "bF")
            plans.append(install(O, T, tags, "right" if i < j else "left"))
        plans.append(install("cfi", letters("cfi"), "rrr", "left"))
        assert sorted(t for _, _, T, _ in plans for t in T) == sorted(ASKS)
        special.append(plans)
    counts = Counter()
    for r in range(245):
        for i, w in enumerate(choices):
            other = (3 * r + (i % 3)) >= (106 if i < 3 else 417)
            p, _, T, _ = w[int(other)]
            tags = price(p)
            counts.update(("3" if "d" in tags.values() else "2", tags[t]) for t in T)
    for plans in special:
        for p, O, T, _ in plans:
            assert set(T) <= set(letters(O))
            tags = price(p)
            for _ in range(3):
                counts.update(
                    ("3" if "d" in tags.values() else "2", tags[t]) for t in T
                )
    masses = [counts["3", "r"], counts["3", "d"], *(counts["2", t] for t in "rbaAfF")]
    assert masses == [333, 30, 1905, 21, 417, 1053, 423, 336]
    sizes = [6, 9, 3, 1, 1, 2, 2, 2]
    loads = [sum(masses[:2])] * 2 + [sum(masses[2:])] * 6
    assert prod((9 * c) ** c for c in masses) < prod(
        (s * n) ** c for c, s, n in zip(masses, sizes, loads, strict=True)
    )
    return {"six": choices, "seven": special, "counts": masses}


def symmetry():
    G = []
    for perm in permutations(RADII):
        for rows in product(*(permutations(t) for t in perm)):
            g = dict(
                zip("".join(RADII), "".join("".join(row) for row in rows), strict=True)
            )
            if all("".join(sorted(g[i] for i in t)) in LINES for t in LINES):
                G.append(g)
    orbits = {}
    for p in PARENTS:
        T = price(p)
        for t, k in T.items():
            if k == "s":
                continue
            u = min(
                ("".join(sorted(g[i] for i in p)), "".join(sorted(g[i] for i in t)))
                for g in G
            )
            if k == "r" and "b" in T.values():
                u = (u[0], "-")
            assert orbits.setdefault((int("d" in T.values()), k), u) == u
    assert len(set(orbits.values())) == 8
    return len(G)


def certificate():
    r, d, b, a, A, f, F, s = PRICE.values()
    assert r * F**6 > b * f**6
    q = min(a * A * f, A * A * F, s**3)
    good = r**9 * q**3
    tests = []
    for j in range(7):
        y = min(2 * j, 9)
        h = max(0, 9 - y - (6 - j))
        tests.append(
            r ** (3 + j) * b ** (6 - j) * d**y * f ** (2 * h) * F ** (9 - y - 2 * h)
        )
    loss = min(tests)
    assert (b * d) ** 9 * good >= loss**2
    assert 9 ** (18 * 252) * good**246 * loss**6 > N ** (18 * 252)
    return {"weights": PRICE, "good": good, "seven": tests}


def run():
    return {
        "prices": certificate(),
        "installation": local(),
        "witness": reconstruct(),
        "symmetry": symmetry(),
    }

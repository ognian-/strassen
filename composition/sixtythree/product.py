"""The rational sextic test with one common coefficient at every reading."""

from collections import Counter
from functools import lru_cache
from itertools import permutations

from ..lxii_hodge.verify import EXC, U, parts
from ..sixtyone.orbit import V
from ._write import emit

SEXTICS = list(parts(6))
MARKED = next(iter(V.values()))
CLASSES = {tuple(sorted(v)): v for v in V.values()}
UNITS = {tuple(sorted(w)): u for u, w in V.items()}
WORDS = {w for x in EXC for w in permutations(x)}


def reorder(x, p):
    return tuple(x[j] for j in p)


def fit(z, w):
    return all(i >= j for i, j in zip(z, w, strict=True))


def match(w):
    """Return a slot permutation taking w to this orbit's chosen label."""
    return tuple(w.index(i) for i in CLASSES[tuple(sorted(w))])


@lru_cache(None)
def options(z):
    """All compatible words for a sorted six-input target."""
    live = []
    for shape in EXC:
        if shape[0] % 3 != z[0] % 3 or not fit(z, shape):
            continue

        def extend(i, unused, head=()):
            if not unused:
                live.append(head)
                return
            for j, k in enumerate(unused):
                if z[i] < k:
                    break
                extend(i + 1, unused[:j] + unused[j + 1 :], (*head, k))

        extend(0, shape)
    return sorted(live)


def partners(z):
    order = tuple(sorted(range(6), key=z.__getitem__))
    p = tuple(order.index(i) for i in range(6))
    for w in options(reorder(z, order)):
        v = reorder(w, p)
        yield tuple((i - j) // 3 for i, j in zip(z, v, strict=True)), v


def incidence():
    idx = {x: j for j, x in enumerate(SEXTICS)}
    rules = [[] for _ in SEXTICS]
    shifts = {}
    for i, x in enumerate(SEXTICS):
        for v in V.values():
            z = tuple(3 * s + t for s, t in zip(x, v, strict=True))
            if max(z) > 32:
                continue
            col = []
            for other, w in partners(z):
                if other == x:
                    continue
                p = match(w)
                if p not in shifts:
                    shifts[p] = [
                        sum(((m >> j) & 1) << r for r, j in enumerate(p))
                        for m in range(64)
                    ]
                col.append(
                    (idx[other], idx[reorder(other, p)], idx[reorder(x, p)], shifts[p])
                )
            assert col
            rules[i].append(col)
        rules[i].sort(key=len)
    return rules


def peel(rules):
    """A fixed orbit's last axis is special. Transport the entire active set J."""
    alive = [set() for _ in range(64)]
    for m in range(32, 64):
        alive[m] = {
            i
            for i, x in enumerate(SEXTICS)
            if all(j != 5 or not (m & (1 << k)) for k, j in enumerate(x))
        }
    log = [[] for _ in range(6)]
    while True:
        for i in range(6):
            n = sum(len(alive[m]) for m in range(32, 64) if m.bit_count() == i + 1)
            if n or not log[i] or log[i][-1]:
                log[i].append(n)
        if not any(alive):
            break
        new = [set() for _ in range(64)]
        for m in range(32, 64):
            s = alive[m]
            for i in s:
                if all(
                    any(
                        u in s and r in alive[p[m]] and t in alive[p[m]]
                        for u, r, t, p in row
                    )
                    for row in rules[i]
                ):
                    new[m].add(i)
        assert new != alive
        alive = new
    return log


# Targets after dividing each label v into a common grade plus 3w.
BINARY = [
    (0, 3, 6, 9, 9, 10),
    (0, 4, 5, 9, 9, 10),
    (0, 4, 6, 7, 10, 10),
    (0, 4, 6, 8, 9, 10),
    (0, 4, 7, 7, 9, 10),
    (0, 5, 6, 7, 9, 10),
    (0, 6, 6, 7, 8, 10),
    (1, 4, 6, 7, 9, 10),
    (0, 2, 6, 8, 9, 10),
    (0, 2, 7, 7, 9, 10),
    (0, 4, 4, 8, 9, 10),
    (1, 2, 4, 8, 10, 10),
    (1, 2, 4, 9, 9, 10),
    (1, 2, 5, 8, 9, 10),
    (1, 2, 6, 7, 9, 10),
    (2, 2, 4, 8, 9, 10),
    (2, 5, 5, 6, 7, 10),
]


def read(z):
    grade = {37: 1, 35: 2}[sum(z)]
    return list(partners(tuple(3 * i + grade for i in z)))


def spread(rules):
    """Close binary implications. In original orientation keep whole label orbits."""
    rows = {}
    slot = {x: i for i, x in enumerate(SEXTICS)}
    orbit = {w: min(tuple((t * j) % 33 for j in w) for t in U) for w in WORDS}
    for z in BINARY:
        a, b = read(z)
        for p in permutations(range(6)):
            i, j = [(slot[reorder(x, p)], orbit[reorder(w, p)]) for x, w in (a, b)]
            rows.setdefault(i, set()).add(j)
            rows.setdefault(j, set()).add(i)
    seeds = [i for i, x in enumerate(SEXTICS) if x[5] == 5]
    assert len(seeds) == 5 and len(orbit) == 2880
    logs = []
    for seed in seeds:
        f, v = {seed}, {orbit[MARKED]}
        history = [[len(f), len(v)]]
        while True:
            add = {p for i in f for j in v for p in rows.get((i, j), ())}
            a, b = f | {i for i, _ in add}, v | {j for _, j in add}
            if a == f and b == v:
                break
            f, v = a, b
            history.append([len(f), len(v)])
        assert len(v) == 144 and all(i in f for i, x in enumerate(SEXTICS) if 5 in x)
        logs.append([SEXTICS[seed], history])
    assert sum(len(s) for s in rules) == 4935
    return logs


def remainder():
    # Order matters. Each recorded row determines a whole orbit by slot permutations.
    known = {"51", "33", "411", "3111", "321"}
    target = [
        (1, 4, 5, 8, 9, 10),
        (1, 5, 6, 7, 8, 10),
        (0, 4, 5, 7, 9, 10),
        (0, 3, 7, 8, 9, 10),
        (1, 2, 7, 8, 9, 10),
        (3, 4, 5, 7, 8, 10),
    ]
    log = []
    for z in target:
        types = [
            "".join(str(k) for k in sorted(x, reverse=True) if k) for x, _ in read(z)
        ]
        (new,) = [s for s in types if s not in known]
        log.append([z, types, new])
        known.add(new)
    assert len(known) == 11
    return log


def signed(w):
    return (-1) ** sum(a > b for j, b in enumerate(w) for a in w[:j])


def second():
    z = (0, 1, 5, 7, 9, 10)
    grade = 1
    terms = Counter()
    ans = []
    for shape in sorted(EXC):
        if shape[0] % 3 != grade:
            continue
        sums = [0] * 6
        for v in permutations(shape):
            for i in range(6):
                d = tuple(
                    zz - s // 3 + 11 * (j == i)
                    for j, (zz, s) in enumerate(zip(z, v, strict=True))
                )
                if min(d) < 0:
                    continue
                ways = sum(fit(d, x) for x in SEXTICS)
                terms[shape] += ways
                sums[i] += signed(v) * ways * (33 - v[i])
        ans.append([shape, terms[shape], sums, sum(sums)])
    assert [a[-1] for a in ans] == [6, 0]
    return {"target": z, "h": [31 - 3 * i for i in z], "by_shape": ans}


def run():
    rules = incidence()
    return {
        "marked": MARKED,
        "rows_per_orbit": sum(map(len, rules)),
        "no_aligned_51": peel(rules),
        "aligned_51": spread(rules),
        "two_way": [[z, read(z)] for z in BINARY],
        "last_six": remainder(),
        "square": second(),
    }


if __name__ == "__main__":
    emit(run)

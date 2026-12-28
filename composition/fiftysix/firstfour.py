"""When moving every shorter name cannot move the optimal purchase date."""

from collections import Counter
from itertools import combinations
from time import perf_counter

from ..fiftyfour._equal import Library, relations
from ..fiftyfour.common import past


def stable(A, k):
    a, b, c, _ = A
    return a == 0 or b == a + 1 or (k == 1 and c == b + 1)


def rule(w, k):
    # The first fourfold occurrence competes with the rest of the word.
    a, b, c, d = [j for j, t in enumerate(w) if not t]
    if b == a + 1:
        return (a + 1,)
    if k and c == b + 1:
        return (b + 1,)
    ranked = [(w[j + 1 :].count(w[j]), min(a, j) + 1) for j in (a - 1, a + 1) if j >= 0]
    value = max(x for x, j in ranked)
    if value:
        return tuple(j for x, j in ranked if x == value)
    if w.count(2) == 2 and len(w) == 9:
        assert (a, b, c, d) == (4, 6, 7, 8) and k == 0
        return tuple(
            sorted(
                [7]
                + [
                    j + 1
                    for j in range(len(w) - 1)
                    if w[j] == w[j + 1] == 1 and w[:j].count(1) == 0
                ]
            )
        )
    return None


def assignments(A, n):
    free = set(range(n)) - set(A)
    for B in combinations(sorted(free), 3):
        left = free - set(B)
        for C in combinations(sorted(left), min(2, len(left))):
            if len(left) == 4 and min(left) not in C:
                continue
            yield tuple(
                0 if i in A else 1 if i in B else 2 if i in C else 3 for i in range(n)
            )


def move(w, i):
    return tuple(0 if j == i else int(t == 0) if t != 2 else 2 for j, t in enumerate(w))


def check(L, n):
    groups = Counter()
    all_words = {}
    failures = Counter()
    for A in combinations(range(n), 4):
        observed = [set(), set()]
        for w in assignments(A, n):
            R = L.evaluate(w)
            all_words[w] = tuple(t[1] for t in R)
            for k, (_, dates) in enumerate(R):
                predicted = rule(w, k)
                if predicted is None:
                    failures[k] += 1
                else:
                    assert predicted == dates
                observed[k].add(dates)
                assert dates
        if n > 7:
            assert all(stable(A, k) == (len(observed[k]) == 1) for k in (0, 1))
        groups[tuple(len(S) for S in observed)] += 1
    summary = {
        "sample": len(all_words),
        "changes": sorted(groups.items()),
        "fallback": sorted(failures.items()),
    }
    if n == 9:
        summary["strata"] = strata(all_words)
    return summary


def strata(G):
    old = next(t for s, n, t in past(55, "swapcounts") if s == [4, 3, 2])
    rows = []
    for k in [0, 1]:
        C = Counter()
        exceptions = []
        for w, r in G.items():
            A = tuple(j for j, t in enumerate(w) if t == 0)
            if not stable(A, k):
                # The two pair sites either move to disjoint sites or retain one.
                near = any(
                    r[k] != G[z][k]
                    and all(x != 2 or y != 2 for x, y in zip(w, z, strict=True))
                    for z in assignments(A, 9)
                )
                d, h = (4, 2) if near else (6, 1)
            else:
                changed = any(r[k] != G[move(w, i)][k] for i in A)
                d, h = (6, 3) if changed else (8, 1)
                if not changed:
                    exceptions.append("".join(map(str, w)))
                    z = (2, w[1], 0, *w[3:])
                    assert (relations(w) ^ relations(z)).bit_count() == 8 and r[k] != G[
                        z
                    ][k]
            assert ((d, h) == (8, 1)) == (
                w[:3] == (0, 1, 2) if not k else w == (0, 1, 2, 1, 2, 0, 1, 0, 0)
            )
            C[d, h, h] += 1
        assert [[list(q), c] for q, c in sorted(C.items())] == old[k][0]
        rows.append([sorted(C.items()), sorted(exceptions)])
    return rows


def table(L):
    out = []
    for m in (2, 3, 4):
        for j in range(m - 1):
            for u in (1, 2):
                counts = [0] * m
                counts[j] = u
                out.append([list(counts), -L.price(L.pool, (), tuple(counts))[0]])
        for i, j in combinations(range(m - 1), 2):
            for a, b in [(1, 1), (1, 2), (2, 1)]:
                counts = [0] * m
                counts[i], counts[j] = a, b
                out.append([counts, -L.price(L.pool, (), tuple(counts))[0]])
    for triple in [(2, 1, 1, 0), (1, 2, 1, 0), (1, 1, 2, 0)]:
        out.append([triple, -L.price(L.pool, (), triple)[0]])
    return out


def run(times, inputs):
    lib = Library(past(54, "shelves"))
    out = {"prices": table(lib)}
    for n in (7, 9, 11):
        z = perf_counter()
        out[str(n)] = check(lib, n)
        times[str(n)] = perf_counter() - z
    return out

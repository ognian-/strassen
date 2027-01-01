"""Small obstruction counts, real block detours, and committed controls."""

from collections import Counter
from itertools import combinations, permutations, product

from ..fiftynine.addressjets import old
from ..fiftyseven.horizons_levels import layer
from ._write import emit


def shapes():
    cases = []
    for n in range(2, 18):
        for size in range(4):
            for positions in combinations(range(n), size):
                free = set(positions)
                if n == size == 2:
                    continue  # transpose one free 2-cycle
                if size == 3 and n <= 4:
                    continue  # reverse a free triangle
                a = sum((i + 1) % n in free for i in free)
                t = n - size
                assert a <= t
                if size == 1:
                    assert a < t
                cases.append([n, positions, a, t])
    return cases


def detours():
    rows = []
    for x, y, s in permutations(range(4), 3):
        for u in range(4):
            W = [(x, y), (y, s), (s, x)]
            if u in (x, y, s):
                while u != W[-1][0]:
                    W = W[1:] + W[:1]
            Q = [*W, (u, u)]
            history = [Q.copy()]
            moves = [(0, 3), (1, 2)]
            if u not in {x, y, s}:
                moves.extend([(0, 2), (3, 2)])
            for i, j in moves:
                (a, b), (c, d) = Q[i], Q[j]
                Q[i], Q[j] = (a, d), (c, b)
                assert sum(r == t for r, t in Q) <= 1
                history.append(Q.copy())
            assert sorted(Q) == sorted([(b, a) for a, b in W] + [(u, u)])
            rows.append([history, moves])
    return rows


def chains():
    x = old(63, "horizons_clock")["quotas"]
    table = []
    for row in x["boards"]:
        d = row["n"]
        for pair, n, plan in row["checks"]:
            if not plan:
                continue
            X, Y, keep, moves = plan
            assert set(pair) <= set(keep)

            def levels(X=X, Y=Y, d=d):
                return Counter(layer(a, b, d) for a, b in zip(X, Y, strict=True))

            h = [sorted(levels().items())]
            for i, j in moves:
                Y[i], Y[j] = Y[j], Y[i]
                counts = levels()
                assert counts[d] <= 1 and all(counts[j] for j in range(d))
                h.append(sorted(counts.items()))
            assert levels() == dict.fromkeys(range(d), 2)
            table.append([d, pair, h])
    return table


def regroup():
    # r=0, s=1. Replace two eligible early pairs by r-ports, using
    # one real block per early pair avoiding r. The target ports
    # receive their original labels under reverse reassignment.
    count = Counter()
    for x, y, u, v in product(range(5), repeat=4):
        if x == y or u == v or y == 1 or u == 1 or x == v:
            continue
        if not (x * y or u * v):
            continue
        targets = [(x, v), (u, 1), (1, y)]
        originals = [(x, y), (u, v)]
        h = sum(bool(a * b) for a, b in originals)
        Q = [(1, 0), (0, 1)]
        for a, b in originals:
            if a * b:
                Q.extend([(a, 0), (0, b)])
            else:
                Q.append((a, b))
        for a, b in targets:
            if a == 0 or b == 0:
                Q.remove((a, b))
            else:
                Q.remove((a, 0))
                Q.remove((0, b))
        assert not Q
        count[h] += 1
    return sorted(count.items())


def bills():
    def fee(n):
        return 2 * (n // 3)

    def other(n):
        # Twice the spare budget in a non-native component.
        return 3 * n - 3 if n <= 3 else 3 * n - 8

    for n in range(2, 18):
        assert other(n) >= 2 * fee(n)
        assert 3 * n - 3 >= 2 + 2 * fee(n)
        assert 3 * n - 3 + 1 >= 2 * fee(n + 1)
    records = []
    for a, b in product(range(2, 10), repeat=2):
        x = other(a) + 3 * b - 3 + 2 - 4 - 2 * fee(a + b)
        assert (x < 0) == ((a, b) == (4, 2))
        records.append([a, b, x])
    return records


def run():
    return {
        "bills": bills(),
        "cycles": shapes(),
        "detours": detours(),
        "ports": regroup(),
        "chains": chains(),
    }


if __name__ == "__main__":
    emit(run)

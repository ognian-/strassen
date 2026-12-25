"""First visits inside shortcut edges, product paths and signed returns."""

from collections import Counter
from fractions import Fraction as Q

from ..collatz_fractal import offset, step, subdivision, walk, word


def paths(x, n):
    z = x
    odd = 0
    history = [z]
    nodes = [0]
    for _ in range(n):
        if z % 2:
            z = 3 * z + 1
            history.append(z)
            odd += 1
        z //= 2
        history.append(z)
        nodes.append(len(history) - 1)
    assert len(history) == 1 + n + odd
    return history, nodes


def census():
    freq = Counter()
    witness = {}
    for n in range(1, 15):
        seen = {}
        for x in range(1, 4097):
            X = walk(x, n)
            A, B = paths(x, n)
            assert all((A[k], k - i) == X[i] for i, k in enumerate(B))
            v = seen.setdefault(X[-1], x)
            tests = {
                "first1": lambda y: y == 1,
                "first4": lambda y: y == 4,
                "first5": lambda y: y == 5,
                "overLimit": lambda y: y > 4096,
                "aboveStart": lambda y, x=x: y > x,
                "belowStart": lambda y, x=x: y < x,
            }
            for tag, f in tests.items():
                a = next((k for k, y in enumerate(A) if f(y)), None)
                b = next((k for k in B if f(A[k])), None)
                if a is not None:
                    freq[tag] += 1
                if a != b:
                    assert a not in B
                    key = tag + ("miss" if b is None else "late")
                    freq[key] += 1
                    witness.setdefault(key, [n, x, a, b, A, B])
            if x == v:
                continue
            Y = walk(v, n)
            C, D = paths(v, n)
            assert len(C) == len(A)
            first = next(i for i in range(len(A)) if A[i] == C[i])
            same = next(B[i] for i in range(n + 1) if X[i] == Y[i])
            marked = next(i for i in B if i in D and A[i] == C[i])
            assert first + 1 == marked == same and A[first] % 6 == 4
            assert (first in B) != (first in D)
            tag = (
                "interior"
                if first < marked
                else "different"
                if first < same
                else "same"
            )
            freq[tag] += 1
            witness.setdefault(tag, [n, x, v, first, marked, same, A, B, C, D])
    assert all(
        not freq[h + t]
        for h in ("first1", "first5", "belowStart")
        for t in ("late", "miss")
    )
    assert paths(0, 14) == ([0] * 15, list(range(15)))
    return freq, witness


def square(depth=16):
    counts = []
    for k in range(1, depth + 1):
        m = 1 << k
        for n in range(m):
            W = word(walk(n, k))
            # Complex test point (5+7i)/4, selected by the binary coordinate n.
            a, b = 5, 7
            for j, bit in enumerate(W):
                a = (1 + 2 * bit) * a + (bit << (j + 2))
                b = (1 + 2 * bit) * b
            s = sum(W)
            assert (a, b) == (5 * 3**s + 4 * offset(W), 7 * 3**s)
            # Images along both possible lifts, then resolution reduction.
            assert (step(n) ^ step(m + n)) & (m - 1) == m // 2
            assert step(n) % (m // 2) == step(n + m) % (m // 2)
            assert n % (m // 2) == (n + m // 2) % (m // 2)
            assert W[:-1] == word(walk(n ^ (m // 2), k - 1))
        counts.append([k, m])
    return counts


def chains(limit=16, depth=7):
    # Histories with the same oriented edge and prior exit indicator have the
    # same forward signed image, even though their domain lengths can differ.
    current = {(j, j + 1, False): (1, Q(1)) for j in range(limit)}
    original = subdivision(limit=limit)
    rows = []
    for k in range(depth):
        future = {}
        stats = Counter()
        boundary = Counter()
        lengths = Counter()
        for (u, v, ex), (count, length) in current.items():
            left, right = step(u), step(v)
            sign = 1 if right > left else -1
            assert left != right
            for t in range(left, right, sign):
                w = t + sign
                out = max(t, w) > limit
                key = t, w, out or ex
                qty, measure = future.get(key, (0, 0))
                mass = length / abs(right - left)
                future[key] = qty + count, measure + mass
                stats["segments"] += count
                stats["increasing"] += count * (sign > 0)
                stats["outside_now"] += count * out
                stats["first_exit"] += count * (out and not ex)
                stats["returned_now"] += count * (ex and not out)
                lengths["total"] += mass
                lengths["returned"] += mass * (ex and not out)
                boundary[t] -= count
                boundary[w] += count
        assert lengths["total"] == limit
        actual = {a: z for a, z in boundary.items() if z}
        endpoint = walk(limit, k + 1)[-1][0]
        assert actual == {0: -1, endpoint: 1}
        rows.append(
            [
                k + 1,
                stats,
                len(future),
                str(lengths["returned"]),
                sorted(actual.items()),
            ]
        )
        current = future
    for h, v in zip(original["refinements"], rows):
        assert all(h[key] == n for key, n in v[1].items())
        assert h["returned_length"] == v[3]
    return original, rows


def run(times, inputs):
    control, refined = chains()
    return {
        "pilot": control,
        "chains": refined,
        "product": square(),
        "ordinary": census(),
    }

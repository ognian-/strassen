"""Finite Collatz attachment controls and a constructive interval lemma.

Words are in forward order. The ordinary clock counts every halving.
No failed search is interpreted as nonconvergence.
"""

import json
from collections import Counter
from fractions import Fraction
from itertools import product


def step(n):
    v = 3 * n + 1
    a = (v & -v).bit_length() - 1
    return v >> a, a


def replay(n, word, target):
    assert n > 0 and n % 6 == 3
    for a in word:
        n, actual = step(n)
        assert a == actual
    assert n == target


def affine(word):
    s = c = 0
    for a in word:
        s, c = s + a, 3 * c + (1 << s)
    return s, c


def inverse(word, u):
    """Literal leaf check with all integer parents retained."""
    for a in reversed(word):
        u, rem = divmod((u << a) - 1, 3)
        if rem or u <= 0 or u % 2 == 0:
            return None
    return u if u % 3 == 0 else None


def height(k, r=0):
    """Maximum allowed S_(k-1), with r additional ternary digits prescribed."""
    return 18 * 3**r + 4 * (k - 2)


def construct(u, k, s, r=0, leaf=3):
    """Construct n = leaf mod 6*3**r reaching u at k odd steps, sum s."""
    assert u > 0 and u % 6 in (1, 5) and k >= 2 and r >= 0
    assert s > height(k, r) and leaf % 6 == 3
    partial = [0] * (k + 1)
    partial[k] = s
    z = u << s
    for i in range(k - 1, 1, -1):
        # The four exponents contain two of the required parity.
        # At most one of those two removes the unit property.
        hi = height(i + 1, r)
        a = next(j for j in range(hi - 3, hi + 1) if (z - (1 << j)) % 9 in (3, 6))
        partial[i] = a
        z = (z - (1 << a)) // 3
    m = 3 ** (r + 3)
    partial[1] = next(
        j for j in range(1, height(2, r) + 1) if pow(2, j, m) == (z - 3 - 9 * leaf) % m
    )
    n, rem = divmod(z - 3 - (1 << partial[1]), 9)
    word = tuple(b - a for a, b in zip(partial, partial[1:]))
    assert rem == 0 and (n - leaf) % (6 * 3**r) == 0
    assert min(word) > 0 and sum(word) == s
    assert (u << s) - affine(word)[1] == 3**k * n
    replay(n, word, u)
    return n, word


def interval_ratio(K):
    """Guaranteed n/R for R >= u * 2**(3*K+11), r=0."""
    assert K >= 2
    pts = sorted(
        Fraction(v, 1 << (v.bit_length() - 1)) for v in (3**i for i in range(2, K + 1))
    )
    mesh = min(a / b for a, b in zip(pts, pts[1:] + [2 * pts[0]]))
    return mesh - Fraction(8, 13) * Fraction(2, 3) ** K


def near(u, R, K, r=0, leaf=3):
    """Choose one depth by the dyadic mantissas and realize that scale."""
    assert R >= u << (3 * K + height(2, r) - 7)

    def candidate(k):
        power = 3**k
        s = (power * R // u).bit_length() - 1
        return Fraction(u << s, power), k, s

    _, k, s = max(map(candidate, range(2, K + 1)))
    n, word = construct(u, k, s, r, leaf)
    assert interval_ratio(K) * R < n < R
    return n, word


def language(k):
    """Compute each owner's set of accepted inverse words by actual branching."""
    modulus = 3 ** (k + 1)
    owners = {}
    for u in range(1, 2 * modulus, 2):
        if not u % 3:
            continue
        paths = [(u, ())]
        for j in range(k):
            new = []
            for x, w in paths:
                for a in range(1, 7):
                    y, rem = divmod((x << a) - 1, 3)
                    if rem == 0 and (y % 3 == 0) == (j == k - 1):
                        new.append((y, (a, *w)))
            paths = new
        assert len(paths) == 2 ** (k - 1)
        for n, w in paths:
            s, c = affine(w)
            assert (u << s) - c == 3**k * n
            assert w not in owners
            owners[w] = u % modulus
    assert len(owners) == 6**k
    # Each prospective parent residue has a one-letter continuation to 1.
    # Exclude the root self-loop. Compute high powers only modulo 3*modulus.
    period = 2 * modulus
    suffix = {}
    for a in range(4, period + 3, 2):
        x = (pow(2, a, 3 * modulus) - 1) // 3
        if x % 3:
            assert x not in suffix
            suffix[x] = a
    assert set(suffix) == set(owners.values())
    # Check all equalities of matched pairs, and all mismatches at small depth.
    for w, x in owners.items():
        s, c = affine(w)
        assert ((pow(2, suffix[x], 3 * modulus) - 1) * (1 << s) - 3 * c) % (
            3 * modulus
        ) == 0
        if k <= 3:
            for y, a in suffix.items():
                assert (inverse((*w, a), 1) is not None) == (x == y)
    return dict(
        depth=k,
        classes=len(set(owners.values())),
        words=len(owners),
        words_per_class=2 ** (k - 1),
        last_exponent_max=max(suffix.values()),
    )


def affordable(k):
    """An identity submatrix with a common clock and first 3**(2*k) leaves."""
    assert k >= 3
    owners = set()
    timed = discarded = 0
    worst_steps = largest_leaf = 0
    costs = Counter()
    for v in range(5, 3**k, 2):
        if v % 3 == 0:
            continue
        x, bill = v, 0
        suffix = []
        while x != 1 and bill < 12 * k:
            x, a = step(x)
            suffix.append(a)
            bill += a + 1
        if x != 1 or bill > 12 * k:
            continue
        timed += 1
        y = v
        fallback = 0
        backward = []
        for i in range(k):
            last = i == k - 1
            a = 1 if y % 3 == 2 else 2
            while (((y << a) - 1) % 9 == 0) != last:
                a += 2
            assert a <= (6 if last else 4)
            fallback += int(not last and a > 2)
            y = ((y << a) - 1) // 3
            backward.append(a)
        if 2 * fallback > k - 1:
            discarded += 1
            continue
        w = tuple(reversed(backward))
        s, c = affine(w)
        assert s <= 3 * k + 3 and 0 < y < 6 * 9**k
        replay(y, w + tuple(suffix), 1)
        assert v not in owners and ((v << s) - c) % 3 ** (k + 1) == 0
        if k <= 6:
            assert all(inverse(w, u) is None for u in owners)
        owners.add(v)
        costs[s] += 1
        worst_steps = max(worst_steps, bill + k + s)
        largest_leaf = max(largest_leaf, y)
    return dict(
        depth=k,
        within_clock=timed,
        expensive_prefix=discarded,
        identity=len(owners),
        same_cost=max(costs.values(), default=0),
        ordinary_max=worst_steps,
        leaf_max=largest_leaf,
    )


def inverse_control():
    total = hits = 0
    for k in range(1, 6):
        for w in product(range(1, 6), repeat=k):
            s, c = affine(w)
            for u in range(1, 100, 2):
                v = (u << s) - c
                n = inverse(w, u)
                assert n == (v // 3**k if v % 3 ** (k + 1) == 0 else None)
                total += 1
                hits += n is not None
    return total, hits


def odd_path(n, cap):
    values = [n]
    for _ in range(cap):
        if n == 1:
            break
        n, _ = step(n)
        values.append(n)
    return values


def gaps(start, count, inside, cap=512):
    paths = {
        j: odd_path(6 * j + 3, cap) for j in range(start, start + count + inside + 1)
    }
    pending = [v[0] for v in paths.values() if v[-1] != 1]
    result = dict(
        start=start, count=count, interior=inside, cap=cap, unresolved=pending
    )
    if pending:
        return result
    times = []
    side = Counter()
    for j in range(start, start + count):
        end = j + inside + 1
        left, right = set(paths[j]), set(paths[end])

        def join(i):
            path = paths[i]
            return (
                next(d for d, x in enumerate(path) if x in left),
                next(d for d, x in enumerate(path) if x in right),
            )

        offers = [(min(a, b), i, a, b) for i in range(j + 1, end) for a, b in [join(i)]]
        d, i, a, b = min(offers)
        side["left" if a < b else "right" if b < a else "tie"] += 1
        path = paths[i]
        word = tuple(step(n)[1] for n in path[:d])
        replay(path[0], word, path[d])
        times.append((d, 6 * j + 3, path[0], 6 * end + 3, path[d], word))
    result.update(
        by_limit=[sum(row[0] <= 2**i for row in times) for i in range(8)],
        first=side,
        worst=max(times, key=lambda x: x[0]),
    )
    return result


def visits(q, h, sign):
    # The same F ordering is used for both signs.
    A, B = set(), set()
    x = 3
    seen = set()
    for i in range(q):
        assert x not in seen
        seen.add(x)
        n = x
        for _ in range(h + 1):
            if n == 1:
                A.add(i)
            if n == 5:
                B.add(i)
            n = n // 2 if n % 2 == 0 else 3 * n + sign
        x = (64 * x + 21) % (6 * q)
    assert x == 3 and len(seen) == q
    return A, B


def field_control(A, B):
    """Independent enumeration in F_3[z]/(z^4+z+2), low coefficient first."""
    q = 81

    def add(x, y):
        return sum(((x // p + y // p) % 3) * p for p in (1, 3, 9, 27))

    def mul(x, y):
        z = 0
        while y:
            for _ in range(y % 3):
                z = add(z, x)
            # z^4 = 1+2z
            x = add(3 * x % q, (0, 7, 5)[x // 27])
            y //= 3
        return z

    counts = [sum(add(x, z) in B for x in A) for z in range(q)]
    ranks = []
    for xi in range(q):
        offsets = [mul(xi, u) for u in range(1, q)]
        if xi:
            assert set(offsets) == set(range(1, q))
        ranks.append(q * (q - 1) - sum(counts[v] for v in offsets))
    assert len(set(ranks[1:])) == 1
    return [ranks[0], ranks[1]]


def ranks(t, h, sign):
    q = 3**t
    A, B = visits(q, h, sign)
    e = len(A & B)
    rank = [q * (q - 1) - e * (q - 1), q * (q - 1) - len(A) * len(B) + e]
    if t == 4:
        assert field_control(A, B) == rank
    by_offset = [sum((x + d) % q in B for x in A) for d in range(q)]
    assert by_offset[0] == e
    cyclic = []
    for i in range(t):
        scale = 3**i
        shifts = [d for d in range(scale, q, scale) if d % (3 * scale)]
        n = sum(by_offset[d] for d in shifts)
        assert len(shifts) == 2 * q // (3 * scale)

        # Compare histogram counts with paired residues in nested partitions.
        def agree(m):
            ca, cb = (Counter(x % m for x in X) for X in (A, B))
            return sum(ca[x] * cb[x] for x in ca)

        assert n == agree(scale) - agree(3 * scale)
        cyclic.append([n, q * len(shifts)])
    assert sum(x for x, _ in cyclic) == len(A) * len(B) - e
    return dict(
        t=t, h=h, sign=sign, sizes=[len(A), len(B), e], ranks=rank, cyclic=cyclic
    )


def run():
    certificates = []
    for K in (8, 16, 20, 32, 64, 200):
        R = (1 << (3 * K + 11)) + 3
        n, word = near(1, R, K)
        certificates.append(
            dict(
                K=K,
                cutoff_bits=3 * K + 11,
                fraction_floor_per_million=int(interval_ratio(K) * 10**6),
                R=R,
                n=n,
                word=word,
            )
        )
    return dict(
        intervals=certificates,
        owners=[language(k) for k in range(1, 8)],
        inverse=inverse_control(),
        affordable=[affordable(k) for k in range(3, 12)],
        joins=[gaps(j, 1024, i) for j in (0, 1024) for i in (1, 2, 4, 8)],
        ranks=[
            ranks(t, h, sign)
            for t in range(2, 7)
            for h in (32, 128, 512)
            for sign in (1, -1)
        ],
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))

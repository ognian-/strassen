"""One physical menu for both local primes, prefix degrees and caps."""

import json
from collections import Counter, defaultdict, deque
from functools import cache
from itertools import combinations, product
from math import gcd
from time import perf_counter

from ..campaign24 import ARCHIVE
from ..geometry import indices
from ..twentyfour import witness as prior
from .jets import old, series


def minimal(clauses):
    reduced = []
    for mask in sorted(set(clauses), key=lambda z: (z.bit_count(), z)):
        if not any((g & mask) == g for g in reduced):
            reduced.append(mask)
    return tuple(reduced)


def hitting(clauses):
    reduced = minimal(clauses)
    if 0 in reduced:
        return None

    @cache
    def solve(s):
        if not s:
            return 0
        return min(
            (
                (1 << i) | solve(tuple(t for t in s if not t >> i & 1))
                for i in indices(s[0])
            ),
            key=lambda a: (a.bit_count(), a),
        )

    r = solve(reduced)
    assert all(r & t for t in reduced)
    return r


def matching(L, R):
    """Two disjoint families. A maximum matching and equal-size vertex cover."""
    left = {i: [] for i in range(len(L))}
    for side in (L, R):
        assert all(not a & b for a, b in combinations(side, 2))
    for i, a in enumerate(L):
        left[i] = [j for j, b in enumerate(R) if a & b]
    pair = {}

    def augment(i, seen):
        for j in left[i]:
            if j in seen:
                continue
            seen.add(j)
            if j not in pair or augment(pair[j], seen):
                pair[j] = i
                return True
        return False

    for i in left:
        augment(i, set())
    reached = set(left) - set(pair.values())
    queue = deque(sorted(reached))
    right = set()
    while queue:
        for j in left[queue.popleft()]:
            assert j in pair
            right.add(j)
            if pair[j] not in reached:
                reached.add(pair[j])
                queue.append(pair[j])
    cut = set(left) - reached
    assert len(cut) + len(right) == len(pair)
    assert all(i in cut or j in right for i in left for j in left[i])
    menu = hitting(L + R)
    assert menu.bit_count() == len(L) + len(R) - len(pair)
    return dict(
        two=L,
        three=R,
        pairs=sorted((i, j) for j, i in pair.items()),
        cover=[sorted(cut), sorted(right)],
        menu=menu,
    )


def linear(A, B, p, k, same):
    m = min(old.val(a, p) for a in A)
    n = min(old.val(b, p) for b in B)
    if same:
        v = min(old.val(a + b, p) for a, b in zip(A, B))
        loss = min(v, k) - min(m, n, k)
    else:
        z = old.smith([list(t) for t in zip(A, B)], p, k)
        loss = max(0, k - m) + max(0, k - n) - sum(k - h for h in z)
    active = False
    if max(m, n) < k:
        a = [(t // p**m) % p for t in A]
        b = [(t // p**n) % p for t in B]
        for c in range(1, p):
            if same and (m != n or c != 1):
                continue
            if all((x + c * y) % p == 0 for x, y in zip(a, b)):
                active = True
                u, v = p ** (k - 1 - m), c * p ** (k - 1 - n)
                assert all((u * x + v * y) % p**k == 0 for x, y in zip(A, B))
                assert any((u * x) % p**k != 0 for x in A)
                break
    assert active == bool(loss)
    if not loss:
        return 0, 0
    mask = sum(1 << j for j, t in enumerate(A) if old.val(t, p) == m)
    assert mask == sum(1 << j for j, t in enumerate(B) if old.val(t, p) == n)
    return loss, mask


def prefixes(A, B, same, primitive, base):
    j = len(A)
    all_masks = [[], []]
    final = [[], []]
    data = []
    for h in range(1, j + 1):
        a, b = A[:h], B[:h]
        if primitive == "each":
            d = gcd(*a, *b)
            a, b = [x // d for x in a], [x // d for x in b]
        for p in (2, 3):
            values = [linear(a, b, p, k, same) for k in (1, 2, 3)]
            bits = [x for _, x in values]
            assert all(not x or x == bits[-1] for x in bits)
            if bits[-1]:
                all_masks[p - 2].append(bits[-1])
                data.append([h, p, [lhs for lhs, m in values], bits[-1]])
            if h == j:
                if bits[-1]:
                    final[p - 2].append(bits[-1])
                for record, (loss, m) in zip(base, values, strict=True):
                    assert record[2][p - 2] == [p, loss, list(indices(m))]
    menu = matching(*map(minimal, all_masks))
    end = matching(*map(minimal, final))
    assert end["menu"].bit_count() == len(base[-1][3])
    return dict(scale=primitive, same=same, first=menu, end=end, details=data)


def tower(a, b, j, k):
    q = 6**k
    d = 2 ** old.theorem(a, b, j, 2)[-1] * 3 ** old.theorem(a, b, j, 3)[-1]
    result = {}
    for u, v in product(range(6), repeat=2):
        s = series(a + u * q, b + v * q, j)
        w = []
        for i, z in enumerate(s):
            t, r = divmod(z * d, 6 ** (2 * j + i))
            assert r == 0
            if i:
                w.append(t % q)
        result[u, v] = w
    return result


def nonlinear(A, B, tables, same, base):
    j = len(A)
    full = set()
    final = set()
    first = {}
    for k, data in enumerate(tables, 1):
        q = 6**k
        current = set()
        inputs = [t for t in data if not same or t[0] == t[1]]
        for x, y in combinations(inputs, 2):
            u, v = x[0] - y[0], x[1] - y[1]
            # Once the pooled readings or any separate coordinate differ,
            # every longer prefix containing that coordinate retains the fact.
            diff = False
            mask = 0
            for i, (lhs, r) in enumerate(zip(A, B)):
                if (lhs * u + r * v) % q:
                    break
                if lhs * u % q:
                    mask |= 1 << i
                if data[x][i] != data[y][i]:
                    diff = True
                if diff:
                    full.add(mask)
                    first.setdefault("prefix", [k, i + 1, x, y, mask])
                    if not mask:
                        first.setdefault("blocked", [k, i + 1, x, y, mask])
                    if i == j - 1:
                        current.add(mask)
                        final.add(mask)
                        first.setdefault("final", [k, i + 1, x, y, mask])
        old_menu = base[k - 1][-1][-1]
        assert hitting(current).bit_count() == len(old_menu)
        assert all(r & sum(1 << i for i in old_menu) for r in current)
    return dict(
        same=same,
        all=minimal(full),
        final=minimal(final),
        first=first,
        menu=hitting(full),
        late=hitting(final),
    )


def run(times, inputs):
    logs = []
    union = defaultdict(list)
    hist = Counter()
    for j in old.SIZES:
        t = perf_counter()
        rows = json.loads((ARCHIVE / "witness.json").read_text())["logs"]
        for r in [v for v in rows if v["j"] == j]:
            a, b = r["a"], r["b"]
            A, B = prior.tangent(a, b, j)
            assert A == r["left"] and B == r["right"]
            x, y = [z // r["content"] for z in A], [z // r["content"] for z in B]
            tables = [tower(a, b, j, k) for k in (1, 2, 3)]
            measurements = []
            reverse = []
            for same in (False, True):
                for scale in ("raw", "final", "each"):
                    reference = [
                        t for t in r["checks"][int(scale != "raw")] if t[1] == same
                    ]
                    out = prefixes(
                        A if scale != "final" else x,
                        B if scale != "final" else y,
                        same,
                        scale,
                        reference,
                    )
                    measurements.append(out)
                    for h in ("first", "end"):
                        m = out[h]
                        union[j, same, scale, h].extend((*m["two"], *m["three"]))
                    hist[
                        j,
                        scale,
                        same,
                        out["first"]["menu"].bit_count(),
                        out["end"]["menu"].bit_count(),
                    ] += 1
                check = nonlinear(x, y, tables, same, reference)
                reverse.append(check)
                for h in ("all", "final"):
                    union[j, same, "jet", h].extend(check[h])
            logs.append(dict(a=a, b=b, j=j, measurements=measurements, reverse=reverse))
        times[str(j)] = perf_counter() - t
    global_menus = [[key, minimal(v), hitting(v)] for key, v in sorted(union.items())]
    return dict(panels=logs, hist=sorted(hist.items()), common=global_menus)

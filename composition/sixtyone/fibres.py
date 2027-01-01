"""Two-primary check features with a hidden transposition or a curved shear."""

import itertools as it
from collections import Counter

from ..fiftynine.middle import diagrams
from ..sixty.planar_receiver import Board, past
from ._write import emit


def populations():
    b = Board(6, past(59, "binprices")[0]["physical"])
    V = list(zip(*(list(map(int, r[: b.n])) for r in b.dual[:5]), strict=True))
    C = [
        tuple(
            (-1) ** sum(v in s for u, v in d)
            if all((u in s) != (v in s) for u, v in d)
            else 0
            for d in diagrams(3)
        )
        for s in it.combinations(range(6), 3)
    ]
    H = list(it.combinations(range(4), 2))

    def turns(g):
        return [
            (
                2 - len(set(a) & set(b)),
                2 - len(set(b) & set(c)),
                2 - len({g[i] for i in c} & set(a)),
            )
            for a, b, c in it.product(H, repeat=3)
        ]

    return {
        "planar": V,
        "middle": C,
        "tour": turns((1, 2, 3, 0)),
        "fixed": turns((1, 2, 0, 3)),
    }


def mod(v, p):
    return tuple(i % p for i in v)


def single(V, p):
    """Count all transpositions, including those leaving either factor unchanged."""
    A = [mod(v, p) for v in V]
    B = [mod(v, 6 // p) for v in V]
    index = {}
    for i, x in enumerate(A):
        if any(x) and any(B[i]):
            index.setdefault(x, []).append(i)
    count = Counter()
    example = {}
    for i, j in it.combinations(range(len(A)), 2):
        if A[i] == A[j]:
            count["same"] += 1
            continue
        count["changed"] += 1
        d = mod([x - y for x, y in zip(A[i], A[j], strict=True)], p)
        L = index.get(d, [])
        dn = mod([-r for r in d], p)
        other = index.get(dn, []) if p != 2 else []
        # Count only other addresses to avoid an erased endpoint as a confounder.
        victims = (
            len(L) + len(other) - sum(any(B[h]) and A[h] in (d, dn) for h in (i, j))
        )
        assert victims >= 0
        count["outside"] += victims
        if B[i] == B[j]:
            count["retained"] += 1
        if victims:
            kind = "joint" if B[i] == B[j] else "margins"
            count[kind] += 1
            if kind not in example:
                l = next(h for h in L + other if h not in (i, j))
                example[kind] = [i, j, l, 1 if A[l] == d else p - 1]
    return {"counts": dict(count), "examples": example}


def triple(V, sub):
    A = [mod([v[0], v[1] - sub * v[2]], 6) for v in V]
    C = [mod(x, 3) for x in A]
    B = [mod(x, 2) for x in A]
    first = [i for i in range(len(V)) if C[i] == (0, 1) and any(B[i])]
    v = first[0]
    table = {C[i]: i for i in range(len(V) - 1, -1, -1) if i != v}
    assert len(table) == 9
    idx = list(it.product(range(3), repeat=2))
    changes = []
    for a in range(3):
        W = list(A)
        for g, i in table.items():
            dest = mod((g[0] + a, g[1] + a * a), 3)
            W[i] = tuple((4 * r + 3 * s) % 6 for r, s in zip(dest, B[i], strict=True))
        assert W[v] == A[v] and [mod(x, 2) for x in W] == B
        assert Counter(mod(x, 3) for x in W) == Counter(C)
        changes.append(
            {
                "changed": sum(x != y for x, y in zip(W, A, strict=True)),
                "joint": Counter(W) == Counter(A),
            }
        )
    return {
        "complete": len({mod(x[:2], 3) for x in V}),
        "second_minus_third": sub,
        "grid": [table[g] for g in idx],
        "victim": v,
        "laws": changes,
    }


def q(p, e):
    return p ** (e // 2) * ((p + 1) // 2 if e % 2 else 1)


def c(e):
    return (1, 1, 3)[e] if e < 3 else 2 * q(3, e - 3) + c(e - 3)


def bill(e, f):
    """Line coefficients on a partition of the graph at 3. In cubic branches expand about the residue."""
    d = 3**e
    if not e:
        return [(0, 0)]
    if f == 3:
        if e == 1:
            return [(1, 0)]
        if e == 2:
            return [(0, i**3 % d) for i in range(3)]
        out = [(9 * m % d, 27 * b % d) for m, b in bill(e - 3, 3)]
        for r in (1, 2):
            for x, y in balls(3, e - 3):
                a, b = r + 3 * x, r + 3 * y
                m = a * a + a * b + b * b
                out.append((m % d, (a**3 - a * m) % d))
        return out
    return [((x + y) % d, -x * y % d) for x, y in balls(3, e)]


def balls(p, e):
    t = p ** (e // 2)
    for x in range(t):
        for j in range(0, p if e % 2 else 1, 2):
            yield x + j * t, x + (j + 1) * t if e % 2 and j + 1 < p else x + j * t


def lines(d, f):
    result = {}
    for m in range(d):
        parts = Counter()
        for a in range(d):
            parts[(a**f - m * a) % d] |= 1 << a
        for b, S in parts.items():
            result[S] = (m, b)
    return result


def independent(d, f):
    L = lines(d, f)
    full = (1 << d) - 1
    joins = [[S for S in L if S >> j & 1] for j in range(d)]
    cap = max(S.bit_count() for S in L)

    def cover(mask, k):
        if not mask:
            return []
        if mask.bit_count() > k * cap:
            return None
        first = (mask & -mask).bit_length() - 1
        for S in joins[first]:
            rest = cover(mask & ~S, k - 1)
            if rest is not None:
                return [L[S], *rest]

    for k in range(1, d + 1):
        chosen = cover(full, k)
        if chosen is not None:
            return {"lines": len(L), "cap": cap, "best": k, "chosen": chosen}


def forward(d, f):
    seen = {}
    for u, a in it.product(range(d), repeat=2):
        key = (u, u * a % d)
        value = u * pow(a, f, d) % d
        assert seen.setdefault(key, value) == value
    return len(seen)


def support(k=6):
    """All full-prefix possibilities at date two. Use a horizon of six for the demand."""
    L = lines(9, 2)
    big = [S for S in L if not any(S != U and S | U == U for U in L)]
    census = Counter()
    for P in it.combinations_with_replacement(big, 4):
        if P[0] | P[1] | P[2] | P[3] != 511:
            continue
        sizes = [
            sum(bool(x & sum(1 << j for j in range(r, 9, 3))) for x in P)
            for r in range(3)
        ]
        census[min(sizes)] += 1
    assert set(census) == {1}
    widths = [(q(3, i) - 1).bit_length() for i in range(1, k + 1)]
    room = 2 ** (widths[-1] - widths[1])
    need = 3 ** (k // 2 - 1)
    assert need > room
    return {
        "sets": len(big),
        "covers": dict(census),
        "widths": widths,
        "maximum": room,
        "need": need,
    }


def study():
    bills = []
    for e in range(1, 10):
        d = 3**e
        row = {"e": e}
        for f, price in ((2, q(3, e)), (3, c(e))):
            L = bill(e, f)
            assert len(L) == len(set(L)) == price
            r = {"price": price}
            if e <= 6:
                assert all(
                    any((a**f - m * a - b) % d == 0 for m, b in L) for a in range(d)
                )
                r.update(covered=d)
            if e <= 4:
                r.update(corrections=forward(d, f))
            if e <= 3:
                r.update(independent=independent(d, f))
                assert r["independent"]["best"] == price
            row[str(f)] = r
        bills.append(row)
    return bills


def run():
    tables = populations()
    out = {}
    for name, v in tables.items():
        out[name] = {
            "grid": triple(v, int(name == "middle")),
            "swaps": {
                f"{k}/{p}": single([x[:k] for x in v], p)
                for k in range(2, len(v[0]) + 1)
                for p in (2, 3)
            },
        }
    assert [x[:2] for x in tables["tour"]] == [x[:2] for x in tables["fixed"]]
    return {"populations": out, "bills": study(), "prefix": support()}


if __name__ == "__main__":
    emit(run)

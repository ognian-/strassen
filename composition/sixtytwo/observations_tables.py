"""Pay the physical decoders on both the address and sign tasks."""

from itertools import combinations
from math import comb

from ..sixty.observations_spectra import audit, past, signvec, transfers
from ..sixtyone.observations_lookup import verify
from ._write import emit


def signs():
    H = transfers()["labels"]
    a = signvec(H[1], 21, 64)
    b = signvec(H[3], 39, 64)
    A = a + [-s for s in a]
    B = b + [-s for s in b]
    base = past(61, "observations_halves")["demos"][0][1]["g"]
    g = [-1] * 128
    slots = {y: (base.index(y), base.index(y + 64)) for y in range(64)}
    D = [1, 1, -1, -1, -1, -1, -1, -1] + [1, -1, -1, 1, -1, 1, 1, -1] * 2
    G = [(-1) ** y for y in range(40)]
    L = D + G
    R = [v if (y < 24 and y % 8 < 2) or y >= 36 else -v for y, v in enumerate(L)]
    for y in range(64):
        exc = y in (0, 1, 8, 9)
        for t, (i, j) in slots.items():
            if (i % 64 % 42 in (18, 19)) != exc:
                continue
            if (y >= 24) != (A[i] == A[j]):
                continue
            if A[i] * B[i] != L[y] * R[y]:
                continue
            if A[i] != L[y]:
                if i % 64 % 42 < 22 and not exc:
                    continue
                i, j = j, i
            g[i] = y
            g[j] = y + 64
            del slots[t]
            break
        else:
            raise ValueError((y, slots))
    assert sorted(g) == list(range(128))
    for y in range(64):
        assert (A[g.index(y)], B[g.index(y)]) == (L[y], R[y])
    out = audit(g)
    special = past(60, "observations_spectra")["exchange"]["obstruction"]
    out["seven"] = [
        next(r for r in out["before_after"] if r[:2] == [i, j]) for i, j, *_ in special
    ]
    assert all(r[3] < r[2] for r in out["seven"][3:5])
    return out


def width(n):
    return (n - 1).bit_length()


def encode(S, domain):
    return sum(comb(domain.index(x), i) for i, x in enumerate(sorted(S), 1))


def decode(h, d, domain):
    out = []
    for j in range(d, 0, -1):
        lo = j - 1
        hi = len(domain)
        while lo + 1 < hi:
            m = (lo + hi) // 2
            if comb(m, j) <= h:
                lo = m
            else:
                hi = m
        h -= comb(lo, j)
        out.append(domain[lo])
    assert not h
    return sorted(out)


def policy():
    a = past(61, "observations_lookup")
    one, two = a["codes"]
    support = sorted(one + two)
    domain = range(858)
    total = comb(858, 15) * comb(15, 5)
    code = encode(support, domain) * comb(15, 5) + encode(two, support)
    t, u = divmod(code, comb(15, 5))
    P = decode(t, 15, domain)
    Q = decode(u, 5, P)
    assert P == support and Q == two
    blocks = [
        ([106], 1),
        ([285], 1),
        ([141, 164, 187, 197, 198, 200], 3),
        ([11, 13, 53, 108, 143], 1),
        ([375, 398, 417, 419], 1),
        ([241, 242, 275, 283, 290, 291, 423, 428], 1),
        ([115], 1),
        ([322], 1),
    ]

    def primaries():
        for group, k in blocks:
            chosen = sorted({x % 429 for x in P if x % 429 in group})[:k]
            yield chosen, group, k

    seed = 0
    slots = 1
    marks = []
    for chosen, group, k in primaries():
        m = comb(len(group), k)
        seed = seed * m + encode(chosen, group)
        slots *= m
        marks += chosen

    def extend(extra, key):
        return seed * extra + key, slots * extra

    lifts = [x if x in P else x + 429 for x in marks]
    seed, slots = extend(1024, sum((x // 429) << i for i, x in enumerate(lifts)))
    spare = sorted(set(domain) - set(lifts))
    seed, slots = extend(comb(848, 5), encode(set(P) - set(lifts), spare))
    seed, slots = extend(comb(15, 5), u)
    c, w = divmod(seed, comb(15, 5))
    c, v = divmod(c, comb(848, 5))
    c, k = divmod(c, 1024)
    T = []
    for group, n in blocks[::-1]:
        c, h = divmod(c, comb(len(group), n))
        T = decode(h, n, group) + T
    assert not c
    Y = [x + 429 * (k >> i & 1) for i, x in enumerate(T)]
    Y = sorted(Y + decode(v, 5, sorted(set(domain) - set(Y))))
    Z = decode(w, 5, Y)
    assert (P, Q) == (Y, Z)
    logs = []
    survivors = []
    for h, q, S, charts in a["upper"]:
        for k, T, L, log in charts:
            M = {
                j: [min(k - 1, int(x % 858 in P) + int(x % 858 in Q)) for x in A]
                for j, _, A, _ in L
            }
            assert all(M[j] == expected for j, _, _, expected in L)
            assert verify(M, S, k, T) == log
            logs.append([h, q, k, len(L), log])
    # Preserve each partition, allowing an independent alphabet relabelling.
    for R in combinations(P, 5):
        if all(
            len(
                {
                    (v, int(x % 858 in P) + int(x % 858 in R))
                    for x, v in zip(A, answers, strict=True)
                }
            )
            == len(set(answers))
            == len({int(x % 858 in P) + int(x % 858 in R) for x in A})
            for *_, charts in a["upper"]
            for k, T, L, log in charts
            if k == 3
            for j, _, A, answers in L
        ):
            survivors.append(list(R))
    assert Q in survivors
    return {
        "universal": [width(total), code],
        "conditional": [width(slots), seed],
        "logs": logs,
        "preserve": survivors,
    }


def run():
    return {"amended": signs(), "lookup": policy()}


if __name__ == "__main__":
    emit(run)

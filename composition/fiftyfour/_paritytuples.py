"""Parity menus on complete address fibres and their union over legal contexts."""

from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations
from subprocess import check_output

from ._angular import elements, mask
from ._prioritysets import build
from ._tuplereads import width


def differences(F):
    return {x ^ y for x, y in combinations(F, 2)}


def installs(frames):
    for (b, o, j, m), L in sorted(frames.items()):
        if j:
            continue
        D = set()
        for t, F in L:
            D.update(differences(F))
        yield (b, o, m), tuple(sorted(D)), max(len(F) for t, F in L)


def span(B):
    K = {0}
    for v in B:
        assert v not in K
        K |= {x ^ v for x in K}
    return K


def complete(k, B):
    # Return independent parities with kernel spanned by B.
    A = []
    K = {0}
    for i in range(1, 1 << k):
        if i not in K and not any((i & v).bit_count() % 2 for v in B):
            A.append(i)
            K |= {z ^ i for z in K}
            if len(B) + len(A) == k:
                break
    assert len(B) + len(A) == k
    return tuple(A)


@cache
def readers(h):
    B = []
    K = {0}
    for v in elements(h):
        if v not in K:
            K |= {z ^ v for z in K}
            B.append(v)
    assert h == mask(K)
    return complete(5, B)


def evaluate(A, x):
    return sum(((x & a).bit_count() % 2) << i for i, a in enumerate(A))


def replay(F, m, tree):
    stream = iter(tree)
    histogram = Counter()

    def descend(S, d):
        if len(S) == 1:
            histogram[d] += 1
            return
        a = next(stream)
        j, v = divmod(a, 32)
        assert v and 0 <= j < m
        C = [[], []]
        for x in S:
            C[(x >> (5 * j) & v).bit_count() % 2].append(x)
        assert all(C)
        descend(C[0], d + 1)
        descend(C[1], d + 1)

    descend(F, 0)
    assert next(stream, None) is None and sum(histogram.values()) == len(F)
    return max(histogram), sum(k * n for k, n in histogram.items())


def output(keys, shared):
    groups = [(m, F, tuple(sorted(differences(F)))) for m, F in keys]
    groups.extend((g[-1], (), D) for g, D, n in shared)
    text = "".join(
        " ".join(map(str, (m, len(F), len(D), *F, *D))) + "\n" for m, F, D in groups
    )
    with build("localparity") as exe:
        raw = check_output([exe], input=text.encode())
    profiles = []
    probes = visits = 0
    for (m, F, D), r in zip(groups, raw.splitlines(), strict=True):
        price, count, steps, *tail = map(int, r.split())
        probes += steps
        H = tuple(tail[:m])
        B = tuple(a << (5 * j) for j, h in enumerate(H) for a in readers(h))
        assert count > 0 and price == len(B) and all(evaluate(B, x) for x in D)
        record = {"fixed": price, "ties": count, "kernels": H, "masks": B}
        if F:
            d, n, *tree = tail[m:]
            visits += n
            a, t = replay(F, m, tree)
            assert d == a and width(len(F)) <= d <= price
            assert len(tree) + 1 == len(F)
            record.update({"tree": tree, "depth": a, "sum": t})
        profiles.append(record)
    return (
        dict(zip(keys, profiles[: len(keys)], strict=True)),
        profiles[len(keys) :],
        {
            "contexts": len(groups),
            "trials": probes,
            "nodes": visits,
            "sha256": sha256(raw).hexdigest(),
        },
    )

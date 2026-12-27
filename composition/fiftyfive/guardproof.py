"""One-pair certificates, exact legal single edits and the reserve-price quotient."""

from collections import Counter
from itertools import pairwise, product

from ..fiftyfour.reserve import challenge
from ..fiftyfour.steertapes import past, profile, schedules, sharp
from ..fortyseven.common import past as archive
from ._guard import BLOCKS, local, resolve, retain, service, winners


def swaps(plan, cut, h):
    for i, (u, v) in enumerate(pairwise(h)):
        if (u <= cut) == (v <= cut) and u not in map(abs, plan["ops"][v - 19][1:]):
            yield i, h[:i] + [v, u] + h[i + 2 :]


def hidden(plan, cut, h):
    # Find two physically reachable profiles where the old pair's
    # individual scores remain correct but its global answer changes.
    for prefix, B in [([], h), *(([i], s) for i, s in swaps(plan, cut, h))]:
        V = profile(plan, B)
        T = winners(V)
        for i, k in swaps(plan, cut, B):
            U = profile(plan, k)
            if winners(U) != T and all(U[-j] == v for v, j in T):
                return [prefix, i, V.hex(), U.hex(), T, winners(U)]
    return None


def classes():
    # Signature of the local choice keeping a dynamic pair. A global
    # fallback is a different control and excluded in this experiment.
    A = range(13)
    P = range(1, 7)
    Q = range(1, 5)

    def response(a, p, q):
        if a < p + 2:
            return 0
        return 2 if a >= p + 2 + q else 1

    def quotient(X, key):
        groups = {}
        for x in X:
            groups.setdefault(key(x), []).append(x)
        return [[list(k), v] for k, v in groups.items()]

    joint = quotient(product(A, P), lambda x: tuple(response(*x, q) for q in Q))
    left = quotient(A, lambda a: tuple(response(a, p, q) for p, q in product(P, Q)))
    right = quotient(P, lambda p: tuple(response(a, p, q) for a, q in product(A, Q)))
    return [joint, left, right]


def run(times, inputs):
    legal = Counter()
    first = None
    tight = None
    histories = []
    for j, ((_, cut, p), src) in enumerate(
        zip(schedules(), past(32, "peak"), strict=True)
    ):
        used = {abs(t) for _, x, y in p["ops"] for t in (x, y)} | set(
            map(abs, p["outputs"])
        )
        assert set(range(19, 67)) <= used
        h = src[-1][:]
        V = profile(p, h)
        W = winners(V)
        cert = local(V, BLOCKS)
        if first is None:
            result = hidden(p, cut, h)
            if result:
                first = [j, *result]
        for i, k in swaps(p, cut, h):
            U = profile(p, k)
            assert all(
                x == i + 1 or a == b for x, (a, b) in enumerate(zip(V, U, strict=True))
            )
            assert all(abs(a - b) <= 1 for a, b in pairwise(U))
            if cert:
                assert resolve((2, cert), U)[0] == winners(U)
            legal[bool(cert), V != U, W != winners(U)] += 1
        # The same two third-check histories still reverse the reserve order.
        histories.append(
            [challenge(p, cut, h[:], False, inside) for inside in (False, True)]
        )
        # Two write-free checks build the first block at seven visits
        # premium. A single retained pair and a burst spend the rest.
        assert cert
        paid, token = retain(4, 1, "guard", W, cert)
        t, q, r, _, _ = service(4 - paid, token, 1, 2, V)
        assert [paid, t, q, r] == [1, 2, 1, 0] and 7 + paid + t + q - r == 11
        if tight is None:
            i, k = next(swaps(p, cut, h))
            assert any(q == h for _, q in swaps(p, cut, k))
            tight = [j, i, cert, paid, t, q, r]
    assert first and len(histories) == 144
    # Verify both controls including the 41-write burst on every schedule.
    old = archive(54, "reserve")
    assert all(v == [g[-1] for g in old[:2]] for v in histories)
    bursts = sharp()
    assert bursts == archive(54, "steertapes")["tight"]
    return {
        "terms": classes(),
        "legal": [[*k, v] for k, v in sorted(legal.items())],
        "hidden": first,
        "tight": tight,
        "histories": histories[0],
        "verified": len(histories),
    }

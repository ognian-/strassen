"""One- and two-swap certificates, including substitutions next to block edges."""

from collections import Counter
from functools import cache
from itertools import combinations, product

from ..fiftyfive._guard import BLOCKS, M, certificate, local, resolve, winners
from ..fiftyfive.guardproof import past, profile, schedules, swaps
from ..fortyseven.common import past as archive


@cache
def double(x, b, left=None, right=None):
    if not certificate(x, b, left, right):
        return None
    # Charge all changes to the observed interval, including immediate
    # neighbours. Restrict only by Lipschitz inequalities in that interval.
    observed = dict(enumerate(x))
    if left is not None:
        observed[-1] = left
    if right is not None:
        observed[M] = right
    original = winners(x)
    fixed = True
    for changed in combinations([i for i in observed if M * b + i != 0], 2):
        if not any(0 <= j < M for j in changed):
            continue
        anchors = [(k, v) for k, v in observed.items() if k not in changed]
        choices = []
        for i in changed:
            low = max(v - abs(k - i) for k, v in anchors)
            high = min(v + abs(k - i) for k, v in anchors)
            choices.append(range(low, high + 1))
        (i, j) = changed
        for a, c in product(*choices):
            if abs(a - c) > abs(j - i):
                continue
            q = list(x)
            for k, v in ((i, a), (j, c)):
                if 0 <= k < M:
                    q[k] = v
            R = winners(q)
            if {r[1] for r in R} != {r[1] for r in original}:
                return None
            fixed &= R == original
    pair = tuple((a, c - M * b) for a, c in original)
    return pair if fixed else pair[::-1]


def twice(V, blocks):
    deferred = None
    for b in blocks:
        P = double(
            V[M * b : M * b + M],
            b,
            V[M * b - 1] if b - 1 in blocks else None,
            V[M * (b + 1)] if b + 1 in blocks else None,
        )
        if P and P[0] > P[1]:
            return P
        if P and deferred is None:
            deferred = P
    return deferred


def state(writes, method, missing):
    # The counter cannot see a missed write. The single extra acknowledgement
    # register is attempted after each main update. A failed side update alone
    # is equivalent to no fault at all.
    if method == "ack":
        return 2 * min(writes, 2), writes < 2
    if method == "ideal":
        return min(writes, 2), writes < 2
    d = int(method == "two")
    return min(writes, d + 1 + int(missing)), writes - int(missing) <= d


def run(times, inputs):
    tallies = Counter()
    first = expire = None
    starts = Counter()
    for j, ((_, cut, p), src) in enumerate(
        zip(schedules(), past(32, "peak"), strict=True)
    ):
        h = src[-1][:]
        V = profile(p, h)
        one = local(V, BLOCKS)
        both = twice(V, BLOCKS)
        assert one
        starts[bool(both)] += 1
        for i, b in swaps(p, cut, h):
            for k, s in swaps(p, cut, b):
                U = profile(p, s)
                W = winners(U)
                P = resolve((2, one), U)[0]
                if both:
                    assert W == resolve((2, both), U)[0]
                tallies[i == k, P != W, bool(both)] += 1
                if P != W and first is None:
                    first = [j, i, k, V.hex(), U.hex(), one, P, W]
                if i == k and expire is None:
                    assert s == h and U == V
                    expire = [
                        j,
                        i,
                        [state(2, m, True) for m in ("ideal", "ack", "two", "zero")],
                    ]
    # Keep both earlier third-check examples and every 41-write storm.
    controls = archive(55, "guardproof")
    return {
        "initial": [starts[False], starts[True]],
        "two": [[*k, v] for k, v in sorted(tallies.items())],
        "first": first,
        "expire": expire,
        "third": controls["histories"],
        "tight": controls["tight"],
    }

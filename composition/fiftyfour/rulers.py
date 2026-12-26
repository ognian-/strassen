"""Minimum length for a given saving when marked observations are charged separately."""

from itertools import accumulate, chain, combinations, permutations, product
from math import comb
from subprocess import check_output

from ..fortyseven.common import get
from ._prioritysets import build
from ._rulerlayouts import WITNESSES

EXCEPTIONS = (9, 12, 21, 24)


def launch(name, requests):
    body = "".join(f"{r} {k}\n" for r, k in requests)
    with build(name) as exe:
        out = check_output([exe], input=body.encode()).splitlines()
    result = {}
    for line, key in zip(out, requests, strict=True):
        r, k, success, *v = map(int, line.split())
        assert key == (r, k)
        m = 3 if name == "rulercover" else 1
        stats = v[:m]
        bins = []
        for x in v[m:]:
            if x:
                bins[-1].append(x)
            else:
                bins.append([])
        assert len(bins) == success * k
        result[key] = (stats, bins)
    return result


def arrange(bins):
    for flip in product((False, True), repeat=sum(len(b) > 1 for b in bins)):
        flags = iter(flip)
        blocks = [b[::-1] if len(b) > 1 and next(flags) else b for b in bins]
        for j in range(len(blocks)):
            yield blocks[j:] + blocks[:j]
        for j in range(1, len(blocks)):
            Q = blocks.copy()
            Q[0], Q[j] = Q[j], Q[0]
            yield Q
    if len(bins) <= 6:
        yield from permutations(bins)


def verify(r, n, bins):
    assert sorted(chain.from_iterable(bins)) == list(range(1, r + 1))
    start = 0
    cuts = 0
    holes = set()
    diffs = []
    for gaps in bins:
        C = list(accumulate(gaps, initial=start))
        holes.update(C)
        diffs.extend(b - a for a, b in combinations(C, 2))
        cuts |= 1 << start
        start = C[-1] + 1
    assert start <= n and len(holes) - cuts.bit_count() == r
    opposite = sum(y + n // 2 in holes for y in holes) if n % 2 == 0 else 0
    if opposite > 1:
        return None
    assert len(set(diffs)) == len(diffs)
    # Verify the original marked observation. A hit specifies both the
    # queried position and the clockwise distance of the other endpoint.
    assert 0 < cuts < 1 << n
    seen = set()
    hit = 0
    for p, q in combinations(range(n), 2):
        j = p if p not in holes else q
        if j not in holes:
            G = 2 * ((p + q - 2 * j) % n)
            assert G and (j + G // 2) % n == p + q - j
            hit += 1
        else:
            d = q - p
            key = (d, cuts & ((1 << (q + 1)) - (1 << (p + 1))) if 2 * d != n else 0)
            assert key not in seen
            seen.add(key)
    assert len(seen) + hit == comb(n, 2)
    return [r, n, bins, len(diffs), hit, len(seen)]


def run(times, inputs):
    # Lower bound tight only on alphabet 1..r at these four multiples of three.
    requests = [(r, (r + 2) // 3) for r in range(1, 25)]
    extra = [(r, r // 3 + 1) for r in EXCEPTIONS]
    check = launch("rulers", requests + extra)
    secondary = launch("rulercover", [requests[r - 1] for r in EXCEPTIONS])
    proof = []
    layouts = {}
    for r, k in requests:
        stats, bins = check[r, k]
        if not bins:
            assert r in EXCEPTIONS
            audit, other = secondary[r, k]
            assert not other
            assert not any(
                # D>=1 is necessary for the new gaps. Slack includes any empty bins.
                (h := r - b) * (2 * r + 1 - 3 * h) + 6 * (k - b) >= 2
                for b in range(1, k)
            )
            proof.append([r, stats, audit])
            _, bins = check[r, k + 1]
        layouts[r] = bins
    layouts.update(WITNESSES)
    assert list(layouts) == list(range(1, 1 + max(layouts)))
    thresholds = []
    rest = []

    def required(r):
        return r * (r + 1) // 2 + (r + 2) // 3 + (r in EXCEPTIONS)

    collision = verify(4, 12, [[1, 4, 2], [3]])
    assert collision is None
    layouts[4] = [[2, 3, 4], [1]]
    layouts[10] = [[1], [2], [3], [4, 10, 9, 8, 7, 6, 5]]
    for r, bins in layouts.items():
        assert sum(sum(x) + 1 for x in bins) == required(r)
        for n in range(required(r), required(r + 1)):
            for layout in arrange(bins):
                rec = verify(r, n, layout)
                if rec:
                    (thresholds if n == required(r) else rest).append(rec)
                    break
            else:
                raise ArithmeticError((r, n, bins))
    small = get("rootprices", inputs)
    for n in range(3, 17):
        gained = max([2] + [r for r, x, *_ in thresholds if x <= n])
        assert n - gained == small["byLength"][n - 1][1]["separate"]["worst"][2][1][1]
    return {"thresholds": thresholds, "impossible": proof, "padded": rest}

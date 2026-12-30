"""Exact square tests at simultaneous low prices, with a forced survivor."""

from gmpy2 import mpq as Q

from ..fiftythree._fox import bank, dot, half, primitive, tops


def cells(q, ga, gb):
    K, A, _B = bank()
    for i, _, top, P in tops():
        assert i < 0
        # Clip to the open cells where fewer than five mandatory rows
        # clear q and the survivor is weak. Only open cells are needed
        # to disprove a closed uniform bound.
        pieces = [(P, 0, 0)]
        for j, f in enumerate(
            K + [A[23]] + [A[k] for k in range(36) if k not in (15, 23, 26)]
        ):
            if j == 18:
                assert all(r == 4 for p, r, m in pieces)
            k = (
                None
                if j < 19
                else [k for k in range(36) if k not in (15, 23, 26)][j - 19]
            )
            gain = ga if j == 18 else gb if k == 35 else Q(1)
            t = q / gain
            for sign in (-1, 1):
                line = primitive(
                    tuple(
                        sign * x * t.denominator - y * t.numerator
                        for x, y in zip(f, top, strict=True)
                    )
                )
                nxt = []
                for p, r, m in pieces:
                    v = [dot(line, u) for u in p]
                    if min(v) < 0:
                        nxt.append(
                            (half(p, [-h for h in v]) if max(v) > 0 else p, r, m)
                        )
                    if max(v) > 0 and j != 18 and (j > 18 or r < 4):
                        nxt.append(
                            (
                                half(p, v) if min(v) < 0 else p,
                                r + int(j < 18),
                                m if j < 18 else m | 1 << k,
                            )
                        )
                pieces = nxt
            if not pieces:
                break
        for p, r, m in pieces:
            assert r == 4
            w = primitive(tuple(map(sum, zip(*p))))
            D = max(abs(dot(u, w)) for u in K)
            assert D == dot(top, w) and ga * abs(dot(A[23], w)) < q * D
            assert m == sum(
                1 << j
                for j in range(36)
                if j not in {15, 23, 26}
                and (gb if j == 35 else 1) * abs(dot(A[j], w)) >= q * D
            )
            full = sum(1 << j for j in range(36) if abs(dot(A[j], w)) >= q * D)
            yield w, m, full


def sweep(q, ga, gb):
    _K, _A, B = bank()
    big = {}
    for w, m, f in cells(q, ga, gb):
        h = next((S for S in B if not S & f), None)
        if h is not None:
            big[m] = (w, h)
    return {m: v for m, v in big.items() if not any(n != m and n & m == n for n in big)}


def edge(w, h, q, ga):
    """Clip an interior low-price segment by the boosted 35 equality."""
    K, A, _ = bank()
    D = max(abs(dot(u, w)) for u in K)
    gb = Q(q * D / abs(dot(A[35], w)))
    assert 1 < gb < Q(11, 10)
    for dx, dy in [(1, 0), (0, 1)]:
        for j in range(18, 84):
            u, v, t = w
            ends = []
            for e in (-1, 1):
                y = (u << j, (v << j) + e * dx * u, (t << j) + e * dy * u)
                if not (0 < y[1] < y[0] and 0 < y[2] < y[0]):
                    break
                threshold = q * max(abs(dot(row, y)) for row in K)
                scores = [abs(dot(f, y)) for f in A]
                k = sum(abs(dot(f, y)) >= threshold for f in K)
                sig = [
                    s
                    for s, z in enumerate(scores)
                    if z >= threshold and s not in (15, 26)
                ]
                if (
                    k != 4
                    or sig != [4, 12]
                    or ga * scores[23] >= threshold
                    or any(z >= threshold for s, z in enumerate(scores) if h >> s & 1)
                ):
                    break
                ends.append(
                    int(gb * scores[35] > threshold) - int(gb * scores[35] < threshold)
                )
            if sorted(ends) == [-1, 1]:
                return [str(gb), dx, dy, j, ends]
    raise AssertionError("crossing absent")


def run(times=None, inputs=None):
    from ..fiftythree._fox import unpack
    from ..fortyseven.common import past

    q = Q(2501, 10**5)
    ga = Q(1001, 1000)
    gb = Q(11, 10)
    _K, A, B = bank()
    plan = [0, 4, 12, 18, 23, 31, 35]
    assert len(B) == 104 and len(plan) == 7 and not ({15, 26} & set(plan))
    # No top change anywhere on any of the four old polygons.
    for i, _, top, P in tops():
        assert i < 0
        for u in P:
            D = dot(top, u)
            assert all(
                (ga if j == 23 else gb if j == 35 else 1) * abs(dot(row, u)) <= D
                for j, row in enumerate(A)
            )
    rows = []
    for a, b in [(ga, 1), (1, gb), (ga, gb)]:
        masks = sweep(q, a, b)
        records = []
        for m, (w, h) in sorted(masks.items()):
            # A single bank and the two losses work against even the
            # best possible other five purchases for either single gain.
            if a == 1 or b == 1:
                if m.bit_count() > 2:
                    continue
                assert not m >> 23 & 1
            else:
                assert len(set(unpack(m)) & set(plan)) >= 3
            records.append([unpack(m), B.index(h), list(map(str, w))])
        assert records
        rows.append(records)
    w, h = next(iter(sweep(q, ga, 1).values()))
    clip = edge(w, h, q, ga)
    old = past(56, "foxhold")
    switches = [v for v in old["events"] if v[-1] is None]
    assert [(a, b, s, r) for a, b, s, r, *_ in switches] == [
        (15, b, -1, 1) for b in (23, 26, 35)
    ]
    return {
        "gains": [str(ga), str(gb)],
        "threshold": str(q),
        "plan": plan,
        "active": rows,
        "edge": clip,
        "infinite controls": switches,
    }

"""Finite delay envelopes by monotone integer iteration."""

from ..thirtythree.delay import cohorts, scan, held
from .common import get


def envelope(m, n, rate):
    # Evaluate a positive block map. The dropped tail after 150 exponents
    # is bounded regardless of which successors it reaches.
    S = 10**15
    a, b = 10000, rate

    def up(x, y):
        return (x + y - 1) // y

    coeff = [up(S * a**d, b**d) for d in range(152)]
    tail = up(S * a**152, (b - a) * b**151)
    mats = []
    for j in range(n):
        r = m * 3**j
        mats.append(
            {
                y: [
                    (coeff[t + 1], ((y << t) - 1) // 3 % r)
                    for t in range(1, 151)
                    if (y << t) % 9 in (4, 7)
                ]
                for y in range(3 * r)
                if y % 3
            }
        )

    def apply(w):
        h = w
        peaks = []
        for mat in mats:
            peak = max(h.values())
            peaks.append(peak)
            h = {
                y: up(tail * peak + sum(v * h[x] for v, x in row), S)
                for y, row in mat.items()
            }
        return peaks, h

    w = {x: S for x in range(m) if x % 3}
    # First find a supersolution by normalized iteration. Then decrease
    # every component subject to w>=1 and the supersolution constraint.
    for _ in range(55):
        _, h = apply(w)
        v = dict.fromkeys(w, 0)
        for i, k in h.items():
            v[i % m] = max(v[i % m], k)
        small = min(v.values())
        w = {i: up(k * S, small) for i, k in v.items()}
    for steps in range(120):
        peaks, h = apply(w)
        v = dict.fromkeys(w, S)
        for i, k in h.items():
            v[i % m] = max(v[i % m], k)
        if any(v[i] > w[i] for i in v):
            break
        if steps == 119 or v == w:
            return dict(
                m=m, n=n, rate=rate, steps=steps, weights=sorted(w.items()), peaks=peaks
            )
        w = v
    w = dict.fromkeys(w, S)
    for steps in range(60):
        peaks, h = apply(w)
        v = w.copy()
        for i, k in h.items():
            v[i % m] = max(v[i % m], k)
        if v == w:
            assert min(w.values()) == S
            return dict(
                m=m, n=n, rate=rate, steps=steps, weights=sorted(w.items()), peaks=peaks
            )
        if max(v.values()) > 6 * S:
            break
        w = v


def run(times, inputs):
    panel = cohorts(11, 17, budget=4)
    for d, length, n, h, _ in get("delay")["scan"]["cuts"]:
        roots = [i for i, (_, e) in panel[d, length].items() if len(e) <= 3]
        assert len(roots) == n and len(set(held(roots, length // 2)[-1])) == h
    rows = [
        envelope(81, n, r)
        for n, r in [
            (2, 12664),
            (2, 12700),
            (2, 12800),
            (2, 13000),
            *((3, k) for k in range(12664, 12650, -1)),
            (3, 12650),
            (3, 12630),
            (3, 12620),
            (3, 12600),
        ]
    ]
    return dict(scan=scan(panel, 11, 17), rows=rows)

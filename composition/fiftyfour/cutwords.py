"""Named complete windows and the price of external boundaries."""

from collections import Counter

import numpy as np

from ._chronos import WIDTHS, D, N, block, observations, work


def bits(n):
    return int(n - 1).bit_length()


def signature(z):
    table = {}
    return [table.setdefault(v, len(table)) for v in z]


def join(left, right):
    # The slot i of both children refers to the same parent name.
    return signature(zip(left, right, strict=True))


def halves(z, h):
    words = [z[i : i + h] for i in range(N)]
    v = signature(words)
    assert all(len(q) == h for q in words)
    data = []
    for k in range(1, h):
        u = signature(q[:k] for q in words)
        w = signature(q[k:] for q in words)
        assert v == join(u, w)
        if k + 1 < h:
            f = signature(q[k] for q in words)
            g = signature(q[k + 1 :] for q in words)
            assert v == join(join(u, f), g) == join(u, join(f, g))
        n, m = max(u) + 1, max(w) + 1
        data.append([n, m, n * m - max(v) - 1])
    return max(v) + 1, data


def physical(z, h, k):
    pairs = {}
    for i in range(N):
        key = z[i : i + k], z[i + k : i + h]
        pairs.setdefault(key, []).append(i)
    order = []
    register = {}
    for key in sorted(pairs):
        register[key] = len(order)
        for j, i in enumerate(pairs[key]):
            assert z[i : i + h] == b"".join(key)
            order.append(i)
            assert order[register[key] + j] == i
    assert sorted(order) == list(range(N))
    a = max(pairs, key=lambda k: len(pairs[k]))
    x = pairs[a]
    return [
        len(pairs),
        len(x),
        [x[0], x[len(x) // 2], x[-1]],
        bits(len(pairs)) + bits(len(x)),
    ]


def clock(x, r, w, a, h):
    # The three work clocks are the cumulative price of each relative
    # position across the same cohort of starts.
    costs = work(r, w)
    events = np.cumsum([0, *map(bool, a)], dtype=np.int64)
    reg = np.array(r)
    spans = np.array([v.bit_length() for v in x])
    names = np.arange(N)
    p = np.asarray(costs["tests"])
    q = np.asarray(costs["reads"]) + np.asarray(costs["writes"])
    m = []
    proper = np.zeros(N, dtype=np.int64)
    event_prices = []
    for k in range(1, h):
        flow = []
        for W in (p, q, events):
            l = W[names + k] - W[names]
            v = W[names + h] - W[names + k]
            assert np.array_equal(l + v, W[names + h] - W[names])
            flow += [int(l.sum()), int(v.sum())]
        s = spans[k : k + N]
        lit = int(s.max())
        regbits = sum(int(x).bit_length() for x in reg[k : k + N].max(axis=0))
        m.append([*flow, lit, int(s.sum()), regbits])
        hits = np.flatnonzero(events[names + k] - events[names + k - 1])
        used = hits[proper[hits] == 0]
        proper[used] = k
        event_prices.extend(
            [int(s[i]), int(p[i + k] - p[i]), int(p[i + h] - p[i + k])] for i in used
        )
    return m, {
        "accepted": len(event_prices),
        "refused": N - len(event_prices),
        "largest": [max(col) for col in zip(*event_prices)],
        "public_cut_bits": bits(h),
        "slots": Counter(int(k) for k in proper if k),
    }


def panel(x, r, w, a, h):
    m, ev = clock(x, r, w, a, h)
    g = {}
    for i, key in enumerate(("tests", "register", "arrivals")):
        g[key] = min(
            range(1, h),
            key=lambda k: (max(m[k - 1][2 * i : 2 * i + 2]), abs(2 * k - h), k),
        )
    out = {}
    for target, z in observations(w, a).items():
        total, V = halves(z, h)
        info = min(range(1, h), key=lambda k: (max(V[k - 1][:2]), abs(2 * k - h), k))

        def payload(k, V=V):
            l, b, _ = V[k - 1]
            return bits(l) + bits(b) + m[k - 1][6]

        peak = min(range(1, h), key=lambda k: (payload(k), abs(2 * k - h), k))
        used = {"first": 1, "half": h // 2, **g, "info": info, "peak": peak}
        records = {}
        for k in sorted(set(used.values())):
            l, b, u = V[k - 1]
            records[k] = [
                l,
                b,
                u,
                max(bits(l), bits(b)),
                payload(k),
                *m[k - 1],
                physical(z, h, k),
            ]
        out[target] = {
            "answers": total,
            "policies": used,
            "cuts": records,
            "optimal_width": [
                i + 1
                for i, (l, b, _) in enumerate(V)
                if max(l, b) == max(V[info - 1][:2])
            ],
            "max_illegal": max(t[-1] for t in V),
        }
        if h == 128:
            out[target]["profile_trace"] = [v[:2] for v in V]
    return {
        "width": h,
        "event_first": ev,
        "work": [(h - 1) * N, (h - 2) * N],
        "observations": out,
    }


def run(times, inputs):
    result = []
    for off in (0, D):
        x, r, w, a = block(off)
        result.append([panel(x, r, w, a, h) for h in WIDTHS if h > 1])
    return result

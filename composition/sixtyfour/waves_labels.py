"""Projected jump contrasts by local binomial series and shifted physical frames."""

import json
from decimal import Decimal as D
from decimal import localcontext
from math import lcm

import numpy as np

from ..sixtythree import waves_exchange as w
from ._write import emit

f = w.f
read = w.read
S = 65536
L = 32


def mul(a, b):
    x, y = a
    u, v = b
    return (x * u - y * v, x * v + y * u)


def phase(theta):
    # Taylor at a small argument then twenty angle doublings.
    x = theta / (1 << 20)
    assert 0 < x < 1
    a, b, p, q = D(1), D(0), D(1), D(0)
    for k in range(1, 60):
        p, q = -q * x / k, p * x / k
        a += p
        b += q
    for _ in range(20):
        a, b = mul((a, b), (a, b))
    return (a, b)


def poly(center, F):
    with localcontext() as ctx:
        ctx.prec = 52
        P = [D(0)] * L
        m = D(center)
        assert 980000000 < m < 990000000
        for tag in F:
            u = D(tag)
            assert 0 < u < 41015
            a, b = phase(u * m.ln())
            x = (-2 * a / m.sqrt(), -2 * b / m.sqrt())
            y = mul(x, ((D(".75") - u * u) / (24 * m * m), -2 * u / (24 * m * m)))
            for k in range(L):
                P[k] += x[0] + y[0]
                z = (k + 1) * m
                x = mul(x, ((-D(".5") - k) * S / z, u * S / z))
                y = mul(y, ((-D("2.5") - k) * S / z, u * S / z))
        assert sum(map(abs, P)) < D(".01")
        return [float(v) for v in P]


def frames():
    A, B = read("waves_product", 62)["cuts"]
    groups = []
    for word in read("waves_cut", 63)["words"]:
        P = tuple(range(8))
        data = []
        for i in range(32):
            for act in word:
                data.append(P)
                b = A if act == "A" else B
                P = tuple(b[j] for j in P)
            if P == tuple(range(8)):
                break
        assert P == tuple(range(8))
        groups.append(
            [
                word,
                len(data),
                min(d for d in range(1, len(data) + 1) if data[d:] + data[:d] == data),
            ]
        )
    return groups


def logfee(labels, center):
    x = (labels - center) / center
    assert np.abs(x).max() < 0.00007
    return float(D(center).ln()) + x * (1 + x * (-0.5 + x * (1 / 3 - x * 0.25)))


def inputs(r, panels, base):
    n = 8 * r
    center = base + 4 * r
    assert n // 2 + 2 < S
    F = np.array([poly(center, u) for u in panels])
    t = np.arange(base + 1, base + n + 2)
    raw = np.polynomial.polynomial.polyval((t - center) / S, F.T) * f.WHEEL[t % 30]
    assert np.max(np.abs(raw)) < 0.002
    Z = []
    for k in (0, 1):
        ids = t[k : k + n]
        values = raw[:, k : k + n]
        arcs = values.reshape((3, 8, r))
        z = np.empty_like(arcs)
        # The two consecutive cell widths are handled separately.
        for j in (r // 30, r // 30 + 1):
            start = np.arange(30)[(r - 1 - np.arange(30)) // 30 + 1 == j]
            if not len(start):
                continue
            columns = start[:, None] + 30 * np.arange(j)
            M = arcs[:, :, columns]
            a = (M - M[..., ::-1]) * 0.5
            m = np.arange(j) - (j - 1) / 2
            den = m @ m
            assert den == j * (j * j - 1) / 12
            slope = (a * m).sum(-1) / den
            z[:, :, columns] = a - slope[..., None] * m
        z = z.reshape((3, n))
        if r == 15660:
            H, P = f.mark(r)
            h = r // 180
            d = 6 * h
            G = np.array([[2, 1], [1, 2]]) - np.array([[2, 7], [7, 25]]) * h * h / (
                d * (d * d - 1) / 12
            )
            inv = np.array([[G[1, 1], -G[0, 1]], [-G[0, 1], G[0, 0]]]) / (
                G[0, 0] * G[1, 1] - G[0, 1] ** 2
            )
            assert (abs(inv).sum(1) < 1.1).all()
            for s in range(4):
                slots = 2 * r * s + np.arange(30, 2 * r + 1, 30) - 1
                v = z[:, slots]
                z[:, slots] = v - ((v @ H.T) @ inv) @ P
            assert np.max(abs(z - w.projection(ids, r, values))) < 2e-15
        assert np.max(abs(z)) < 1e-5
        Z.append(z)
    return np.array(Z), logfee(t, center), float(np.abs(F).sum(axis=1).max())


def pick(tags, values, sel, fee, stride):
    # One common prime-composite exchange, zero and negative displacement guards.
    count = (len(tags) + stride - 1) // stride
    best = []
    b = np.full(count * stride, np.nan)
    b[: len(tags)][~sel] = values[~sel]
    b = b.reshape((count, stride))
    live = np.flatnonzero(sel)
    idx = live % stride
    assert np.all(np.isfinite(b).any(0)[idx])
    for sign in (-1, 1):
        row = np.where(np.isnan(b), -np.inf, sign * b).argmax(0)
        dst = idx + stride * row[idx]
        gain = fee[live] * (values[dst] - values[live])
        i = (sign * gain).argmax()
        a, c = live[i], dst[i]
        assert (a - c) % stride == 0
        best.append((int(a), int(c)))
    diff = [fee[a] * (values[c] - values[a]) for a, c in best]
    bound = np.ptp(fee[live]) * np.ptp(values[live])
    assert diff[0] < -bound and diff[1] > bound
    return best


def arc_terms(Z, pairs, fee):
    return np.array([[2 * fee[i] * (z[j] - z[i]) for z in Z] for i, j in pairs])


def run():
    frame = frames()
    stride = lcm(30, *(v[2] for v in frame))
    old = read("waves_field", 62)["third"]
    control = read("waves_exchange", 63)
    panels = [
        json.loads(f.KEY.read_text())["6400"]["panels"][s]
        for s in ("zero", "translated", "next")
    ]
    T = np.zeros((2, 3))
    fixed = np.zeros((2, 2))
    bounds = []
    for r in range(15655, 15666):
        origin = (2 * r - 1) ** 2
        n = 8 * r
        mark, _ = f.source.population(origin + 1, origin + n + 1)
        mark = np.asarray(mark, dtype=bool)
        Z, fee, size = inputs(r, panels, origin)
        total = []
        for k in (0, 1):
            z = Z[k]
            cols = np.flatnonzero(mark[k : k + n])
            a = 2 * (z[:, cols] * fee[cols + k]).sum(1) - (z * z).sum(1)
            total.append([a[0], a[0] - a[1], a[0] - a[2]])
        T += np.array(total)
        for j in range(8):
            base = j * r + origin
            for i, pair in enumerate(control["receipts"][(r - 15655) * 8 + j]):
                x, y = pair[1]
                assert mark[x - origin - 1] and not mark[y - origin - 1]
                start = x - origin - 1
                assert base + 2 <= min(x, y) < max(x, y) <= base + r
                for k in (0, 1):
                    z = Z[k, 0] - Z[k, 1]
                    fixed[i, k] += (
                        2 * fee[start] * (z[y - origin - 1 - k] - z[start - k])
                    )
        bounds.append([r, size, int(mark.sum()), float(abs(Z).max())])
    base = []
    for c in (1, 2):
        data = old["scores"][str(c) + "/prime/signed"]
        y, q = np.array(data["cross"]), np.array(data["charges"])
        A = 2 * y - q
        base.append([A[3], A[3] - A[8], A[3] - A[9]])
    assert np.max(abs(T - base)) < 1e-8
    ref = fixed + T[:, 1]
    assert T[:, 1].max() < -1e-6 and np.all(ref[1] > 0)
    assert sum(row[2] for row in bounds) < 80000
    print("verified", T.tolist(), ref.tolist(), flush=True)
    # Only after the sign checks, move the seam. The first and last
    # pair of positions are held out of the installation.
    offers = []
    final = np.zeros((2, 2))
    blind = np.zeros((2, 2))
    for r in range(15655, 15666):
        origin = (2 * r - 1) ** 2
        n = 8 * r
        mark, _ = f.source.population(origin + 1, origin + n + 1)
        mark = np.asarray(mark, dtype=bool)
        Z, fee, _ = inputs(r, panels, origin)
        for j in range(8):
            sl = slice(j * r + 2, (j + 1) * r - 2)
            labels = np.arange(origin + 1, origin + n + 1)[sl]
            W = np.array(
                [(Z[k, 0] - Z[k, 1])[sl.start - k : sl.stop - k] for k in (0, 1)]
            )
            record = []
            for q, cost in ((stride, final), (30, blind)):
                choice = pick(labels, W.sum(0), mark[sl], fee[sl], q)
                cost += arc_terms(W, choice, fee[sl])
                record.append([[int(labels[s]), int(labels[t])] for s, t in choice])
            offers.append(record)
    print("after", (T[:, 1] + final).tolist(), flush=True)
    return {
        "unchanged": T.tolist(),
        "archive": base,
        "fixed": ref.tolist(),
        "frames": frame,
        "step": stride,
        "bounds": bounds,
        "movement": (T[:, 1] + final).tolist(),
        "without_frame": (T[:, 1] + blind).tolist(),
        "selections": offers,
    }


if __name__ == "__main__":
    emit(run)

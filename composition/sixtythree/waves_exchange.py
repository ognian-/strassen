"""One physical swap in every arc at both archived origins."""

import json
from math import pi

import numpy as np

from ..fiftyseven.movement import read
from ..sixtyone import waves_field as f
from ._write import emit


def split(r, old, central):
    # Preserve the old lower endpoint and accumulated sums.
    a = (2 * (r - 5) - 1) ** 2
    b = (2 * r - 1) ** 2
    n = 8 * r
    p, l = f.source.population(a + 1, b + n + 1)
    w = f.source.previous(a)[1] + np.cumsum(l, dtype=np.longdouble)
    H, P = f.mark(r)
    gram = P @ P.T
    data = []
    for c in (1, 2):
        tags = b + c + np.arange(n)
        x = tags + 0.5
        i = tags - a - 1
        Y = p[i] * np.log(tags) - f.WHEEL[tags % 30]
        field = (
            w[i] - x + np.log(2 * pi) + np.log1p(-1 / x**2) / 2 - f.PREFIX[tags % 30]
        ) / np.sqrt(x)
        W, G, *_ = f.endpoint(tags, c, *central)
        # Compare the actual projected rows with contributions by height.
        t = np.arange(30, 2 * r + 1, 30) - r
        h = r // np.gcd(t, r)
        unique = np.unique(h)
        assert not np.any(h == r)
        rows = []
        for s in range(4):
            addr = 2 * r * s + r + t - 1
            X = np.array(
                [
                    Y[addr],
                    G[3, addr] * f.WHEEL[tags[addr] % 30],
                    field[addr],
                    W[3, addr],
                ],
                float,
            )
            split = np.array([X[:, h == j] @ P[:, h == j].T for j in unique])
            total = split.sum(axis=0)
            for k, name in enumerate(("prime", "cumulative")):
                case = old["geometry"][f"{c}/{name}"][s]
                assert np.allclose(
                    total[2 * k : 2 * k + 2],
                    [case["target"], case["scaled"]],
                    rtol=1e-8,
                    atol=2e-11,
                )

            def power(v):
                return np.sum(np.linalg.solve(gram, v.T).T * v, axis=1)

            sums = sum(map(power, split))
            rows.append(
                {
                    "pair": total.tolist(),
                    "separate": sums.tolist(),
                    "together": power(total).tolist(),
                    "charge_by_height": np.array(list(map(power, split))).tolist(),
                }
            )
        data.append(
            {
                "origin": c,
                "height": unique.tolist(),
                "raw_heights": [sorted(set(h[row != 0].tolist())) for row in H],
                "sides": rows,
            }
        )
    return data


def projection(labels, r, w):
    n = len(labels)
    mark = (np.arange(n) // r) * 30 + labels % 30
    ix = np.argsort(mark, kind="stable")
    start = np.flatnonzero(np.r_[True, np.diff(mark[ix]) != 0])
    size = np.diff(np.r_[start, n])
    m = np.arange(n) - np.repeat(start + (size - 1) / 2, size)
    rev = np.arange(n) - (2 * m).astype(int)
    a = w[:, ix]
    z = (a - a[:, rev]) / 2
    z -= (
        np.repeat(
            np.add.reduceat(z * m, start, axis=1) / np.add.reduceat(m * m, start),
            size,
            axis=1,
        )
        * m
    )
    out = np.empty_like(z)
    out[:, ix] = z
    if r == 15660:
        H, P = f.mark(r)
        for t in range(4):
            slots = 2 * t * r + np.arange(30, 2 * r + 1, 30) - 1
            v = out[:, slots]
            out[:, slots] -= np.linalg.solve(P @ P.T, P @ v.T).T @ P
            assert np.max(np.abs(out[:, slots] @ H.T)) < 1e-14
    return out


def extremes(labels, m, Z):
    # 3 schemes (one, two, joint), 3 contrasts in each. Same allowed pairs.
    hi = np.full(len(Z), -np.inf)
    lo = -hi
    bill = np.zeros((2, len(Z), 2), dtype=np.int64)
    rows = np.arange(len(Z))
    rangebound = np.zeros(len(Z))
    for j in range(30):
        if not f.WHEEL[(labels[0] + j) % 30]:
            continue
        idx = np.arange(j, len(labels), 30)
        prime = idx[m[idx].astype(bool)]
        other = idx[~m[idx].astype(bool)]
        assert len(other)
        if not len(prime):
            continue
        L = np.log(labels[prime])
        v = Z[:, prime]
        rangebound = np.maximum(rangebound, np.ptp(L) * np.ptp(v, axis=1))
        for d, sign, x in ((0, -1, lo), (1, 1, hi)):
            ends = other[(sign * Z[:, other]).argmax(axis=1)]
            values = L * (Z[rows, ends, None] - v)
            head = (sign * values).argmax(axis=1)
            ans = values[rows, head]
            take = sign * (ans - x) > 0
            x[take] = ans[take]
            bill[d, take] = np.column_stack((labels[prime[head]], labels[ends]))[take]
    assert np.all(lo < -rangebound) and np.all(hi > rangebound)
    delta = np.array([lo, hi]).reshape(2, 3, 3)
    assert np.all(delta[0, :2].sum(axis=0) <= delta[0, 2] + 1e-12)
    assert np.all(delta[1, :2].sum(axis=0) >= delta[1, 2] - 1e-12)
    return delta, bill[:, -3:]


def run():
    old = read("waves_field", 62)["third"]
    bad = read("waves_field", 61)["windows"][1]
    key = json.loads(f.KEY.read_text())
    panels = np.array(
        [
            key[group]["panels"][q]
            for group in ("fixed", "6400")
            for q in f.source.PANELS
        ],
        float,
    )
    splits = {}
    for record in [bad, old]:
        r = record["radius"]
        mid = f.stable((2 * r - 1) ** 2, 8 * r, panels)
        splits[str(r)] = split(r, record, mid)
    # No new score until both archived splits have passed.
    delta = np.zeros((2, 3, 3))
    receipts = []
    actual = np.zeros((2, 2, 3))
    cross = np.zeros((2, 3))
    for r in range(15655, 15666):
        b = (2 * r - 1) ** 2
        n = 8 * r
        mark, _ = f.source.population(b + 1, b + n + 1)
        waves = mid if r == 15660 else f.stable(b, n, panels)
        Z = []
        for c in [1, 2]:
            labels = b + c + np.arange(n)
            target = mark[c - 1 : c - 1 + n] * np.log(labels) - f.WHEEL[labels % 30]
            G = f.endpoint(labels, c, *waves)[1]
            z = projection(
                labels,
                r,
                np.vstack((G[3], G[3] - G[8], G[3] - G[9])) * f.WHEEL[labels % 30],
            )
            cross[c - 1] += z @ target
            Z.append(z)
        for j in range(8):
            low = j * r
            u, v = Z[0][:, low + 1 : low + r], Z[1][:, low : low + r - 1]
            tags = b + 2 + low + np.arange(r - 1)
            D, pair = extremes(tags, mark[low + 1 : low + r], np.vstack((u, v, u + v)))
            for case, (src, dst) in enumerate(pair.transpose(0, 2, 1)):
                for idx, window in enumerate((u, v)):
                    x = np.arange(3)
                    actual[case, idx] += np.log(src) * (
                        window[x, dst - tags[0]] - window[x, src - tags[0]]
                    )
            delta += D
            receipts.append(pair.tolist())
    base = np.zeros(3)
    energy = 0.0
    by_origin = []
    for i, c in enumerate((1, 2)):
        record = old["scores"][f"{c}/prime/signed"]

        def compare(q):
            return np.array([q[3], q[3] - q[8], q[3] - q[9]])

        assert np.allclose(cross[i], compare(record["cross"]), atol=1e-12, rtol=1e-10)
        base += 2 * cross[i] - compare(record["charges"])
        by_origin.append(
            (
                (2 * (cross[i] + actual[:, i]) - compare(record["charges"]))
                / record["energy"]
            ).tolist()
        )
        energy += record["energy"]
    assert np.allclose(actual.sum(1), delta[:, 2], rtol=1e-10, atol=1e-14)
    return {
        "masks": splits,
        "original": (base / energy).tolist(),
        "common": ((base + 2 * delta[:, 2]) / energy).tolist(),
        "separate": ((base + 2 * delta[:, :2].sum(1)) / energy).tolist(),
        "separation": (delta[:, :2].sum(1) - delta[:, 2]).tolist(),
        "receipts": receipts,
        "energy": energy,
        "common_by_origin": by_origin,
    }


if __name__ == "__main__":
    emit(run)

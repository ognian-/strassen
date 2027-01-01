"""Simultaneous degree-395 restrictions of three or more honest Fourier modes."""

import json

import numpy as np

from ..sixtyone.scroll_chart import A
from ..sixtyone.traces import HERE, PRIME, C, specialize, terms
from ._write import emit


def mod(a):
    return a - np.floor(a / PRIME) * PRIME


def eliminate(a, columns):
    """Integer Gaussian elimination with small residues on 32-column panels."""
    a = a.copy()
    r = 0
    for start in range(0, columns, 32):
        end = min(start + 32, columns)
        s = r
        rest = a[s:, start:end].copy()
        p = np.arange(len(rest))
        q = np.zeros_like(rest)
        for j in range(end - start):
            i = r - s
            v = mod(rest[i:, j])
            hit = np.flatnonzero(v)
            if not len(hit):
                continue
            k = hit[0] + i
            p[[i, k]] = p[[k, i]]
            rest[[i, k]] = rest[[k, i]]
            q[[i, k]] = q[[k, i]]
            w = pow(int(rest[i, j]) % PRIME, -1, PRIME)
            mult = mod(-rest[i + 1 :, j] * w)
            rest[i + 1 :, j:] += mult[:, None] * mod(rest[i, j:])
            q[i + 1 :, i] = mult
            r += 1
        tail = a[s:, end:][p]
        b = r - s
        for j in range(b):
            tail[j] = mod(tail[j] + q[j, :j] @ tail[:j])
        a[r:, end:] = mod(tail[b:] + q[b:, :b] @ tail[:b])
    return r, a[r:, columns:]


def grid(sign, n):
    m = np.asarray(
        [
            [specialize(x) for x in row]
            for row in json.loads((HERE / "scroll_basis.json").read_text())["M"]
        ],
        dtype=np.int64,
    )
    info = json.loads((HERE / "scroll_surface.json").read_text())["sections"][sign][
        "coefficients"
    ]
    assert specialize(info["C2"]) == C * C % PRIME
    c, r, s, h, d = [specialize(info[k]) for k in ("c", "r", "s", "h", "d")]
    # Fixed-point prescription, no search for good rows.
    u = np.random.default_rng(12843).choice(PRIME**2, n, replace=False)
    z, t = divmod(u, PRIME)
    basis = np.asarray(
        [
            t * pow(c, -1, PRIME),
            C * (z - h * t * t),
            C * (t * z - d),
            np.full(n, pow(r, -1, PRIME)),
            t * t * pow(s, -1, PRIME),
        ]
    )
    y = basis.T @ m.T % PRIME
    w = y * y * np.roll(y, -1, axis=1) % PRIME
    assert not np.any(
        (w.sum(axis=1) + specialize(info["theta3"]) * basis[0] ** 3) % PRIME
    )
    return np.column_stack((y, basis[0])) % PRIME, w


def evaluation(w, d):
    power = [np.ones_like(w)]
    for _ in range(d):
        power.append(power[-1] * w % PRIME)
    return np.array(
        [
            np.prod([power[a][:, j] for j, a in enumerate(e)], axis=0) % PRIME
            for e in terms(d)
        ],
        dtype=float,
    ).T


def modes():
    rows = []
    for t in range(33):
        x = [(t * a + 32 * (j == 4)) % 33 for j, a in enumerate(A)]
        p = [(2 * x[i] + x[(i - 1) % 5]) // 33 for i in range(5)] + [x[5] // 11]
        rows.append(((395 - sum(x)) // 33, p))
    return rows


def compare(sign, others):
    rows = modes()
    m, base = rows[22]
    assert m == 8
    y, w = grid(sign, 1180)
    pool = evaluation(w, 9)
    b = evaluation(w, 8)
    blocks = [pool]
    schedule = []
    for t in others:
        n, col = rows[t]
        delta = [a - bb for a, bb in zip(base, col, strict=True)]
        assert n == 9 and min(delta) >= 0
        mult = (
            np.prod([y[:, j] for j, d in enumerate(delta) for _ in range(d)], axis=0)
            % PRIME
        )
        blocks.append(mod(mult[:, None] * b))
        schedule.append([t, delta])
    r, out = eliminate(np.column_stack(blocks), pool.shape[1])
    assert r == 715
    mats = np.split(out, len(others), axis=1)
    results = []
    for i in range(0, len(mats), 2):
        joint = np.vstack(mats[i : i + 2])
        q, _ = eliminate(joint, b.shape[1])
        results.append([schedule[i : i + 2], q, b.shape[1] - q])
    return results


def coverage():
    a = np.ogrid[0:33, 0:33, 0:33, 0:33]
    bad = np.ones((33,) * 4, dtype=bool)
    schedule = []
    b = np.zeros((6, 6), int)
    b[:5, :5] = [np.roll([16, -8, 4, -2, 1], i) for i in range(5)]
    b[5, 5] = 11
    rows = modes()
    for pair in [(1, 2), (25, 16)]:
        offsets = [(np.array(rows[22][1]) - rows[t][1]) @ b for t in pair]
        for q in offsets:
            assert sum(q) == 33
            assert any(
                all((q[t] - s * A[t]) % 33 == 0 for t in range(6)) for s in range(1, 33)
            )
        lo = np.maximum(0, np.maximum(*offsets)).tolist()
        hi = (32 + np.minimum(0, np.minimum(*offsets))).tolist()
        for k in range(5):
            quota = lo[k:5] + lo[:k] + lo[5:]
            high = hi[k:5] + hi[:k] + hi[5:]
            if not schedule:
                for t in range(33):
                    b0 = t * A[0] % 33
                    if not quota[0] <= b0 <= high[0]:
                        continue
                    b4 = [
                        np.where(
                            ((u + t * x) % 33 >= r) & ((u + t * x) % 33 <= q),
                            (u + t * x) % 33,
                            -256,
                        ).astype(np.int16)
                        for u, x, r, q in zip(
                            a, A[1:5], quota[1:5], high[1:5], strict=True
                        )
                    ]
                    s = b0 + sum(b4)
                    assert high[5] == 32
                    bad &= (s < 99) | ((395 - s) % 33 < quota[5])
                remain = np.argwhere(bad).astype(np.int16)
                base = np.column_stack(
                    (
                        np.zeros(len(remain), dtype=np.int16),
                        remain,
                        (395 - remain.sum(1)) % 33,
                    )
                ).astype(np.int16)
            else:
                for t in range(33):
                    r = (base + np.asarray(A, dtype=np.int16) * t) % 33
                    active = (
                        (r.sum(1) >= 131) & (r >= quota).all(1) & (r <= high).all(1)
                    )
                    base = base[~active]
            schedule.append([quota, high, len(base)])
    assert not len(base)
    return schedule


def run():
    data = [compare(sign, [1, 2, 25, 16]) for sign in [0, 1]]
    assert all(r[-1] == 0 for seq in data for r in seq)
    return {"ranks": data, "schedule": coverage()}


if __name__ == "__main__":
    emit(run)

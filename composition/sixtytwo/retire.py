"""One physical retirement under three further losses, with no free reissue."""

import json
from itertools import combinations
from math import comb, gcd
from pathlib import Path

import numpy as np

from ..sixty.joint import FIRST, STATES
from ._write import emit

ROOT = Path(__file__).parents[2] / "artifacts"
F = ["0345", "0534", "3104", "3425", "5104", "5423", "o0134", "o0145"]
A = ["1026", "1436", "3016", "3467", "6012", "6437", "o0136", "o1346"]


def read(w):
    if w.startswith("o"):
        return [1 + comb(len(set(t) & set(w[1:])), 2) + int(t == w[1:]) for t in STATES]
    a, b, c, d = w
    return [int(a in t and (b in t or (c in t and d in t))) for t in STATES]


def lift(m, d, p):
    x = np.c_[m, np.eye(70, dtype=np.int64)] % p
    for i in range(70):
        j = i + np.flatnonzero(x[i:, i])[0]
        x[[i, j]] = x[[j, i]]
        row = x[i] * pow(int(x[i, i]), -1, p) % p
        x = (x - x[:, i, None] * row) % p
        x[i] = row
    return (x[:, 70:] * (d % p)) % p


def decoder(ws, items, i):
    b = [s[1:] for s in ws] + ["o0123", "o4567"]
    old = np.array([read(w) for w in b], dtype=np.int64)
    key = "first" if ws == FIRST else "advanced"
    data = json.loads((ROOT / "campaign60/joint.json").read_text())[key]
    d = data["det"]
    v = np.array(data["relation"], dtype=np.int64)
    trade = np.array([(1 if w[0] == "+" else -1) for w in ws] + [-1, 1], dtype=np.int64)
    assert not (v @ old).any() and not (trade @ old).any()
    assert v[-2] == -d and v[-1] == 0
    p, q = 1000000007, 1000000009
    l, r = (lift(old[:70], d, x) for x in (p, q))
    adj = l + p * (((r - l) * pow(p, -1, q)) % q)
    adj[adj > p * q // 2] -= p * q
    assert np.abs(adj).max() < 2**49
    assert np.array_equal(adj @ old[:70], d * np.eye(70, dtype=np.int64))
    # Add a multiple of the known primitive row relation to clear each denominator.
    j = next(j for j, x in enumerate(v) if gcd(int(x), d) == 1)
    e = abs(d)
    s = np.array([int(x) * pow(int(v[j]), -1, e) % e for x in adj[:, j]], dtype=object)
    s[s > e // 2] -= e
    l = np.c_[adj, np.zeros((70, 2), dtype=np.int64)] - s[:, None] * v
    assert not (l % d).any()
    l = np.array(l // d, dtype=np.int64)
    assert np.abs(l).max() < 2**49 and np.array_equal(
        l @ old, np.eye(70, dtype=np.int64)
    )
    new = np.array([read(w) for w in items], dtype=np.int64)
    t = len(new)
    h = np.vstack(
        (
            np.c_[v[None, :], np.zeros((1, t), dtype=np.int64)],
            np.c_[new @ l, -np.eye(t, dtype=np.int64)],
        )
    )
    adjust = np.r_[trade, np.zeros(t, dtype=np.int64)] * trade[i]
    H = np.delete(h - h[:, i, None] * adjust, i, axis=1)
    L = np.delete(
        np.c_[l, np.zeros((70, t), dtype=np.int64)] - l[:, i, None] * adjust, i, axis=1
    )
    M = np.delete(np.vstack((old, new)), i, axis=0)
    assert np.abs(H).max() < 2**49 and np.abs(L).max() < 2**49
    assert not (H @ M).any() and np.array_equal(L @ M, np.eye(70, dtype=np.int64))
    return H.tolist(), int(np.abs(L).max())


def scan(H):
    cols = list(zip(*H, strict=True))
    attempts = 0
    d = len(H)
    # Test disjoint witnesses before trying adjacent columns.
    triples = list(
        dict.fromkeys(
            [(r, r + 1, r + 2) for r in range(0, d - 2, 3)]
            + list(combinations(range(d), 3))
        )
    )
    pairs = list(combinations(range(d), 2))
    for i in range(71):
        a = cols[i]
        for x, y in combinations(range(1, d), 2):
            g = gcd(*(a[r] for r in range(d) if r not in (x, y)))
            if g != 1:
                return [i, 70 + x, 70 + y, g]
        for j in range(i + 1, 71):
            b = cols[j]
            cof = {(u, v): a[u] * b[v] - a[v] * b[u] for u, v in pairs}
            for x in range(1, d):
                g = 0
                for r in pairs:
                    if x not in r:
                        g = gcd(g, cof[r])
                        if g == 1:
                            break
                if g != 1:
                    return [i, j, 70 + x, g]
            dets = [(u, v, w, cof[v, w], cof[u, w], cof[u, v]) for u, v, w in triples]
            for k in range(j + 1, 71):
                c = cols[k]
                g = 0
                for u, v, w, r, s, t in dets:
                    attempts += 1
                    g = gcd(g, r * c[u] - s * c[v] + t * c[w])
                    if g == 1:
                        break
                else:
                    return [i, j, k, g]
    return [attempts]


def panel(ws, items, i, helpers):
    H, m = decoder(ws, items, i)
    test = scan(H)
    assert len(test) == 1
    before = [w[1:] for w in ws] + ["o0123", "o4567"]
    kept = before[:i] + before[i + 1 :] + items
    assert len(set(kept)) == 81 and before[i] not in kept
    a, b, c = helpers
    assert set(helpers) <= set(items)
    assert read(before[i]) == [
        x + y - z for x, y, z in zip(read(a), read(b), read(c), strict=True)
    ]
    M = max(abs(u) for row in H for u in row)
    bad, _ = decoder(ws, items[:-1], i)
    failure = scan(bad)
    assert len(failure) == 4
    return {
        "retire": i,
        "old": ws[i],
        "extras": items,
        "positive": helpers[:2],
        "negative": c,
        "triple_count": comb(81, 3),
        "old_minors": test[0],
        "section": m,
        "peak": M,
        "height": 2 * m + 256 * comb(10, 2) * m * M**4,
        "without_last": failure,
    }


def run():
    return panel(FIRST, F + ["0134", "0135"], 6, ["3104", "0135", "0134"])


if __name__ == "__main__":
    emit(run)

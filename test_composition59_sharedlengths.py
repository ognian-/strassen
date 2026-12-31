"""Independent byte packing, one-pair optimization and all menu bounds."""

import json
import unittest
from collections import Counter
from hashlib import sha256
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
from struct import pack

import numpy as np

ROOT = Path(__file__).parent / "artifacts"
RESULT = ROOT / "campaign59" / "sharedlengths.json"


def fit(n, arcs, log, x, y):
    """Minimum escapes per width for the complete directed acyclic graph."""
    starts, tails = np.asarray(arcs, dtype=np.int64).T
    # Retain prefix sums just at boundaries queried by the graph.
    loc = np.unique(np.concatenate([starts, tails - 1]))
    region = np.searchsorted(loc, np.arange(n), side="right")
    origin = np.searchsorted(loc, starts)
    end = np.searchsorted(loc, tails - 1)
    sizes = (tails - starts)[:, None, None]
    l = log[np.abs(y) - (y < 0)]
    U = np.arange(1, 13)[:, None]
    V = np.arange(1, 13)[None, :]
    final = (log[np.abs(x[tails - 1])][:, None, None] <= U) & (
        l[tails - 1, None, None] <= V
    )
    best = None
    states = np.zeros((len(arcs), 12, 12), dtype=np.uint8)
    for state, d in enumerate((0, 1, 2, 4, 8, 16, 32, 64)):
        z = (
            x
            if not d
            else ((x + np.sign(y) * ((2 * np.abs(y) + d) // (2 * d)) + 512) % 1024)
            - 512
        )
        bins = 169 * region + 13 * log[np.abs(z)] + l
        hist = np.bincount(bins, minlength=(1 + len(loc)) * 169).reshape(-1, 13, 13)
        pref = np.cumsum(hist, axis=0).cumsum(axis=2).cumsum(axis=1)
        misses = sizes - final - (pref[end, 1:, 1:] - pref[origin, 1:, 1:])
        if d:
            misses[starts == 0] = 10**8
            states[misses < best] = state
            np.minimum(best, misses, out=best)
        else:
            best = misses
    # 8 * ceil(bits/64) + 4 per descriptor.
    B = 4 + 8 * ((sizes * (U + V) + 22 * best + 63) // 64)
    B[best > (1 << V)] = 10**8
    # Extra escaped records never reduce either charge at fixed widths.
    # Count aligned spans on just the minimizing width pairs.
    cost = {}
    from math import gcd

    for i, u, v in zip(*np.where(B == B.min(axis=(1, 2))[:, None, None]), strict=True):
        edge = arcs[i]
        h = edge[1] - edge[0]
        width = int(u + v + 2)
        q, k = int(states[i, u, v]), int(best[i, u, v])
        price = int(B[i, u, v])
        first = (-3 * (h * width // 2)) % 32 if not h * width % 2 else k
        boundaries = (h - 1) * gcd(64, width) // 64 + max(0, (k + 31 - first) // 32)
        words = 2 * h + k + (price - 4) // 8 - 1 - boundaries
        option = (price, words, (h, q, int(u + 1), int(v + 1), k))
        if edge not in cost or option < cost[edge]:
            cost[edge] = option
    return cost


def minimum(X, a, b, witness):
    """Count all optimal *length words*, independently of shear/width ties."""
    n = len(X)
    graph = {}
    cost = {}
    for i in range(48):
        for j in range(i + 1):
            t = i * a + j * (b - a)
            if t >= n or n - t > (48 - i) * b:
                continue
            ends = sorted({min(t + h, n) for h in (a, b) if n - t - h <= (47 - i) * b})
            graph[i, t] = ends
            for z in ends:
                cost[t, z] = 0
    log = np.array([i.bit_length() + 1 for i in range(2049)])
    cost = fit(n, list(cost), log, *X.T)
    pos = 0
    for h, _, u, v, c in witness:
        assert cost[pos, pos + h][0] == 4 + 8 * ((h * (u + v) + 22 * c + 63) // 64)
        pos += h
    assert pos == n
    values = {}
    for (i, t), ends in reversed(list(graph.items())):
        choices = []
        for z in ends:
            price, reads, block = cost[t, z]
            if z < n:
                tail, names, extra, word = values[i + 1, z]
            else:
                tail, names, word = 0, {i + 1: 1}, ()
                C = sum(comb(i, r) for r in schedule_counts(n, i + 1, a, b))
                extra = 1 + ((C - 1).bit_length() + 4) // 5
            choices.append((tail + price, names, reads + extra, (block, *word)))
        floor = min(v[0] for v in choices)
        ids = Counter()
        for v, r, *_ in choices:
            if v == floor:
                ids.update(r)
        extra, word = min((r, v) for f, _, r, v in choices if f == floor)
        values[i, t] = floor, ids, extra, word
    f, W, extra, word = values[0, 0]
    R = rankword(word, a, b)
    blob, reads, _ = packwords(X, a, b, word, R[2])
    assert len(blob) == f + 8 and reads + 1 + (R[1] + 4) // 5 == extra
    return f + 8, dict(sorted(W.items())), extra


def schedule_counts(n, k, a, b):
    return [r for r in range(k) if 1 <= n - a * (k - 1) - (b - a) * r <= b]


def rankword(B, a, b):
    k = len(B)
    n = sum(t[0] for t in B)
    legal = schedule_counts(n, k, a, b)
    total = sum(comb(k - 1, w) for w in legal)
    word = [int(t[0] == b) for t in B[:-1]]
    assert all(t[0] in (a, b) for t in B[:-1])
    weight = sum(word)
    assert weight in legal
    order = sum(comb(k - 1, w) for w in legal if w < weight)
    # Strip the highest remaining bit. All the zero-leading words come first.
    for j in reversed(range(k - 1)):
        if word[j]:
            order += comb(j, weight)
            weight -= 1
    return [total, (total - 1).bit_length(), order]


def packwords(X, a, b, B, rank):
    """Independently pack the signed fields and reserved escape ordinals."""
    result = bytearray(pack("<HHHBB", a, b, len(X), len(B), 4))
    directory = bytearray()
    position = 0
    reads = 0
    misses = 0
    for j, (h, q, u, v, c) in enumerate(B):
        x, y = X[position : position + h].T.copy()
        if q:
            assert j and q <= 7
            scale = 1 << (q - 1)
            change = (2 * np.abs(y) + scale) // (2 * scale) * np.sign(y)
            x[:-1] = (x[:-1] + change[:-1] + 512) % 1024 - 512
        wide = (np.abs(x) >= 1 << (u - 1)) | (y < -(1 << (v - 1))) | (y >= 1 << (v - 1))
        assert np.count_nonzero(wide) == c and c <= 1 << v
        assert np.all((-512 <= x) & (x < 512) & (-2048 <= y) & (y < 2048))
        aux = (x[wide] % 1024) + 1024 * (y[wide] % 4096)
        x[wide] = -(1 << (u - 1))
        y[wide] = np.arange(c)
        packed = (x % (1 << u)) + (y % (1 << v)) * (1 << u)
        lengths = np.repeat([u + v, 22], [h, c])
        start = np.cumsum(lengths) - lengths
        reads += 2 * h + c + np.count_nonzero((start % 64) + lengths > 64)
        misses += c
        directory.extend(
            pack(
                "<HBB",
                len(result) // 8 - 1,
                u * 16 + v,
                8 * ((rank >> (5 * j)) & 31) + q,
            )
        )

        def bits(row, width):
            return ((row[:, None] >> np.arange(width)) & 1).astype(np.uint8).ravel()

        buf = np.packbits(
            np.concatenate([bits(packed, u + v), bits(aux, 22)]), bitorder="little"
        )
        result.extend(buf.tobytes())
        result.extend(bytes((-len(result)) % 8))
        position += h
    assert position == len(X) and not rank >> (5 * len(B))
    return result + directory, int(reads), misses


def menu_bounds(grid):
    """Balanced binary decomposition of the client set, exact capacities."""
    J = np.asarray(grid, dtype=np.int64)
    J[J < 0] = 10**8
    n = J.shape[1]
    subsets = np.arange(1 << n)
    T = ((subsets[:, None] >> np.arange(n)) & 1) @ J.T
    fee = T.min(axis=1)
    del T
    # All ordered disjoint pairs, generated as ternary states.
    i = np.arange(3**n)
    m = np.zeros(len(i), np.int32)
    p = np.zeros_like(m)
    for j in range(n):
        m |= ((i % 3) == 1).astype(np.int32) << j
        p |= ((i % 3) == 2).astype(np.int32) << j
        i //= 3
    target = m | p
    tables = [None, fee]
    for k in range(2, n + 1):
        field = np.full(1 << n, 10**11)
        h = k // 2
        np.minimum.at(field, target, tables[h][m] + tables[k - h][p])
        tables.append(field)
    return [int(t[-1]) for t in tables[1:]]


def endpoints(B, a, b):
    """LVI compact endpoint oracle, independent of all primary values."""
    k = len(B)
    n = sum(v[0] for v in B)
    words = (3 * k + 7) // 8
    full = (1 << words) - 1
    r = sum(z[0] == b for z in B[:-1])
    totals = schedule_counts(n, k, a, b)

    # Ignoring the actual widths may still suffice if a wrong
    # length cannot fit into the observed gap at any width.
    def exclude(j, h):
        length, _, u, v, c = B[j]
        size = (length * (u + v) + 22 * c + 63) // 64

        def fits(s, t):
            low = h * (s + t)
            return low <= 64 * size and low + 22 * min(h, 1 << t) > 64 * (size - 1)

        if fits(u, v):
            return None
        raw = set()
        for i in (j, j + 1):
            if 0 < i < k:
                raw.update([3 * i, 3 * i + 1])
        if any(fits(s, t) for s, t in product(range(1, 13), repeat=2)):
            raw.add(3 * j + 2)
        return sum(1 << w for w in {x // 8 for x in raw})

    def combine(masks):
        out = 0
        for bit in masks:
            if bit is None:
                return None
            out |= bit
        return out

    parts = [exclude(j, b if row[0] == a else a) for j, row in enumerate(B[:-1])]
    assert all(v is not None for v in parts) and len(totals) <= 2
    plans = [combine(parts)]
    for h in (a, b):
        req = [parts[j] for j, row in enumerate(B[:-1]) if row[0] == h]
        for s in totals:
            if (h == a and s < r) or (h == b and s > r):
                req.append(exclude(k - 1, n - (k - 1) * a - (b - a) * s))
        bit = combine(req)
        if bit is not None:
            plans.append(bit)
    f = min(p.bit_length() for p in plans)
    t = min(words - ((p & -p).bit_length() - 1) if p else 0 for p in plans)
    d = min(v.bit_count() for v in plans)
    charge = words.bit_length() + (comb(words, d) - 1).bit_length()
    rankbytes = (rankword(B, a, b)[1] + 7) // 8
    rankreads = (3 * k % 8 + rankbytes + 7) // 8 if rankbytes else 0
    assert all(0 <= p <= full for p in plans)
    return [words, f, t, d, charge, rankbytes, rankreads]


def studies(J):
    raw = json.loads((ROOT / "campaign54" / "pascaldata.json").read_text())
    a, b = J["joint"]
    panels = []
    for (_, _, n, S, _), (z, B, rank, _, _) in zip(raw, J["witness"], strict=True):
        X = np.frombuffer(bytes.fromhex(S), dtype="<i2").astype(np.int64).reshape(n, 2)
        floor, W, extra = minimum(X, a, b, B)
        panels.append([floor, W, endpoints(B, a, b), extra])
    return panels


class SharedLengthTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(RESULT.read_text())

    def test_bytes(self):
        raw = json.loads((ROOT / "campaign54" / "pascaldata.json").read_text())
        a, b = self.data["joint"]
        counts = []
        for (_, _, n, S, _), (z, B, R, M, H) in zip(
            raw, self.data["witness"], strict=True
        ):
            X = (
                np.frombuffer(bytes.fromhex(S), dtype="<i2")
                .astype(np.int64)
                .reshape(n, 2)
            )
            self.assertEqual(rankword(B, a, b), R)
            counts.append(R[0])
            blob, reads, misses = packwords(X, a, b, B, R[2])
            self.assertEqual(len(blob), z)
            self.assertEqual(sha256(blob).hexdigest(), H)
            self.assertEqual([M[0][1], M[1][1]], [1 + (R[1] + 4) // 5, reads])
            self.assertEqual(M[1][4], 2 * n + misses)
        self.assertEqual(
            self.data["rank_bits"],
            [
                sum((v - 1).bit_length() for v in counts),
                (prod(counts) - 1).bit_length(),
            ],
        )

    def test_grid(self):
        G = self.data["grid"]
        pairs = list(combinations(self.data["widths"], 2))
        self.assertEqual(len(pairs), len(G))
        self.assertEqual(len(G), 1326)
        self.assertEqual(
            self.data["old"],
            [min(z for z in t if z >= 0) for t in zip(*G, strict=True)],
        )
        self.assertEqual(
            [pairs[j] for j, t in enumerate(G) if min(t) > 0 and sum(t) == 634404],
            [(341, 1824)],
        )
        self.assertEqual(
            G[pairs.index((341, 1824))], [v[0] for v in self.data["witness"]]
        )
        ss = menu_bounds(G)
        for k, (fee, board) in enumerate(self.data["menus"], 1):
            self.assertEqual(ss[k - 1], fee)
            self.assertEqual(len(board), k)
            for i in range(12):
                self.assertEqual(sum(m >> i & 1 for _, m in board), 1)
            assigned = [G[j][i] for j, m in board for i in range(12) if m >> i & 1]
            self.assertGreater(min(assigned), 0)
            self.assertEqual(fee, sum(assigned))
        self.assertEqual(ss[-2:], [632832, 632832])

    def test_joint(self):
        H = studies(self.data)
        self.assertEqual(
            [sum(v) for v in zip(*(row[2] for row in H), strict=True)],
            [149, 121, 122, 86, 150, 40, 16],
        )
        self.assertEqual(H[6][1], {37: 20, 45: 12})
        self.assertEqual(sum(row[3] for row in H), 787608)
        counts = [row[2][0] for row in self.data["witness"]]
        counts[6] = sum(
            comb(44, j) for j in schedule_counts(35443, 45, *self.data["joint"])
        )
        self.assertEqual(counts[6], 51915526432)
        self.assertEqual(
            (
                sum((c - 1).bit_length() for c in counts),
                (prod(counts) - 1).bit_length(),
            ),
            (282, 277),
        )
        self.assertTrue(all(len(row[1]) == 1 for i, row in enumerate(H) if i != 6))
        self.assertEqual(prod(sum(row[1].values()) for row in H), 25798901760)
        for (floor, W, record, extra), (z, B, _, M, _) in zip(
            H, self.data["witness"], strict=True
        ):
            self.assertLessEqual(extra, M[0][1] + M[1][1])
            self.assertEqual(floor, z)
            self.assertIn(len(B), W)
            self.assertLessEqual(record[3], min(record[1:3]))

    def test_hints_and_prices(self):
        D = self.data
        G = np.array(D["grid"])
        W = list(combinations(D["widths"], 2))
        H = G.copy()
        H[G < 0] = 10**8
        self.assertEqual(int(np.all(G >= 0, axis=1).sum()), 731)
        self.assertEqual(
            sorted((int(t.sum()), v) for t, v in zip(H, W, strict=True))[:2],
            [(634404, (341, 1824)), (634412, (231, 1408))],
        )
        old = json.loads((ROOT / "campaign55" / "sloperefit.json").read_text())
        self.assertEqual(set(D["widths"]) - set(old["menu"]), {341})
        A = H.reshape(len(W), 4, 3)
        self.assertEqual(menu_bounds(A.sum(axis=2)), [634404, 633544, 633320, 633300])
        self.assertEqual(menu_bounds(A.sum(axis=1)), [634404, 634200, 634144])
        V = json.loads((ROOT / "campaign58" / "previewmarker.json").read_text())
        prices = []
        for pair, *_ in V["controls"]["lengths"]:
            row = G[W.index(tuple(pair))]
            prices.append(int(row.sum()) if min(row) >= 0 else None)
        self.assertEqual(prices, [None, None, 635228, 635864, 636100, 634800])
        losses = H == H.min(axis=0)
        self.assertEqual(int(losses.any(axis=1).sum()), 14)
        self.assertEqual(np.flatnonzero(losses.sum(axis=1) > 1).tolist(), [165])
        self.assertEqual(np.flatnonzero(losses[165]).tolist(), [3, 4])
        self.assertEqual(
            [sum(f["fits"][q]["metrics"][2][0] for f in old["files"]) for q in (1, 3)],
            [787736, 773520],
        )
        self.assertEqual(sum(f[3][0][1] + f[3][1][1] for f in D["witness"]), 787684)
        self.assertEqual(sum((f[2][1] + 9) // 10 for f in D["witness"]), 34)
        for k, (fee, board) in enumerate(D["menus"], 1):
            self.assertEqual(fee + 74 * k == 633468, k in (4, 6))
            self.assertGreaterEqual(fee + 74 * k, 633468)

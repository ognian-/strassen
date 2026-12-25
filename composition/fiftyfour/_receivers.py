"""A common observation of a noisy receipt. Values use transmission order."""

from collections import Counter
from itertools import combinations

import numpy as np

from ..fiftythree.receipts import frequencies
from . import _sender as se

LAWS = ("uniform", "burst", "early")
SINGLES = tuple(1 << i for i in range(6))
PAIRS = tuple(a | b for a, b in combinations(SINGLES, 2))
LOW = tuple(
    sum(1 << v for v in range(512) if not v & i) for i in (1 << j for j in range(9))
)


def flip(x, i):
    v = 1 << i
    return ((x & LOW[i]) << v) | ((x >> v) & LOW[i])


def dilate(x):
    y = x
    for i in range(9):
        y |= flip(x, i)
    return y


def closure(x):
    # Entry k closes under changes on every uninspected site.
    out = [x]
    for i in range(9):
        out.extend([v | flip(v, i) for v in out])
    return out[::-1]


def menus(rows, persistent):
    bad = {
        q: sum(1 << v for v, m, _ in rows if m and not q & m)
        for q in (0, *SINGLES, *PAIRS)
    }
    actual = sum(1 << v for v, _, _ in rows)
    # Restrict the expensive branch to all values forced to use it.
    for a in (0, *SINGLES):
        if not bad[a]:
            raise AssertionError("a single query already suffices")
        if not any(not bad[a] & bad[b] for b in PAIRS):
            continue
        force = dilate(dilate(bad[a])) if persistent else bad[a]
        for mask, high in enumerate(closure(force)):
            high &= actual
            b = next((x for x in (*SINGLES, *PAIRS) if not high & bad[x]), None)
            if b is not None:
                yield mask, a, b, high


def weights(s, rows):
    pos = {v: i for i, (v, _, _) in enumerate(rows)}
    A = np.zeros((len(rows), 3, 20), dtype=np.int64)
    for j, u in enumerate(se.MESSAGES):
        values = [u >> int(i) & 1 for i in s]
        for a, b in combinations(range(11), 2):
            word = sum(
                x << (k - (k > a) - (k > b))
                for k, x in enumerate(values)
                if k not in (a, b)
            )
            A[pos[word], :, j] += [1, 1 + 9 * (b == a + 1), (11 - a) * (11 - b)]
    assert (A.sum(axis=0) == np.array([55, 145, 1925])[:, None]).all()
    return A


def verify(s, record, persistent):
    U, a, b, t = record
    freq = frequencies(s)
    bad = sum(1 << v for v, m, _ in freq if m and not a & m)
    public = dilate(bad) if persistent else bad
    table = {v & U for v in range(512) if public >> v & 1}
    totals = Counter()
    switches = 0
    worst = 0
    for v, m, c in freq:
        seen = {v & U}
        if persistent:
            seen.update((v ^ (1 << i)) & U for i in range(9))
        available = {b if x in table else a for x in seen}
        assert all(not m or m & r for r in available)
        switches += len(available) > 1
        worst = max(worst, max(r.bit_count() for r in available))
        for law, w in c.items():
            totals[law] += max(r.bit_count() for r in available) * w
    seq = se.labelled(s, t)
    _, rows, _ = se.channel(seq)
    perm = se.relabel()[t]
    for word, candidates in rows.items():
        v = int(word[::-1], 2)
        for err in range(-1, 9) if persistent else (-1,):
            x = (v ^ (1 << err) if err >= 0 else v) & U
            r = b if x in table else a
            if len(candidates) > 1:
                assert any(
                    r >> j & 1 and len({m >> perm[j] & 1 for m in candidates}) == 2
                    for j in range(6)
                )
    return sorted(table), worst, switches, dict(totals)


def evaluate(s):
    rows = frequencies(s)
    A = weights(s, rows)
    full = A.sum(axis=0)
    opts = {}
    seen = set()
    for noisy in (False, True):
        for mask, a, b, high in menus(rows, noisy):
            key = (noisy, mask.bit_count(), b.bit_count(), bool(a), high)
            opts.setdefault(key, (s, mask, a, b))
            seen.add(high)
    if not opts:
        return
    masks = sorted(seen)
    lookup = {x: i for i, x in enumerate(masks)}
    mat = np.unpackbits(
        np.frombuffer(
            b"".join(x.to_bytes(64, "little") for x in masks), dtype=np.uint8
        ),
        bitorder="little",
    ).reshape(-1, 512)
    stacked = (mat[:, [v for v, _, _ in rows]] @ A.reshape(len(rows), 60)).reshape(
        -1, 3, 20
    )
    Z = np.array(se.TRADES, dtype=np.int64)
    B = -stacked @ Z.T
    assert not B.any()
    i = np.abs(B).argmax(axis=2)
    C = np.take_along_axis(B, i[:, :, None], axis=2)[:, :, 0]
    orbits = (i + 1) * np.where(C >= 0, 1, -1)
    U = stacked.sum(axis=2)
    mass = full.sum(axis=1)
    for (noisy, k, h, low, x), record in opts.items():
        j = lookup[x]
        for u, law in enumerate(LAWS):
            base = int(mass[u] * low + U[j, u] * (h - low))
            gain = int(abs(C[j, u]) * (h - low))
            yield (int(noisy), k, h, law), (base, gain, *record, int(orbits[j, u]))

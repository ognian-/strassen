"""Jones input partitions with arbitrary legal exterior values and edit words."""

from functools import cache
from itertools import product
from math import prod

import numpy as np

from ..fiftythree.horizons import OPERATORS
from ..liv_pilot.edits import base, read

AXES = "acdnuxy"
ALL = (1 << len(AXES)) - 1
DOMAIN = tuple(
    tuple(range(32))
    if s == "c"
    else tuple(range(max(0, base(0)[s] - 1), base(0)[s] + 2))
    for s in AXES
)
SHAPE = tuple(map(len, DOMAIN))
SIZE = prod(SHAPE)
NAMES = tuple(s + ("+" if d > 0 else "-") for s, d in OPERATORS)
DELTA = dict(zip(NAMES, OPERATORS, strict=True))
OBS = ("mask", "sign", "signed")


def arrays():
    axes = np.array(list(product(*DOMAIN)), dtype=np.int64).T
    return base(0) | dict(zip(AXES, axes, strict=True))


@cache
def exterior(S):
    order = sorted(range(len(AXES)), key=lambda i: not (S >> i & 1))
    rows = prod(SHAPE[i] for i in order if S >> i & 1)
    return (
        np.arange(SIZE, dtype=np.int32)
        .reshape(SHAPE)
        .transpose(order)
        .reshape(rows, -1)
    )


def codes(rows):
    # Canonical labels in first occurrence order, with equality checked on whole rows.
    R = {}
    return np.fromiter(
        (R.setdefault(v.tobytes(), len(R)) for v in rows), np.int32, len(rows)
    )


def partition(S, values):
    return codes(values[exterior(S)])


def observation(q, key):
    if key == "signed":
        return tuple(q)
    if key == "sign":
        return tuple(int(np.sign(t)) for t in q)
    return tuple(int(bool(t)) for t in q)


def physical(env, word, key):
    now = env.copy()
    for i, op in enumerate(word, 1):
        s, t = DELTA[op]
        now[s] += t
        if now[s] < 0:
            return ("illegal", i)
    return observation(read(now), key)


def single(env, i):
    return {k: int(v[i]) if isinstance(v, np.ndarray) else v for k, v in env.items()}


def merge(col, value):
    a, b = int(value.min()), int(value.max())
    assert (b - a + 1) * SIZE < 2**62
    raw = col.astype(np.int64) * (b - a + 1) + value - a
    return np.unique(raw, return_inverse=True)[1].astype(np.int32)


def signatures():
    """Include every prefix. At fixed horizon, illegality is a terminal reply."""
    wh = arrays()
    none = np.zeros(SIZE, dtype=np.int32)
    col = [none] * 3
    count = [1] * 3
    representatives = [np.zeros(SIZE, dtype=np.intp)] * 3
    witness = [[] for _ in OBS]
    tables = []
    low = []
    for h in range(3):
        for word in product(NAMES, repeat=h):
            g = wh.copy()
            legal = np.ones(SIZE, dtype=bool)
            for op in word:
                s, t = DELTA[op]
                g[s] = g[s] + t
                legal &= g[s] >= 0
            if not np.any(legal):
                continue
            q = read(g)
            for z, k in enumerate(OBS):
                if count[z] == SIZE:
                    continue
                reps = representatives[z]
                if np.array_equal(legal, legal[reps]):
                    new = col[z]
                else:
                    new = merge(col[z], legal.astype(np.int64))
                for v in q:
                    if not isinstance(v, np.ndarray):
                        continue
                    if k == "mask":
                        v = v != 0
                    elif k == "sign":
                        v = np.sign(v)
                    d = np.where(legal, v, 0)
                    if new is not col[z] or not np.array_equal(d, d[reps]):
                        new = merge(new, d.astype(np.int64))
                n = int(new.max()) + 1
                if n > count[z]:
                    count[z] = n
                    col[z] = new
                    by_name = np.empty(n, dtype=np.intp)
                    by_name[new] = np.arange(SIZE)
                    representatives[z] = by_name[new]
                    witness[z].append((word, new))
        tables.append(col.copy())
        low.append(count.copy())
    return wh, tables, witness, low


def mismatch(small, large):
    # A single pair proves a quotient unsafe.
    m = int(max(small)) + 1
    seen = np.full(m, -1, dtype=np.int32)
    seen[small] = np.arange(len(small), dtype=np.int32)
    t = np.flatnonzero(large != large[seen[small]])
    if len(t):
        j = int(t[0])
        return j, int(seen[small[j]])
    return None


def veto(S, pair, wits, key, env):
    i, j = pair
    a, b = exterior(S)[[i, j]]
    for word, c in wits:
        sep = np.flatnonzero(c[a] != c[b])
        if len(sep):
            z = int(sep[0])
            r, s = map(int, (a[z], b[z]))
            g, h = single(env, r), single(env, s)
            assert all(g[x] == h[x] for i, x in enumerate(AXES) if not S >> i & 1)
            assert physical(g, word, key) != physical(h, word, key)
            return [r, s, list(word)]
    raise AssertionError


def basic_names(values):
    return "".join(x for i, x in enumerate(AXES) if values >> i & 1)

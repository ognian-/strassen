"""Frozen Pascal schedule, discrete shears, physical checkpoint readers."""

import ctypes as ct
from pathlib import Path
from random import Random
from struct import pack_into
from subprocess import check_call

import numpy as np

from ._passages import encode, rank
from .passages import traces

METRICS = (
    "calls",
    "words",
    "comparisons",
    "misses",
    "spans",
    "bytes",
    "word_splits",
    "line_splits",
    "replayed_pairs",
    "hits",
    "lookups",
    "primary_probes",
    "requests",
    "nonzero",
    "ambiguous",
    "worst",
)
MODE = {"restart": 0, "carry": 2, "select": 4, "own": 14, "static": 6}
LENGTH = np.array([i.bit_length() + 1 for i in range(2049)])
U, V = np.indices((12, 12)) + 1


def calls(n, m, j, X):
    rng = Random(54092117 + j)
    fresh = []
    for _ in range(128):
        q = rng.randrange(len(X))
        stride = rng.choice((1, -1, 17, -17, 257, -257, 1021, -1021))
        fresh.extend((q + i * stride) % len(X) for i in range(32))
    orders = (*traces(n, m, j, X), fresh)
    return np.array(list(map(len, orders)), dtype=np.int32), np.concatenate(
        orders
    ).astype(np.uint16)


def native(folder):
    lib = Path(folder) / "replay.so"
    check_call(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-shared",
            "-fPIC",
            Path(__file__).with_name("pascalstates.cpp"),
            "-o",
            lib,
        ]
    )
    fn = ct.CDLL(str(lib)).audit
    fn.argtypes = [ct.c_char_p, ct.c_int, ct.c_int, ct.c_int, *([ct.c_void_p] * 5)]
    fn.restype = ct.c_int
    return fn


def check(fn, data, policy, orders):
    counts, indices = orders
    n = int.from_bytes(data[4:6], "little")
    decoded = np.empty((n, 2), dtype=np.int16)
    ledger = np.empty((len(counts) + 1, len(METRICS)), dtype=np.int64)
    flags = np.empty(1, dtype=np.uint64)
    if fn(
        data,
        len(data),
        policy,
        len(counts),
        *(v.ctypes.data for v in (counts, indices, decoded, ledger, flags)),
    ):
        raise ValueError("Invalid checkpoints")
    return decoded, ledger, int(flags[0])


def shears(x, y):
    # Rows are states. Every block's final record is always absolute.
    d = 2 ** np.arange(7)[:, None]
    shifts = np.sign(y) * ((np.abs(y) + d // 2) // d)
    tilted = np.vstack((x, ((x + shifts + 512) % 1024) - 512))
    return tilted


def widths(x, y):
    # All states by all 144 widths, including the reserved negative primary.
    f = LENGTH[np.abs(x)] * 13 + LENGTH[np.abs(y) - (y < 0)]
    hist = np.bincount(
        (f + 169 * np.arange(len(x))[:, None]).ravel(), minlength=169 * len(x)
    )
    fits = hist.reshape(-1, 13, 13).cumsum(axis=1).cumsum(axis=2)[:, 1:, 1:]
    k = len(y) - fits
    words = (len(y) * (U + V) + 22 * k + 63) // 64
    cost = np.where(k <= 2**V, words, 10**8)
    t = cost.reshape(len(x), 144).argmin(axis=1)
    return [
        (int(cost[s, u, v]), [len(y), u + 1, v + 1, int(k[s, u, v])])
        for s, (u, v) in enumerate(divmod(int(order), 12) for order in t)
    ]


def layouts(X, layout):
    a, b, _, plan = layout
    original = np.array(X, dtype=np.int64)[:, :2]
    all_x = shears(*original.T)
    selected = {model: [] for model in MODE}
    choices = []
    position = 0
    for old in plan:
        h, u, v, k = old
        at = position + h - 1
        carry = int(abs(all_x[:, position - 1]).argmin()) if position else 0
        region = slice(position, at + 1)
        ex = all_x[:, region].copy()
        ex[:, -1] = ex[0, -1]
        quotes = widths(ex, original[region, 1])
        assert quotes[0][0] == (h * (u + v) + 22 * k + 63) // 64
        quotes[0] = quotes[0][0], old
        best = min(range(8), key=lambda j: quotes[j][0]) if position else 0
        own = int(abs(all_x[:, at]).argmin()) if position else 0
        choices.append(quotes)
        for model, q in zip(
            ("restart", "carry", "select", "own"), (0, carry, best, own), strict=True
        ):
            selected[model].append((q, quotes[q][1]))
        position = at + 1
    assert position == len(X)
    constant = min(range(8), key=lambda j: sum(row[j][0] for row in choices[1:]))
    for i, row in enumerate(choices):
        q = constant if i else 0
        selected["static"].append((q, row[q][1]))
    for model, entries in selected.items():
        states, seq = zip(*entries, strict=True)
        yield model, states, (a, b, 0, seq)


def body(X, states, plan):
    tilted = shears(*np.array(X, dtype=np.int64)[:, :2].T)
    data = []
    for q, (h, *_) in zip(states, plan[3], strict=True):
        i = len(data)
        data.extend(
            zip(
                tilted[q, i : i + h - 1].tolist(),
                [int(y[1]) for y in X[i : i + h - 1]],
                strict=True,
            )
        )
        data.append(tuple(map(int, X[i + h - 1][:2])))
    return encode(data, plan, "compact")


def variants(base, plan, states, model, *, drop=False, replay=False, pin=False):
    a, b, _, intervals = plan
    k = len(intervals)
    n = sum(z[0] for z in intervals)
    _, bits, t = rank(a, b, n, intervals)
    payload = bytearray(base)
    warm = (bits + 7) // 8
    idx = len(base) - 3 * k - warm
    assert idx % 8 == 0 and base[idx + 3 * k :] == t.to_bytes(warm, "little")
    assert not replay or model == "carry"
    assert not pin or not (drop or replay)
    version = int(not pin) + MODE[model] + 8 * int(replay) + 16 * int(drop)
    if model == "static":
        version += states[-1] << 5
    packed_states = model in ("carry", "select")
    pack_into("<BB", payload, 6, k, version)
    if pin:
        w = 5 if packed_states else 8
        assert bits <= w * k
        payload = payload[:idx]
        for j, q in enumerate(states):
            off = idx + 3 * j
            payload.extend(base[off : off + 3])
            payload.append(
                ((t >> (w * j)) % (1 << w)) << (8 - w) | (q if packed_states else 0)
            )
    else:
        if drop:
            del payload[idx + 3 * k :]
        if packed_states and not replay:
            packed = sum(q << (3 * j) for j, q in enumerate(states[1:]))
            payload.extend(packed.to_bytes((3 * (k - 1) + 7) // 8, "little"))
    return bytes(payload)


def choices(pair, model):
    yield "pin", 0, {"pin": True}
    yield "compact", 0, {}
    if model in ("carry", "select"):
        yield "open", 2, {}
        yield "cache", 1, {}
    if model == "carry":
        yield "replay", 0, {"replay": True}
        yield "remember", 1, {"replay": True}
    if model == "own":
        yield "remember", 1, {}
    if pair:
        yield "infer", 0, {"drop": True}
        yield "last", 4, {"drop": True}
        if model in ("carry", "select"):
            yield "lastopen", 6, {"drop": True}
        if model == "carry":
            yield "both", 1, {"drop": True, "replay": True}

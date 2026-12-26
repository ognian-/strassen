"""Project the edge clauses and recover the exact additive memory under each rule."""

from collections import Counter
from contextlib import contextmanager
from functools import reduce
from itertools import product
from operator import and_
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftythree._priority import assemble
from ..fortyseven.common import get
from .priorityclauses import expand, minimal

# Reverse chronological order uses the equivalent tie (m,) for (m,1).
VARIANTS = {
    "none": (0,),
    "seed": (0, 1),
    "mid": range(2, 20),
    "recent": range(2, 38),
    "first": range(38, 74),
}


@contextmanager
def build(name, flags=(), link=()):
    with TemporaryDirectory() as d:
        path = Path(d) / name
        check_call(
            [
                "g++",
                "-Wall",
                "-Wextra",
                "-std=c++20",
                "-O3",
                "-march=native",
                *flags,
                Path(__file__).with_name(name + ".cpp"),
                *link,
                "-o",
                path,
            ]
        )
        yield path


def rows(values, w):
    return b"".join(x.to_bytes(w, "little") for x in values)


def words(a):
    return np.asarray(a, dtype=np.uint16).tobytes()


def catalog(inputs):
    v = get("priorityclauses", inputs)
    v["masks"] = [expand(p, len(v["marks"])) for p in v.pop("parts")]
    return v


def project(data, mode):
    flags = VARIANTS[mode]
    W = len(data["marks"])
    letters = [i * W + j for i, j in product(range(data["orders"]), flags)]
    mask = sum(1 << j for j in letters)
    sub = [p & mask for p in data["masks"]]
    fam = [minimal({sub[j] for j in f}) for f in data["functions"]]
    q = sorted({x for f in fam for x in f})
    # Every edge is obtainable. Distinct minimal complements give the tests.
    assert 0 not in q
    rank = {x: j for j, x in enumerate(q)}
    reading = [tuple(rank[x] for x in f) for f in fam]
    cols = [sum(1 << i for i, t in enumerate(q) if (t >> j) & 1) for j in letters]
    E = list(dict.fromkeys(cols))
    assert 0 not in E
    which = {x: j for j, x in enumerate(E)}
    return reading, q, letters, E, [which[x] for x in cols]


def joins(exe, E):
    w = (max(E).bit_length() + 63) // 64
    buf = check_output([exe], input=words([len(E), w]) + rows(E, 8 * w))
    n = int(np.frombuffer(buf, np.uint32, count=1)[0])
    stop = 4 + n * 8 * w
    A = [int.from_bytes(buf[i : i + 8 * w], "little") for i in range(4, stop, 8 * w)]
    assert len(set(A)) == n and A[: 1 + len(E)] == [0, *E]
    T = np.frombuffer(buf, np.uint16, offset=stop).reshape(n, len(E))
    # Order all unions by their masks so every strictly increasing step
    # increases the state number, including when a short word gives a large set.
    order = sorted(range(n), key=lambda j: A[j])
    r = np.empty(n, np.uint16)
    r[order] = np.arange(n)
    mat = r[T[order]]
    assert np.all(mat >= np.arange(n, dtype=np.uint16)[:, None])
    return [A[i] for i in order], mat


def graphs(data, reading, A):
    n = len(A)
    w = (A[-1].bit_length() + 7) // 8
    raw = np.frombuffer(rows(A, w), np.uint8).reshape(n, w)
    columns = np.packbits(
        np.unpackbits(raw, axis=1, bitorder="little").T, axis=1, bitorder="little"
    )
    cl = [int.from_bytes(c, "little") for c in columns]
    obs = [reduce(and_, (cl[j] for j in f), (1 << n) - 1) for f in reading]
    by_function = np.frombuffer(rows(obs, (n + 7) // 8), np.uint8).reshape(len(obs), -1)
    mat = np.unpackbits(by_function, axis=1, bitorder="little")[:, :n].T
    masks = [
        int.from_bytes(r, "little") for r in np.packbits(mat, axis=1, bitorder="little")
    ]
    G = assemble()[0]
    full = len(G) * (len(G) - 1) // 2
    amounts = Counter(data["pairs"])
    coeff = np.array([amounts[j] for j in range(len(reading))], np.int32)
    counts = (mat @ coeff + full - len(data["pairs"])).tolist()
    assert counts[0] * 2 == sum(map(len, G.values())) and counts[-1] == full
    return masks, counts


class Memory:
    def __init__(self, data, mode, exe):
        self.mode = mode
        self.reading, self.q, self.letters, self.E, self.codes = project(data, mode)
        self.A, self.T = joins(exe, self.E)
        self.graphs, self.counts = graphs(data, self.reading, self.A)
        self.raw = [self.letters[self.codes.index(j)] for j in range(len(self.E))]
        self.marks = data["marks"]
        self.indices = {q: i for i, q in enumerate(self.A)}

    def example(self, symbols):
        return [
            [v // len(self.marks), self.marks[v % len(self.marks)]]
            for v in (self.raw[j] for j in symbols)
        ]

    def table(self):
        return words(self.T.shape) + self.T.tobytes()


def signatures(values):
    lookup = {}
    return np.array([lookup.setdefault(x, len(lookup)) for x in values], np.uint16)


def refine(col, T):
    # The current answer and the next answer for every available letter.
    rows = col[T]
    return signatures((int(x), r.tobytes()) for x, r in zip(col, rows, strict=True))


def shortest(M):
    P = [None] * len(M.A)
    P[0] = ()
    # Increasing IDs give a topological order except for self loops.
    for i, row in enumerate(M.T):
        assert P[i] is not None
        p = P[i]
        for j in np.nonzero(row > i)[0].tolist():
            h = int(row[j])
            if P[h] is None or len(P[h]) > len(p) + 1:
                P[h] = (*p, j)
    assert all(
        reduce(int.__or__, (M.E[j] for j in word), 0) == u
        for u, word in zip(M.A, P, strict=True)
    )
    return P

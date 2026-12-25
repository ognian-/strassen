"""Frozen file layouts. Separate directory comparisons, word loads and line misses."""

from collections import Counter, OrderedDict
from hashlib import sha256
from random import Random

from ..fiftythree._packing import (
    FORMATS,
    schedule,
)
from ..fiftythree._packing import decoder as oldreader
from ..fiftythree._packing import encode as oldfile
from ..fortyseven.common import get
from ._passages import decoder, encode, rank
from .common import old
from .pascaldata import unpack


def traces(n, m, j, X):
    order = list(range(len(X)))
    Random(530000 + 10 * n + m).shuffle(order)

    def local(q):
        gen = Random(540120 + j)
        A = [q]
        for _ in range(4095):
            if gen.randrange(8) == 0:
                x = gen.randrange(len(X))
            else:
                x = (A[-1] + gen.choice((-2, -1, 0, 1, 1, 2, 7))) % len(X)
            A.append(x)
        return A

    live = [i for i, t in enumerate(X) if t[-1]]
    return (
        live,
        live[::-1],
        range(len(X)),
        order,
        order[:4096],
        local(0),
        local(order[0]),
    )


def lines(spans):
    return tuple(i for p, k in spans for i in range(p // 64, (p + k - 1) // 64 + 1))


def count(spans):
    W = [(p + k - 1) // 8 - p // 8 for p, k in spans]
    return (
        len(W),
        sum(k for p, k in spans),
        sum(bool(t) for t in W),
        len(W) + sum(W),
        len(lines(spans)) - len(W),
    )


def usage(R, A, init):
    L = OrderedDict()

    def asks(row):
        miss = 0
        for address in row:
            if address in L:
                L.move_to_end(address)
            else:
                L[address] = None
                miss += 1
                if len(L) > 64:
                    L.popitem(last=False)
        return miss

    opened = asks(init)
    t = [0] * 7
    for i in A:
        k, r = R[i]
        t[0] += asks(k)
        for j, s in enumerate(r, 1):
            t[j] += s
    return [len(A), opened, *t]


def files(Y, x, X):
    n, m, N, tag, length, _, total, *_ = Y
    assert tag == 5 and len(X) == N
    job = FORMATS[tag]
    data = oldfile(X, job, length, schedule(X, job, length))
    assert len(data) == total
    read = oldreader(data)
    yield ["LIII", 0, None, [(0, 8)], data, lambda i: (*read(i), 0)]
    for p, A in enumerate(x):
        assert A[:3] == [n, m, N]
        for h, U in enumerate(A[-2:]):
            a, b, Q, H = U
            C, bits, t = rank(a, b, N, H)
            for mode in ("pinned", "compact", "inline") if h else ("pinned",):
                data = encode(X, U, mode)
                (idx, z, l, r, V), F = decoder(data, mode)
                assert idx % 8 == 0 and z == C and l == bits
                assert mode == "inline" or t == r
                yield [
                    ("pair" if h else "one") + str(p) + "-" + mode,
                    Q,
                    [a, b, len(H), sum(y[-1] for y in H), C, bits, t],
                    V,
                    data,
                    F,
                ]


def analyze(X, U, Z, F):
    label, Q, meta, opening, data, read = F
    R = []
    literal = []
    for i, (a, b, _) in enumerate(X):
        x, y, S, q = read(i)
        assert a == x and b == y
        assert all(8 <= p < p + k <= len(data) for p, k in S)
        R.append((lines(S), (*count(S), q)))
        literal.append((x, y))
    for i in Z[5]:
        assert read(i)[:2] == literal[i]
    if label != "LIII":
        A = U[int(label.split("-")[0][-1])]
        T = A[-1] if label.startswith("pair") else A[-2]
        assert encode(literal, T, label.split("-")[1]) == data
    M = [usage(R, A, lines(opening)) for A in Z]
    if "pinned" in label:
        assert len(data) + int(label.split("-")[0][-1]) * M[2][6] == 8 + Q
    return [label, meta, len(data), sha256(data).hexdigest(), list(count(opening)), M]


def run(times, inputs):
    S = get("twosizes", inputs)
    T = get("twotariffs", inputs)
    P = unpack(get("pascaldata", inputs))
    before = [r for r in old("streams")["records"] if r[3] == 5]
    rows = []
    for j, (A, B, (n, m, X), Y) in enumerate(zip(S, T, P, before, strict=True)):
        Z = traces(n, m, j, X)
        samples = [[a[0], len(set(a)), Counter(a).most_common(1)[0]] for a in Z]
        measures = [analyze(X, (A, B), Z, F) for F in files(Y, (A, B), X)]
        full = measures[0][-1][2]
        assert full[3:5] + full[5:8] == Y[10][:2] + Y[10][3:6]
        rows.append([n, m, samples, measures])
    summary = []
    for seq in zip(*(row[-1] for row in rows), strict=True):
        p = seq[0][0]
        assert all(z[0] == p for z in seq)
        summary.append(
            [
                p,
                sum(q[2] for q in seq),
                [sum(q) for q in zip(*(row[4] for row in seq))],
                [[sum(t) for t in zip(*(q[-1][i] for q in seq))] for i in range(7)],
            ]
        )
    return {"streams": rows, "totals": summary}

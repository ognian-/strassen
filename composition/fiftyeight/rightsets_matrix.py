"""Prefixes observed at a specified first private event, with right markers."""

from collections import Counter

from ..fiftyseven.rightsets import read


def tracker(x, cap, limit=300):
    row = read("gapprices", 54)["graphs"][1]
    P = [
        j + 16 * int(q == "block")
        for q, j, t in row["routes"][-1]["replay"]["commands"]
    ]
    E = row["edges"]
    M = [
        [1 << i for i, (l, r) in enumerate(E) if (l == j if j < 16 else r == j - 16)]
        for j in range(32)
    ]
    stars = [sum(v) for v in M]
    moves = [[u | v for u in w[1:] for v in (0, w[0])] for w in M[:16]]
    other = 11 - x
    T = P.copy()
    T[20], T[23] = T[23], T[20]

    def mask(W):
        return sum(1 << j for j in W[: W.index(x)])

    def prefix(W):
        v = 0
        for j in W[: W.index(x)]:
            v ^= stars[j]
        return v

    def advance(root):
        m = mask(root)
        todo = [(m, prefix(root))]
        D = {m: []}
        for u, w in todo:
            for j in range(32):
                v = u ^ (1 << j)
                if j == x or v in D:
                    continue
                if j < 16:
                    b = w ^ (stars[j] if u >> j & 1 else 0)
                    d = 36 + min(
                        (b ^ a ^ c).bit_count() for a in moves[x] for c in moves[j]
                    )
                else:
                    d = 34 + min(
                        (w ^ a ^ c).bit_count() for a in moves[x] for c in (0, stars[j])
                    )
                if d <= cap:
                    D[v] = [*D[u], [j, d]]
                    todo.append((v, w ^ stars[j]))
            if len(todo) > limit:
                raise RuntimeError([x, cap, len(todo), len(D)])
        return D

    A = advance(P)
    old = mask(P) >> other & 1
    rev = [s for s in A if s >> other & 1 != old]
    return [
        x,
        cap,
        len(A),
        len({s & 65535 for s in A}),
        len(rev),
        A.get(mask(T)),
        sorted(A),
    ]


def stages():
    from itertools import permutations

    import numpy as np

    from ..fiftyfour._writecost import bases, junction
    from ..fiftysix.earlysplit import labels

    row = next(r for r in read("splitduals", 54)["cases"] if r["corners"] == "000")
    ctl = next(r for r in read("earlysplit") if r["corners"] == "000")
    L, G, h = labels(row, 1)
    assert h == 27
    W = [np.repeat(a.start, a.weights) for a in L]
    infos = []
    trials = []
    for rev in (False, True):
        T = [a[::-1] if rev and i == 4 else a for i, a in enumerate(W)]
        groups = [
            T[i] == x for i in [0, 1, 2, 4] for x in L[i].start[: (4 if i == 0 else 1)]
        ]
        for Y in groups:
            measurements = [
                [
                    int(sumval)
                    for sumval in np.bincount(
                        np.searchsorted(a.start, z[Y]), minlength=len(a.start)
                    )
                ]
                for z, a in zip(T, L, strict=True)
            ]
            if measurements not in trials:
                trials.append(measurements)
        infos.append(
            sorted(
                [
                    list(map(int, k)) + [v]
                    for k, v in Counter(zip(*T, strict=True)).items()
                ]
            )
        )

    def local(i, K, kind):
        n = K.n
        assert n == 3
        base = bases(n)[0]
        allrows = [
            p for r in base for p in (permutations(r) if kind == "fixed" else (r,))
        ]
        slots = junction(n)[0]
        len(slots)
        indices = {q: i for i, q in enumerate(allrows)}
        src = np.array([[indices[base[j]] for j in K.start]])
        decode = np.array([base.index(tuple(sorted(r))) for r in allrows])
        step = []
        value = []
        for r, d in zip(allrows, decode, strict=True):
            s = []
            v = []
            for a, b in slots:
                v.append(
                    K.toll[
                        d, slots.index((sorted(r).index(r[a]), sorted(r).index(r[b])))
                    ]
                )
                t = list(r)
                t[a] ^= t[b]
                s.append(indices[tuple(t) if kind == "fixed" else tuple(sorted(t))])
            step.append(s)
            value.append(v)
        link = np.array(step).T
        fee = np.array(value, dtype=np.int64).T
        total = np.zeros_like(src)
        D = np.array(K.target, dtype=np.int64)[:, [q[i] for q in G]]
        panels = []
        for length in range(6):
            panels.append(total[:, :, None] + D[decode[src]])
            if length < 5:
                total = (total[:, None, :] + fee[:, src].transpose(1, 0, 2)).reshape(
                    -1, len(K.start)
                )
                src = link[:, src].transpose(1, 0, 2).reshape(-1, len(K.start))
        return panels

    def solve(panels, measure):
        dims = (4, 3, 3, len(G))
        joint = np.full(dims, 10**12, dtype=np.int64)
        joint[0, 0, 0] = 0
        for i, P in enumerate(panels):
            a = np.array(measure[i])
            b = np.array(L[i].weights) - a
            X, Y = [[np.einsum("ijk,j->ik", m, v) for m in P] for v in (a, b)]
            out = np.full_like(joint, 10**12)
            for d in range(4):
                first, second = (
                    [U[d + j].reshape(6**d, -1, len(G)).min(axis=1) for j in range(3)]
                    for U in (X, Y)
                )
                for j in range(3):
                    for k in range(3):
                        add = (first[j] + second[k]).min(axis=0)
                        A = out[d:, j:, k:]
                        np.minimum(A, joint[: 4 - d, : 3 - j, : 3 - k] + add, out=A)
            joint = out
        return [
            [int(B.min()), int(B.argmin())] for B in [joint[3, j, j] for j in range(3)]
        ]

    out = {}
    for kind in ("sorted", "fixed"):
        P = [local(i, K, kind) for i, K in enumerate(L)]
        control = solve(P, [[0] * len(K.start) for K in L])
        assert [x[0] for x in control] == [
            z[0] for z in ctl["prices"][1][kind]["dated"][3:6]
        ]
        out[kind] = [control, *[solve(P, B) for B in trials]]
    return {"populations": infos, "bit_weights": trials, "costs": out}


def force():
    row = read("gapprices", 54)["graphs"][1]
    E = row["edges"]
    M = [
        [1 << i for i, (l, r) in enumerate(E) if (l == j if j < 16 else r == j - 16)]
        for j in range(32)
    ]
    stars = [sum(v) for v in M]
    moves = [[u | v for u in w[1:] for v in (0, w[0])] for w in M[:16]]
    history = tracker(4, 39)
    A = history[-1]
    assert len({s & 65535 for s in A}) == 1
    choices = []
    for j in range(16):
        if j == 4:
            continue
        b = sum(stars[i] for i in range(16) if i != j and A[0] >> i & 1)
        options = [a ^ c ^ b for a in moves[4] for c in moves[j]]
        mu = min(sum(0 < (m & r) < r for r in stars[16:]) for m in options)
        best = min(
            (sum(stars[i] for i in range(16, 32) if s >> i & 1) ^ m).bit_count()
            for s in A
            for m in options
        )
        assert best == mu and best >= 4
        choices.append([j, mu, best])
    return {"tracked": history, "mixed": choices}


def run(times, inputs):
    return {"contexts": force(), "stages": stages()}

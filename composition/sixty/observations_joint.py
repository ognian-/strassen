"""Rotate a signed suffix price by both retained high moments at once."""

from math import comb

from ..fiftyseven.choicesbase import past
from ..fiftysix.facetreset import FACES, c, witness
from ..fiftysix.momentfaces import V, det

ANCHORS = (
    (0, 10),
    (0, 20),
    (0, 44),
    (4, 24),
    (4, 52),
    (8, 86),
    (1, 4),
    (1, 2),
    (40, 138),
    (45, 132),
    (46, 140),
    (20, 110),
    (50, 126),
    (24, 136),
    (60, 139),
    (18, 136),
)


def normal(k):
    I = [i for i in range(6) if i != k]
    R = [[v[i] for i in I] for v in V]
    J = dict(FACES)[k]
    h = [(-1) ** i * det([R[j][:i] + R[j][i + 1 :] for j in J]) for i in range(5)]

    def val(w):
        return c.dot(h, [w[i] for i in I])

    return val


def price(i, u, v, z, a, b):
    # Residual readings are (peak, order nine, old price). Each tie
    # preserves the exact parity counts in the last two coordinates.
    s = i - 1 - a
    t = i - 1 - b
    x, y, w = (r[s] - r[s - 2] for r in (u, v, z))
    X, Y, W = (r[t] - r[t - 2] for r in (u, v, z))
    A, B, C = (y * W - w * Y, w * X - x * W, x * Y - y * X)
    assert C != 0
    M = [A * u[j] + B * v[j] + C * z[j] for j in range(1, i)]
    assert M[s - 1] == M[s - 3] and M[t - 1] == M[t - 3]
    return A, B, C, c.support(M)


def cut(k):
    p = 5 - k
    H = witness(208)
    f = normal(k)
    u = [g[p] for g in V]
    v = [g[1] for g in V]
    z = [f(g) for g in V]
    P = [89, 13] if k == 2 else [29, 13]
    maps = []
    for q in P:
        scores = [[-(10**300)] * q]
        scores[0][0] = 0
        for i in range(1, 209):
            a = scores[-1]
            scores.append(
                [
                    max(a[j], a[(j - u[i]) % q] + z[i], a[(j + u[i]) % q] - z[i])
                    for j in range(q)
                ]
            )
        maps.append(scores)
    T = [(H[p], H[1], f(H), *H[4:], True, "")]
    result = []
    samples = []
    for i, _, _, _, size in past(59, "ringshift")["projections"][k - 2]:
        m = i - 1
        bounds = c.support(z[1:i])
        b = comb(i, [3, 9, 26, 89][p] + 1)
        cuts = []
        for j in (m, m - 1, m - 3, m - 6, m - 10):
            g = u[j] - u[j - 2]
            r = z[j] - z[j - 2]
            cuts.append((g, r, c.support([g * z[t] - r * u[t] for t in range(1, i)])))
        joint = [price(i, u, v, z, a, t) for a, t in ANCHORS]
        seen = 0
        failures = [0] * len(joint)
        U = []
        for x, y, w, h, d, alive, s in T:
            for j in (-1, 0, 1):
                X = x - j * u[i]
                Y = y - j * v[i]
                q = w - j * z[i]
                e = h - j * V[i][4]
                o = d - j * V[i][5]
                if abs(X) > b or abs(e) > m // 2 or abs(o) > i // 2:
                    continue
                if not c.keep(q, bounds, e, o, 0):
                    continue
                if any(
                    q > L[m][X % p] or -q > L[m][-X % p]
                    for p, L in zip(P, maps, strict=True)
                ):
                    continue
                if not all(c.keep(g * q - r * X, W, e, o, 0) for g, r, W in cuts):
                    continue
                path = s + "-0+"[j + 1]
                accept = alive
                if alive:
                    seen += 1
                    for idx, (A, B, C, W) in enumerate(joint):
                        score = A * X + B * Y + C * q
                        if not c.keep(score, W, e, o, 0):
                            accept = False
                            failures[idx] += 1
                            if not samples or samples[-1][0] != i:
                                samples.append([i, path, idx, score, e, o])
                            break
                U.append((X, Y, q, e, o, accept, path))
        assert len(U) == size
        result.append([i, size, seen, failures, seen - sum(failures)])
        T = U
    proof = probe(k)
    assert any(active and proof[1].startswith(word) for *_, active, word in T)
    return {"omission": k, "progress": result, "cuts": samples, "strict": proof}


def run():
    return [cut(k) for k in (2, 3)]


def probe(k):
    from ..fiftysix.facetreset import radial

    i, path, J = {
        2: (168, "000+++00+000--00-0-0-000-0--000--0000-00", [56, 65, 149, 168]),
        3: (
            44,
            "--00--00--00-00+00++0+00++0+0+00++0+00++0+0+0++-+0+++-++000-00-0-0--0-0-0-0-0-0--0-0-00--0-0-0--0-0--00--00-0-0--0-0-0-0-0-0-0--0-0-0-0-+-000--00--00-+-++0+0++++++0",
            [2, 5, 43, 44],
        ),
    }[k]
    H = witness(208)
    assert len(path) == 208 - i
    for j, ch in enumerate(path):
        sign = "-0+".index(ch) - 1
        H = [x - sign * y for x, y in zip(H, V[208 - j], strict=True)]
    proof = radial(i, H, k, J)
    assert proof[-1][-1] > proof[-2]
    order = [3, 9, 26, 89][5 - k]
    R = [H[5 - k]]
    counts = []
    for t in range(i, order - 1, -1):
        R = [
            x - a * comb(t, order)
            for x in R
            for a in range(-1, 2)
            if abs(x - a * comb(t, order)) <= comb(t, order + 1)
        ]
        counts.append([t, len(R)])
        if not R:
            break
    assert not R
    return [i, path, H, proof, counts]

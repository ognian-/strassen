"""One name per destination on the whole ordered square spiral."""

from functools import cache
from itertools import product
from string import ascii_letters, digits

from ..liv_pilot.shells import index

ALPHABET = digits + ascii_letters

TABLES = {
    3: (
        8,
        [
            ((-2, 2), [9, -1, 6, 3, 4, -1]),
            ((2, -2), [9, -1, 6, 3, 4, -1]),
            ((2, -1), [9, 6, -1, 3, 4, -1]),
            ((2, -3), [-1, 9, 6, 3, 4, -1]),
        ],
        (
            "374592onjn58240dahknim31b5jl968e73odkrhgcfimq041bfjcgl9r8e740qpar6h9ljcfkq"
            "po37e1bjpinkha9p8ef51miqdf6oe258bjaefqpn26rae1mb8i52oqla9idef62njcbq3dohek"
            "n147djageqpmi59dhlq048ipfc630mjapgdbf73okgl84q0dh7pagrm0369crfhqpl048cgko3"
            "q7b0mpjrgd741nkrpebcq840hrp951mqie03p69cfilo258brehgpko37bfjn26aqei"
        ),
    ),
    4: (
        10,
        [
            ((-4, 3), [-1, 12, 16, 8, 4, 10, 5, -1]),
            ((-4, 3), [-1, 12, 16, 8, 4, 10, 5, -1]),
            ((-3, 3), [16, -1, 12, 8, 4, 10, 5, -1]),
            ((-2, 3), [16, 12, -1, 8, 4, 10, 5, -1]),
        ],
        (
            "495bg3Eytyia6c7ccrDzsC5H2npbfm7dH5A3DqurytCBw416jbokfghm8de94EAzulcGpIxtBw"
            "v0H5FajkoxGpIlfhd9a05HFvAql8cGgkoIstwuz0E49eFnjt1CGyuqIimeagb061BwFirhcE3G"
            "7bfjnIrvtzy0D38diesnxCa6G2DzvrIftjbhcn72CxstFin83vzGD26aemiFquysx0C27chmrF"
            "Bw1fj0Gb73EAwsIFtgcidG83Dyo4jeFI9EzmqGuyC159dhlFptxrwGB16bglqvAH5Fafs0Gogc"
            "8kHBx4IlthdjeG90Ezupkfa5FAIvqhdGl0pxBH48cgkFoswqvGAH5afkpuIE4HeF9jBxGtplhd"
            "951CyuFImiekfGa5qAvHlgb61BFrwmh48GcgkoswAE37bfjFnrvpuGIE4z9jotyD38diHFs"
        ),
    ),
}


def side(x, y):
    h = max(abs(x), abs(y))
    if x == h and y > -h:
        return 0
    if y == h and x < h:
        return 1
    if x == -h and y < h:
        return 2
    return 3


def uniform(r, x, y):
    t = 2 * r + 3
    k = 2 * r * r + 6 * r + 5
    return (t * x + y + (0, -3 * r - 4, -4 * r - 7, -r - 3)[side(x, y)]) % k


@cache
def parameters(r):
    k = 2 * r * r + 2 * r + 1
    s = -(2 * r + 1)
    w = [0]
    for j in range(4):
        w.append((w[-1] + pow(s, j, k) * r * (r + 1)) % k)
    assert w[-1] == 0
    return k, s, w


def relative(r, P, u, v):
    d = v - u
    if -r <= d < r:
        return P[1][d + r]
    return -r * d if d < 0 else r * (r + 1) - (r + 1) * d


def chart(r, x, y, patch=True, seam=True):
    H, panels, table = TABLES[r]
    if patch and max(abs(x), abs(y)) <= H:
        return ALPHABET.index(table[index(x, y) - 1])
    k, s, w = parameters(r)
    j = int(x < 0) if y >= 0 else 2 + int(x > 0)
    u, v = ((x, y), (y, -x), (-x, -y), (-y, x - int(seam)))[j]
    P = panels[j]
    b = relative(r, P, u, v)
    if -r <= v - u < r and b < 0:
        return k + P[0].index(v - u)
    return (w[j] + pow(s, j, k) * (max(u, v) + b - r * int(j == 3 and seam))) % k


@cache
def shell(r):
    return [
        (x, y)
        for x, y in product(range(-r, r + 1), repeat=2)
        if max(abs(x), abs(y)) == r
    ]


def check_turn(r, P):
    k, *_ = parameters(r)
    counts = []
    for gap in range(-3 * r, 3 * r + 1):
        D = set()
        for u, w in shell(r):
            v = gap + w
            if (max(u, v), v - u) <= (max(0, gap), gap):
                continue
            f = relative(r, P, u, v)
            if -r <= v - u < r and f < 0:
                t = k + P[0].index(v - u)
            else:
                t = (max(u, v) + f) % k
            assert t not in D
            D.add(t)
        counts.append(len(D))
    straight = [((r + 1) * x - r * y) % k for x, y in shell(r) if (x, y) > (0, 0)]
    assert len(set(straight)) == len(straight)
    return counts


def audit(r):
    H, P, T = TABLES[r]
    assert len(T) == (2 * H + 1) ** 2
    checks = [check_turn(r, v) for v in P]
    M = max(4 * r + 2, H)
    labels = set()
    n = 0
    failures = [None, None]
    for x, y in product(range(-M, M + 1), repeat=2):
        j = index(x, y)
        row = [(x + a, y + b) for a, b in shell(r) if j < index(x + a, y + b)]
        codes = [chart(r, *z) for z in row]
        assert len(row) == len(set(codes))
        assert len(row) == len({uniform(r, *z) for z in row})
        labels.update(codes)
        n += len(row)
        for t in (0, 1):
            if failures[t]:
                continue
            seen = {}
            for z in row:
                b = chart(r, *z, patch=t == 1, seam=t == 0)
                if b in seen:
                    failures[t] = [(x, y), seen[b], z, b]
                    break
                seen[b] = z
    assert all(failures)
    assert labels == set(range(len(labels)))
    return {
        "r": r,
        "labels": len(labels),
        "representatives": (2 * M + 1) ** 2,
        "arcs": n,
        "patch": H,
        "phases": P,
        "turns": checks,
        "unpatched_and_unshifted": failures,
    }


def run(times, inputs):
    # The first and last radii are controls on the uniform proof.
    uniform_counts = []
    for r in range(1, 17):
        R = 3 * r
        n = 0
        for x, y in product(range(-R, R + 1), repeat=2):
            B = [
                uniform(r, x + u, y + v)
                for u, v in shell(r)
                if index(x, y) < index(x + u, y + v)
            ]
            assert len(B) == len(set(B))
            n += len(B)
        uniform_counts.append([r, 2 * r * r + 6 * r + 5, n])
    return {"uniform": uniform_counts, "charts": [audit(3), audit(4)]}

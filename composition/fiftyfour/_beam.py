"""Optional discovery process. The rate certificate reads only the resulting bits."""

from heapq import nsmallest
from math import log2

from ..fiftythree import spaced
from .spacing import words


def beam(K, size, alpha):
    V = [3**j for j in range(K + 200)]
    W = words()
    front = [(4 * V[K], K, "", 0, 0.0)]
    best = -1
    winner = None
    for _ in range(5 * K):
        cand = {}
        for z, k, p, s, d in front:
            v = V[k]
            for b in (0, 1):
                if not p and b:
                    continue
                if b == 0 and (z <= v or p.endswith("0")):
                    continue
                c = (b + z) % 2
                level = k + c - b
                n = (z + (1 - c) - (1 - b) * v) * 3**c // 2
                if not 0 < n <= V[level] * 36 // 5:
                    continue
                if not b and n * 3 > 2 * V[level] * 36 // 5:
                    continue
                u, x = p + str(b), s + b
                e = (3**c * d + 1 - c) / 2
                if level == 6:
                    r = n + V[level] - 1
                    if spaced.LO <= r <= spaced.HI:
                        t = W[r - spaced.LO]
                        tw = u + t
                        cc = spaced.follow(level, r, t)
                        for bb in map(int, cc):
                            e = (3**bb * e + 1 - bb) / 2
                        h, N = tw.count("1"), len(tw)
                        G = (
                            log2(3) * h
                            - N
                            + log2(9 / 8) * K
                            - log2(1024 / 81)
                            - log2(e)
                        ) / (16 + 5 * K + N + h)
                        if G > best:
                            best = G
                            winner = tw
                    continue
                score = (
                    x
                    + alpha * level
                    - 0.6 * max(0.0, log2(e + 1))
                    - 0.1 * log2(n / V[level])
                    + 0.06 * b
                )
                key = (n, level, b)
                if key not in cand or cand[key][0] < score:
                    cand[key] = (score, n, level, u, x, e)
        if not cand:
            break
        front = [row[1:] for row in nsmallest(size, cand.values(), key=lambda x: -x[0])]
    return winner


if __name__ == "__main__":
    import sys

    print(beam(int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])))

"""Cyclic support quotient and induced Walsh character restrictions."""

from itertools import product, combinations
from .common import get


def run(times, inputs):
    # A generic zero relation sees all non-coloops. Its two factor
    # spans are orthogonal after an invertible diagonal change.
    rows = []
    for n, ceiling in [(7, 1), (8, 2)]:
        for keep, m in [(4, 4), (4, 5), (3, 6)]:
            r = n - keep
            choices = [
                [t, c]
                for t in range(m + 1)
                for c in range(min(m - t, ceiling) + 1)
                if t // 2 + c >= r
            ]
            rows.append([n, keep, m, 2 * r - m, choices])

    # Normalize the surviving singleton to address zero. On the
    # two-pair branch test equal magnitudes within each pair.
    def sign(a, y):
        return (-1) ** (a & y).bit_count()

    from collections import Counter

    counts = Counter()
    examples = {}
    for a, b, c, d in combinations(range(1, 16), 4):
        for v, w, x in [(b, c, d), (c, b, d), (d, b, c)]:
            for s, t in product((-1, 1), repeat=2):
                P = [
                    (sign(a, y) + s * sign(v, y), sign(w, y) + t * sign(x, y))
                    for y in range(16)
                ]
                lines = set()
                for (i, j), (k, second) in combinations(sorted(set(P)), 2):
                    lines.add((j - second, k - i, i * second - j * k))
                # If an affine combination is zero on >8 slots it must
                # also vanish at the target, since rank(I_8)=8.
                cuts = [
                    (u, vv, h)
                    for u, vv, h in sorted(lines)
                    if sum(u * i + vv * j + h == 0 for i, j in P) > 8
                ]
                impossible = any(h == 0 and (not u or not vv) for u, vv, h in cuts)
                if any(
                    a1 * b2 != b1 * a2
                    for (a1, b1, c1), (a2, b2, c2) in combinations(cuts, 2)
                    if c1 == c2 == 0
                ):
                    impossible = True
                if not impossible:
                    for L, M, N in combinations(cuts, 3):
                        if sum(
                            L[i]
                            * (
                                M[(i + 1) % 3] * N[(i + 2) % 3]
                                - M[(i + 2) % 3] * N[(i + 1) % 3]
                            )
                            for i in range(3)
                        ):
                            impossible = True
                key = (len(set(P)), len(cuts), impossible)
                counts[key] += 1
                examples.setdefault(key, [[a, v, w, x, s, t], cuts])
    return dict(
        rows=rows,
        patterns=[[k, n, examples[k]] for k, n in sorted(counts.items())],
        controls=len(get("ranks")["blocks"]),
    )

"""Attack a twelfth non-Hamilton lift by exact shortest completions on separated pairs."""

import argparse
import json
from functools import cache
from itertools import combinations
from pathlib import Path

from composition.sixty.glue import link_paths

from .issued_last import lift, longer, signature, terms, xors
from .issued_lastcheck import least


def run(activated=None):
    _, _, _, _, adj, D, _, _, z = terms()
    R = [signature(t, D) for t in longer() + ([activated] if activated else [])]
    width = 16 - len(R)
    V = list(range(1, 15))
    labels = {
        i: {
            xors(s & z[i] for j, s in enumerate(R[:8]) if a >> j & 1): a
            for a in range(256)
        }
        for i in V
    }
    earlier = {i: [labels[i][y & z[i]] for y in R[8:]] for i in V}
    masks = {i: xors(earlier[i]) ^ 255 for i in V}
    hexes = {
        i: sorted({labels[i][signature(y, D) & z[i]] for y in link_paths(adj, i)})
        for i in V
    }

    def radius(i):
        d = {0: 0}
        for k in range(1, 9):
            for x in tuple(d):
                for v in hexes[i]:
                    d.setdefault(x ^ v, k)
            if len(d) == 256:
                break
        return d

    lengths = {i: radius(i) for i in V}
    pairs = [(i, j) for i, j in combinations(V, 2) if i not in adj[j]]

    @cache
    def answer(i, t, k):
        if not k:
            return [()] if not t else []
        r = []
        for S in combinations(hexes[i], k - 1):
            u = xors(S) ^ t
            if u in hexes[i] and (not S or u > S[-1]):
                r.append((*S, u))
        return r

    @cache
    def check(i, j, x, y):
        a, b = masks[i] ^ x, masks[j] ^ y
        assert x ^ y
        basis = []
        for p, q in zip([*earlier[i], x], [*earlier[j], y], strict=True):
            basis = sorted([*basis, least(p ^ q, basis)], reverse=True)
        assert min(basis)

        def spaces(solutions):
            out = set()
            for S in solutions:
                sub = [0]
                for h in S:
                    q = least(h, basis)
                    if q in sub:
                        continue
                    sub += [v ^ q for v in sub]
                out.add(sum(1 << v for v in sub))
            return out

        for k in sorted(
            range(lengths[i][a], width + 1 - lengths[j][b]),
            key=lambda l: abs(2 * l - width),
        ):
            A = spaces(answer(i, a, k))
            if not A:
                continue
            B = spaces(answer(j, b, width - k))
            for u in A:
                for v in B:
                    if (
                        u.bit_count() * v.bit_count()
                        == (1 << (width - 1)) * (u & v).bit_count()
                    ):
                        return True
        return False

    points = json.loads(
        Path(
            "artifacts/campaign61/issued_extra.json"
            if activated
            else "artifacts/campaign61/issued_bridges.json"
        ).read_text()
    )["nonempty"]
    failures = []
    passing = []
    for h, (_, _, choices) in enumerate(points):
        for m in choices:
            row = signature(lift(adj, points[h][0], m), D)
            X = {i: labels[i][row & z[i]] for i in V}
            d = {i: lengths[i][X[i] ^ masks[i]] for i in V}
            for i, j in sorted(pairs, key=lambda p: -(d[p[0]] + d[p[1]])):
                if not check(i, j, X[i], X[j]):
                    failures.append([h, m, i, j])
                    break
            else:
                passing.append([h, m])
    return {"passing": passing, "hits": failures}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

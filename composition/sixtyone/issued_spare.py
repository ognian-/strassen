"""A ten-dimensional adjacent remainder with just five available positions."""

import argparse
import json
from functools import cache
from itertools import combinations
from pathlib import Path

from composition.sixty.glue import link_paths, rank

from .issued_last import lift, longer, signature, terms, xors
from .issued_lastcheck import least
from .issued_walks import complete


def basis(S):
    basis = []
    for s in S:
        q = least(s, basis)
        if q:
            basis = sorted([*basis, q], reverse=True)
    return basis


def additions(Y, U):
    r = rank(Y)
    assert r == 10
    K = basis(t for i, t in enumerate(Y) if rank(Y[:i] + Y[i + 1 :]) == r)
    goal = least(xors(Y), K)
    full = basis(Y)
    keep = [s for s in U if least(s, full)]
    L = {}
    for i, j in combinations(keep, 2):
        L.setdefault(least(i ^ j, K), []).append((i, j))
    # Every circuit in the quotient must lift the mandatory coloop sum.
    for a, b, c in combinations(keep, 3):
        for d, e in L.get(goal ^ least(a ^ b ^ c, K), ()):
            if c < d and complete([*Y, a, b, c, d, e], 14):
                return [U[x] for x in (a, b, c, d, e)]
    return []


def run():
    pts = json.loads(Path("artifacts/campaign61/issued_bridges.json").read_text())[
        "nonempty"
    ]
    extra = json.loads(Path("artifacts/campaign61/issued_trial.json").read_text())[
        "passing"
    ]
    _, _, _, _, adj, D, _, _, z = terms()
    R = [signature(t, D) for t in longer()]

    @cache
    def pool(i, j):
        return {
            signature(t, D) & (z[i] | z[j]): t
            for a, b in [(i, j), (j, i)]
            for t in link_paths(adj, a, b)
        }

    failures = []
    passing = []
    taps = {}
    for h, m in extra:
        J = [*R, signature(lift(adj, pts[h][0], m), D)]
        links = []
        for i, j in combinations(range(15), 2):
            if i not in adj[j]:
                continue
            u = z[i] | z[j]
            Y = [t & u for t in J]
            r = rank(Y)
            assert r >= 10
            if r == 10:
                U = pool(i, j)
                key = i, j, Y[-1]
                if key not in taps:
                    taps[key] = additions(Y, U)
                if not taps[key]:
                    failures.append([h, m, i, j])
                    break
                links.append([i, j, taps[key]])
        else:
            assert links
            passing.append([h, m, links])
    return {"passing": passing, "hits": failures}


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")

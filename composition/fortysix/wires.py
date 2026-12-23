"""Half-rank collision for pairs whose character ratio is the singleton."""

from itertools import product

from .common import get


def run(times, inputs):
    # For rank n with <= k terms of either sign the normalized
    # signed sum has eigenspaces of dimension >= n-k at +1 and -1.
    # An affine image with nonzero constant cannot fit all four.
    out = []
    for rel, m, tests in get("incidences")["results"]:
        for paired in (True, False):
            matches = max(len(t[int(not paired)][1]) for t in tests)
            if matches < 3:
                continue
            forbidden = []
            for j in [2, 4] if paired else []:
                if [0, 1, j, j + 1] not in rel:
                    continue
                sizes = []
                for b in (-1, 1):
                    R = [(1, b, *s) for s in product((1, -1), repeat=4)]
                    R = [
                        s for s in R if all(sum(s[i] for i in g) % 4 == 0 for g in rel)
                    ] * m
                    assert len(R) == 8 and all(s[j] == b * s[j + 1] for s in R)
                    sizes.extend(sum(s[j] == v for s in R) for v in (-1, 1))
                assert sizes == [4] * 4
                forbidden.append([j, sizes])
            out.append([rel, m, paired, matches, forbidden])
    return out

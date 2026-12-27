"""Known and hidden cut loss on actual incoming cycles."""

from collections import Counter, defaultdict
from itertools import combinations

from ..fiftyfour._cutdata import incoming, row, rows


def retained(n):
    W = rows(n)
    out = {}
    for k in (1, 2):
        tally = Counter()
        for lost in combinations(range(n), k):
            free = [j for j in range(n) if j not in lost]
            classes = defaultdict(list)
            R = {}
            for x in W:
                sig = (x.s, tuple(x.g[j] for j in free))
                classes[sig].append(x)
                code = x.s, tuple(x.R[j] for j in free)
                assert R.setdefault(code, sig) == sig
            for G in classes.values():
                good = {x.g for x in G}
                assert len(good) <= k
                assert len({tuple(x.R[i] for i in free) for x in G}) == 1
                if len(set(G[0].g)) == 1:
                    assert len(good) == 1
                    continue
                assert len(G) == len(good)
                if len(G) > 1:
                    choices = [i for i in free if G[0].G[i] != G[1].G[i]]
                    assert choices
                    tally["one_mark"] += 1
                    tally["incoming_ties"] += int(G[0].z == G[1].z)
                    tally["forced"] += int(len(choices) == 1)
                else:
                    tally["unique"] += 1
        out[k] = dict(tally)
    return out


def triple(n):
    words = []
    for j in (1, 7, 13):
        w = tuple(int(i in (j - 1, j)) for i in range(n))
        words.append(row(w))
    z = words[0].z
    y = next(h for h in range(1, 10) if (h * 2**n - z) % 9 == 0)
    assert all(x.z == z and incoming(x.w, y) for x in words)
    keep = [j for j in range(n) if j not in (1, 7, 13)]
    assert len({tuple((x.g[j], x.R[j]) for j in keep) for x in words}) == 1
    assert max(len({x.G[j] for x in words}) for j in keep) == 2
    return {"n": n, "z": z, "y": y, "answers": [x.G for x in words]}


def run(times, inputs):
    return {
        "nonconstant": [[n, retained(n)] for n in range(3, 13)],
        "triple": [triple(n) for n in (14, 15, 32)],
    }

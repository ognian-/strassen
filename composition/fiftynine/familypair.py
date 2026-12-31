"""Two old losses with all, and only, the affected families available."""

from collections import Counter
from itertools import combinations
from math import comb

import numpy as np
from gmpy2 import gcd

from ..fiftyfive import _oddminor as om
from ..fortyseven.common import past
from ._binprices import Instrument
from ._binsecond import relations


def study(B):
    sizes = [
        r[0]
        for r in past(56, "binpairs")[str(B.p)]["physical"]["families"][
            : 2 + int(B.p == 8)
        ]
    ]
    family = np.repeat(np.arange(len(sizes)), sizes)
    phys = np.asarray(B.physical)
    other = sorted(set(range(len(B.U))) - set(B.physical))
    bins = []
    cross = comb(len(phys), 2)
    for f in range(len(sizes)):
        assert not B.U[family == f].sum(axis=0).any()
        J = np.flatnonzero(family[phys] == f).tolist()
        extra = [x for x in other if family[x] == f]
        assert len(J) + len(extra) == sizes[f]
        cross -= comb(len(J), 2)
        # Each pair has the diagonal relation when the family is complete.
        # A partial list that already separates at gcd one certifies the same
        # result once the entire family is available.
        g = {(i, j): 0 for i, j in combinations(J, 2)}
        hit = []
        step = 0
        while step < len(extra) and g:
            stop = min(step + 16, len(extra))
            X = relations(B, extra[step:stop])
            left = {}
            for (i, j), w in g.items():
                for a, b in zip(X[i], X[j], strict=True):
                    w = gcd(w, a - b)
                    if w == 1:
                        break
                else:
                    left[i, j] = w
            g = left
            step = stop
            hit.append([step, len(g)])
        assert not g or step == len(extra)
        # Independent binary test using the physical inverse modulo two.
        inv = om.inverse(B.U[B.physical[: B.n]], bits=2)
        b = om.exact(B.U[B.physical[B.n :] + extra], inv) & 1
        b = np.pad(b, ((0, 0), (0, 2)))
        b[0, -2] = b[1, -1] = 1
        c = Counter(om.enc(b.T[J]))
        lost = sum(comb(k, 2) for k in c.values())
        assert lost == sum(v % 2 == 0 for v in g.values())
        indexes = Counter(int(v) for v in g.values())
        first = {}
        for (i, j), v in g.items():
            first.setdefault(int(v), [i, j])
        bins.append(
            {
                "size": len(J),
                "reserve": len(extra),
                "binary": lost,
                "largest": max(c.values()),
                "steps": hit,
                "indices": [[d, n, first[d]] for d, n in sorted(indexes.items())],
            }
        )
    return {"n": B.n, "different": cross, "families": bins}


def run(times=None, inputs=None):
    return [study(Instrument(p)) for p in (6, 7, 8)]

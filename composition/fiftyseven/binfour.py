"""Price four changes with a prescribed small-minor chart."""

from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from ..fiftysix._twominor import MASK, residues
from .binthree import check, panels
from .closing import compile_solver


def reduced(Y, d, p, q):
    """Eliminate entry (p,q) and scale the final, required column."""
    c = int(Y[p, q])
    assert c % 2
    idx = [i for i in range(len(Y)) if i != p]
    cols = [j for j in range(Y.shape[1]) if j != q]
    M = Y[np.ix_(idx, cols)]
    a = np.uint64(c) * M - Y[idx, q, None] * Y[p, cols]
    a[:, -1] *= np.uint64(pow(c * c * d**3, -1, MASK + 1))
    return a & np.uint64(MASK)


def chart(Y, named):
    # The cheapest coprime drop is at the end already. Choose another
    # marked drop by the first nonzero remaining column in the binary
    # image of the two proposed entrants.
    m = Y.shape[1]
    T = [int(Y[0, i]) % 2 + 2 * (int(Y[1, i]) % 2) for i in range(m)]
    q = m - 1 if T[-1] else next(j for j, k in enumerate(T) if k)
    p = 0 if T[q] & 1 else 1
    keep = [m - 1]
    if q != m - 1:
        keep.insert(0, q)
    independent = next((j for j, k in enumerate(T) if k and k != T[q]), None)
    if independent is not None and independent not in keep:
        keep.insert(0, independent)
    while len(keep) < named:
        keep.insert(0, next(i for i in range(m) if i not in keep))
    keep = keep[-named:]
    if q not in keep:
        keep[0] = q
    # If the two marked removals now include a zero column on the pair,
    # other paid entrants may still supply a pivot there.
    return p, q, keep


def run(times, inputs):
    result = {}
    with TemporaryDirectory() as loc:
        exe = compile_solver(loc, "_threeexchange")
        for name, d, A, V, drops, record in panels():
            s = perf_counter()
            windows = name in ("open", "frozen")
            Y = residues(A, V, d)[:, drops]
            p, q, keep = chart(Y, 2 + int(windows))
            assert q in keep and len(set(keep)) == len(keep)
            J = [j for j in range(Y.shape[1]) if j not in keep] + keep
            data = reduced(Y[:, J], d, p, J.index(q))
            stats = check(
                exe, data, d=1, rows=int(len(A) == 1430), cols=1 + int(windows)
            )
            result[name] = {
                "purchases": record["entrants"]
                if stats["rows"]
                else [record["entrants"][p]],
                "pivot": [p, drops[q]],
                "drops": [drops[j] for j in keep],
                "four": stats,
            }
            times[name] = perf_counter() - s
    return result

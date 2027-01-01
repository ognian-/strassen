"""Price up to five purchases with full gain and lie histories."""

from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyseven.movement import read
from . import movement_six as s
from ._write import emit

p = s.p


def choices(Y, word):
    k = 22 - len(word)
    H = p.prefix_states(Y, p.Q, 6, word)
    first = [0] * 14
    second = [0] * 14
    for j, (a, b) in enumerate(p.RIVALS):
        for e in range(k + 1):
            t = k - e
            for i, l in product(range(t + 1), range(max(0, e - 4), 1 + min(e, 4))):
                L = H[a][6 - i][4 - l]
                M = H[b][6 - t + i][4 - e + l]
                if not any(L) or not any(M):
                    continue
                for g, val in enumerate(L, 1):
                    if not val:
                        continue
                    for r in range(14):
                        bad = val & M[p.C[r][j] * g % 13 - 1]
                        first[r] |= bad
                        if e:
                            second[r] |= bad
    live = (1 << len(Y)) - 1
    priorities = [(0, 1), (13, 8), (8, 5), (2, 11), (3, 7)]
    pairs = priorities + list(product(range(14), repeat=2))
    seq = [(a, b) for a, b in pairs if all(x != y for x, y in zip(p.C[a], p.C[b]))] + [
        (a,) for a in range(14)
    ]
    out = []
    for move in seq:
        lost = first[move[0]]
        if len(move) > 1:
            lost |= second[move[1]]
        keep = live & ~lost
        if keep:
            out.append((move, p.select(Y, keep)))
            live ^= keep
        if not live:
            break
    return out, p.select(Y, live)


def solve(exe, Y, word, books, record):
    choices_, failed = choices(Y, word)
    d = 23 - len(word)
    log = {
        "h": word[14:],
        "n": len(Y),
        "rounds": books,
        "unsafe": len(failed),
        "actions": [],
    }
    record.append(log)
    print(
        "trying",
        word[14:],
        len(Y),
        len(failed),
        [(m, len(z)) for m, z in choices_],
        flush=True,
    )
    for sub, U in choices_:
        w = word + sub
        if books < 2 or d <= len(sub):
            raise ValueError
        Z = p.expand(p.expand(U)) if len(sub) == 2 else p.expand(U)
        marks, m = s.study(exe, Z, w)
        hist = np.bincount(marks, minlength=m + 15)
        residual = Z[marks >= m]
        log["actions"].append(
            [sub, len(U), len(Z), len(residual), np.flatnonzero(hist[:m]).tolist()]
        )
        if not len(residual):
            continue
        if books == 2 or len(residual) > 25000:
            log.setdefault("open", []).append(
                [sub, len(residual), residual[0].tolist()]
            )
            continue
        solve(exe, residual, w, books - 1, record)


def run():
    data = read("movement_six", 65)
    out = []
    with TemporaryDirectory() as tmp:
        exe = Path(tmp) / "act"
        s.compiler(exe)
        for word, z in zip((s.base.A, s.base.B), data["sides"]):
            U = s.base.unpack(
                np.array([int(v, 16) for v in z["failed"]], dtype=np.uint64)
            )
            solve(exe, U, word, 4, out)
    return {
        "nodes": out,
        "residual": sum(
            n["unsafe"] + sum(v[1] for v in n.get("open", [])) for n in out
        ),
    }


if __name__ == "__main__":
    emit(run)

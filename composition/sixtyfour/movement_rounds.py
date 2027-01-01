"""Choose a feedback block before committing to all its replies."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..sixtythree import movement_twentyone as old
from ._write import emit

p = old.p


def analyze(exe, Y, word):
    d = 21 - len(word)
    menu, footer = old.menus(d)
    m = len(menu)
    head = np.array([d, m, *[v for x in word for v in p.Q[x]]], dtype=np.uint64)
    line = head.tobytes() + footer + Y.tobytes()
    X = np.frombuffer(check_output([exe, "p"], input=line), dtype=np.uint16)
    assert len(X) == len(Y) and X.max() <= m + 14
    return X, m


def root(exe):
    V, _stats = old.generate(exe)
    exceptions, _ = old.old.illegal()
    V = V[~np.isin(V & np.uint64((1 << 56) - 1), old.pack(exceptions))]
    Y = old.unpack(V)
    del V
    t, m = analyze(exe, Y, old.A)
    assert len(Y) == 4587522 and (t >= m).sum() == 2910
    return Y[t >= m], t[t >= m] - m


def rescue(exe, Y, directions):
    solved = []
    g = np.arange(len(Y))
    by_reply = {}
    for i in [0, 3, 5, 7, 9, 10, 1, 2, 4, 6, 8, 11, 12, 13]:
        X = p.expand(Y[g])
        t, m = analyze(exe, X, old.A + (i,))
        scores = t.reshape((len(g), 12))
        hits = (scores < m).all(1)
        if hits.sum():
            solved.append([[i], len(g), int(hits.sum()), int((scores >= m).sum())])
        by_reply[i] = (g, scores, m)
        g = g[~hits]
        if not len(g):
            break
    print("first", len(g), solved, flush=True)
    after = g.tolist()
    # Ask two at once. Ignore a first direction that would allow
    # a free match at top reserve, or no common safe second direction.
    for i, (ids, scores, m) in by_reply.items():
        if not len(g):
            break
        viable = ids[(scores < m + 14).all(1)]
        for k in range(14):
            if k == i or i != int(directions[g[0]]) and len(g) > 400:
                continue
            if len(g) > 400 and k not in (0, 1, 3, 4, 7):
                continue
            gg = g[np.isin(g, viable)]
            if not len(gg):
                break
            X = p.expand(p.expand(Y[gg]))
            t, z = analyze(exe, X, old.A + (i, k))
            now = t.reshape((len(gg), 144))
            hits = (now < z).all(1)
            if hits.sum():
                solved.append([[i, k], len(gg), int(hits.sum()), int((now >= z).sum())])
                g = g[~np.isin(g, gg[hits])]
            if not len(g):
                break
        if not len(g):
            break
    print("second", len(g), len(solved), flush=True)
    return {"hit": solved, "remaining": g.tolist(), "one": after}


def run():
    with TemporaryDirectory() as d:
        exe = Path(d) / "round"
        check_output(
            ["g++", "-march=native", "-O2", "-std=c++17", "-x", "c++", "-", "-o", exe],
            input=old.PACKER + old.FAST,
            text=True,
        )
        Y, guess = root(exe)
        result = rescue(exe, Y, guess)
        result["prefix"] = [hex(int(v)) for v in old.pack(Y)]
    return result


if __name__ == "__main__":
    emit(run)

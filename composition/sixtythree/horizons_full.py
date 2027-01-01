"""Reopen all unresolved fifth-crossing routes, both orientations."""

import numpy as np

from ..sixtyone import horizons_polygon as P
from ..sixtyone.horizons_stocks import old
from ._write import emit


def run():
    data = old(63, "horizons_travel")
    out = {}
    for mark, table in data["arms"].items():
        full = mark == "blind"
        A = P.panels(7, "blind" if full else False)
        X = np.array([A[0, i] for i in range(32)])
        ans = {}
        for cap in (2, 3):
            best, w0, orders = table["upper"][str(cap)]
            lower = table["trials"]
            history = []
            for w, v, row in lower:
                if v >= best or not any(c == cap and z == 0 for c, z, _ in row):
                    continue
                G, pairs = P.laws(6, w, X)
                if v + 1 == best:
                    G = {k: q for k, q in G.items() if k[1] < 16}
                while True:
                    q = P.price(G, pairs, cap)
                    if q is None or q["columns"] >= best:
                        history.append([w, v, len(pairs), q, None])
                        break
                    bad = P.damage(G, q["orders"])
                    history.append([w, v, len(pairs), q, bad])
                    if not bad:
                        best, w0, orders = q["columns"], w, q["orders"]
                        break
                    pairs = np.vstack([pairs, bad])
                print(mark, cap, w, best, flush=True)
            G, _ = P.laws(6, w0, X)
            assert not P.damage(G, list(map(tuple, orders)))
            ans[cap] = [best, w0, orders, history]
        out[mark] = ans
    return out


if __name__ == "__main__":
    emit(run)

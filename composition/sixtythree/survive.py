"""Rebuild every four-loss obligation as a normalized syndrome over its field."""

from itertools import combinations

import numpy as np

from composition.sixtyone.triples import ADVANCED, PANEL, ROLES, STATES
from composition.sixtytwo.retire import read

from ._write import emit


def stock():
    base = [w[1:] for w in ADVANCED] + ["o0123", "o4567"] + PANEL[1].split() + ["o0135"]
    return base, ["o" + s for s in STATES] + list(ROLES)


def elimination(old, items, p):
    n = len(old)
    a = np.c_[old, np.eye(n, dtype=int)] % p
    for i in range(70):
        j = i + np.flatnonzero(a[i:, i])[0]
        a[[i, j]] = a[[j, i]]
        t = a[i] * pow(int(a[i, i]), -1, p) % p
        a = (a - a[:, i, None] * t) % p
        a[i] = t
    assert np.array_equal(a[:, :70], np.eye(n, 70, dtype=int))
    return a[70:, 70:], items @ a[:70, 70:] % p


def demands(h, p):
    groups = {}
    cols = h.T
    for i, j in combinations(range(len(cols)), 2):
        for k in range(1, p):
            d = (cols[i] + cols[j] * k) % p
            t = int(d[np.flatnonzero(d)[0]])
            v = bytes((d * pow(t, -1, p) % p).tolist())
            groups.setdefault(v, []).append((i, j, k, t))
    incidence = []
    for group in groups.values():
        for (i, j, k, t), (a, b, c, u) in combinations(group, 2):
            assert len({i, j, a, b}) == 4
            if j < a:
                v = [0] * len(cols)
                v[i], v[j], v[a], v[b] = u, u * k, -t, -t * c
                incidence.append(v)
    return np.array(incidence, dtype=int), max(map(len, groups.values()))


def array():
    base, items = stock()
    original = np.array(list(map(read, base)), dtype=int)
    block = np.array(list(map(read, items)), dtype=int)
    pieces = []
    peaks = []
    for p in (2, 3, 5):
        h, r = elimination(original, block, p)
        d, m = demands(h, p)
        assert not (d @ h.T % p).any()
        pieces.append((r @ d.T % p) != 0)
        peaks.append(m)
    cuts = np.column_stack(pieces)
    assert [a.shape[1] for a in pieces] == [2129, 87, 3]
    return items, cuts, peaks


def shortlist():
    base, items = stock()
    h, r = elimination(
        np.array(list(map(read, base)), dtype=int),
        np.array(list(map(read, items)), dtype=int),
        2,
    )
    g = {}
    for i, j in combinations(range(81), 2):
        g.setdefault(bytes((h[:, i] ^ h[:, j]).tolist()), []).append((i, j))
    ii, jj = np.triu_indices(len(items), 1)
    sizes = {}
    for t in sorted(g.values(), key=len, reverse=True):
        if len(t) < 5:
            break
        a, b = np.array(t).T
        v = r[:, a] ^ r[:, b]
        zero, one = [
            np.packbits(np.pad(v ^ c, ((0, 0), (0, 16 - len(t)))), axis=1)
            .copy(order="C")
            .view(np.uint16)
            .ravel()
            for c in (1, 0)
        ]
        keep = np.ones(len(ii), dtype=bool)
        for x in (zero, one):
            for y in (zero, one):
                keep &= np.bitwise_count(x[ii] & y[jj]) <= 4
        ii = ii[keep]
        jj = jj[keep]
        sizes[len(t)] = len(ii)
    assert len(ii) < 6
    return {
        "remaining": sorted(sizes.items(), reverse=True),
        "pairs": [[items[i], items[j]] for i, j in zip(ii, jj, strict=True)],
    }


def retired():
    import json
    from pathlib import Path

    from composition.sixtyone.triples import FIRST

    panels = json.loads(
        (Path(__file__).parents[2] / "artifacts/campaign63/trades.json").read_text()
    )["survivors"]
    _, items = stock()
    block = np.array(list(map(read, items)), dtype=int)
    out = []
    for stocklist, sets in zip([FIRST, ADVANCED], panels, strict=True):
        for extra in sets:
            base = [w[1:] for w in stocklist] + ["o0123", "o4567"] + extra
            old = np.array(list(map(read, base)), dtype=int)
            h, r = elimination(old, block, 2)
            d, _ = demands(h, 2)
            assert not (d @ h.T % 2).any()
            # Each quadruple has size four. XOR all candidate responses in parallel.
            q = np.flatnonzero(d).reshape(-1) % 80
            responses = np.packbits(r.T, axis=1, bitorder="little")
            meet = np.bitwise_xor.reduce(responses[q.reshape(-1, 4)], axis=1)
            possible = []
            for j in range(72):
                selected = meet[d[:, j] != 0]
                assert len(selected) > 0
                bits = np.unpackbits(
                    np.bitwise_and.reduce(selected, axis=0), bitorder="little"
                )
                names = [items[k] for k in np.flatnonzero(bits[: len(items)])]
                assert base[j] in names
                possible.append([len(selected), [w for w in names if w != base[j]]])
            out.append(
                {
                    "extra": extra,
                    "bad": len(d),
                    "trials": possible,
                    "total": sum(len(p[1]) for p in possible),
                }
            )
    return out


def run():
    items, c, peaks = array()
    data = []
    for n in (2129, 2219):
        labels = {
            int.from_bytes(b, "little"): w
            for w, b in zip(
                items, np.packbits(c[:, :n], axis=1, bitorder="little"), strict=True
            )
        }
        data.append(
            [
                len(labels),
                max(x.bit_count() for x in labels),
                min(c[:, :n].sum(0)).item(),
            ]
        )
    return {
        "types": data,
        "peaks": peaks,
        "extension": shortlist(),
        "retire": retired(),
    }


if __name__ == "__main__":
    emit(run)

"""Fresh labelled prime and shortcut witnesses on twelve and fourteen sites."""

from collections import defaultdict
from functools import cache
from itertools import combinations
from math import isqrt
from time import perf_counter

import numpy as np

from ..fiftyfive._ulamsites import primes, rings
from ..fiftyfive.oddmotion import arrange, geometric, mask
from ..fiftyfive.ulamodd import offset_map
from ._oriented import available, board, cuts, ideal, reverse, shortcut
from .wavekeys import BANDS


def segment(first, n, small):
    out = np.ones(n, dtype=bool)
    for p in small:
        if p * p >= first + n:
            break
        out[max(p * p - first, (-first) % p) :: p] = False
    return out


def words(r, m, c, prime, extra):
    n = 2 * m
    h = 4 * r // m
    first = (2 * r - 1) ** 2 + c
    powers = 1 << np.arange(n)
    yield "prime", powers @ prime.reshape(n, h)
    if not extra:
        return
    q = (h & -h).bit_length() - 1
    x = np.arange(first, first + 8 * r, dtype=np.int64).reshape(n, h)
    assert np.array_equal(x, first + np.arange(n)[:, None] * h + np.arange(h))
    z = x
    for bit in range(q + 11):
        if bit >= q:
            yield f"digit{bit - q}", powers @ ((x >> bit) & 1)
            yield f"shortcut{bit - q}", powers @ (z & 1)
        z = shortcut(z)


def census(m, a, b, extra=True, filtered=False):
    n = 2 * m
    masks, store, orbit, reps, _ = board(m)
    small = list(map(int, np.flatnonzero(primes(isqrt((2 * b + 1) ** 2 + 1)))))
    hist = defaultdict(lambda: np.zeros(1 << n, dtype=np.int64))
    records = defaultdict(lambda: defaultdict(list))
    cap = abs(store).max(axis=1)
    per_ring = []
    for r, h in rings(a, b, m):
        if filtered and h % 210:
            continue
        p = segment((2 * r - 1) ** 2 + 1, 8 * r + 1, small)
        assert not p[0] and not p[-1]
        per_ring.append([r, int(p.sum())])
        for c in (1, 2):
            for key, W in words(r, m, c, p[c - 1 : c - 1 + 8 * r], extra):
                hist[c, key] += np.bincount(W, minlength=1 << n)
                if key == "prime" or (key.startswith("shortcut") and int(key[8:]) >= 6):
                    rec = records[c, key]
                    O = orbit[W]
                    for i in np.flatnonzero(cap[O]):
                        x = int(O[i])
                        if len(rec[x]) < cap[x]:
                            rec[x].append([r, int(i) + 1, int(W[i])])
    assert np.array_equal(hist[1, "prime"], hist[2, "prime"])
    for c in (1, 2):
        assert int(
            hist[c, "prime"] @ np.array([x.bit_count() for x in range(1 << n)])
        ) == sum(v for _, v in per_ring)
    table = {}
    bank = {}
    for (c, key), allwords in hist.items():
        occ = np.zeros(len(orbit), dtype=np.int64)
        np.add.at(occ, orbit[masks], allwords[masks])
        cases = available(m, masks[allwords[masks] > 0])
        cases[0] = int(np.count_nonzero(occ))
        vals = store[reps]
        feasible = np.all(abs(vals) <= occ[reps, None], axis=0)
        fitted = list(map(int, np.flatnonzero(feasible)))
        signed = occ[reps] @ vals
        assert np.array_equal(signed, -occ[reps] @ store[[reverse(x, n) for x in reps]])
        sel = f"{c}/{key}"
        table[sel] = {
            "records": int(allwords.sum()),
            "middle": int(occ.sum()),
            "support": cases,
            "attained": fitted,
            "odd": signed.tolist(),
        }
        if key == "prime":
            table[sel]["histogram"] = occ[reps].tolist()
        if fitted and (
            key == "prime" or key in ("shortcut6", "shortcut7", "shortcut8")
        ):
            need = abs(vals[:, fitted]).max(axis=1)
            bank[sel] = [
                [int(x), records[c, key][int(x)][:z]]
                for x, z in zip(reps, need, strict=True)
                if z
            ]
            assert sum(len(v) for _, v in bank[sel]) == int(need.sum())
    return {"radii": per_ring, "filtered": filtered, "table": table, "labels": bank}


@cache
def witness(m, j):
    n = 2 * m
    _masks, store, orbit, reps, _ = board(m)
    col = store[:, j]
    rad, t = geometric(m)[j]
    order, start, path = arrange(t)
    price = col[mask(t)]
    assert abs(price) == 1 and len(path) == rad
    support = np.flatnonzero(col)
    assert all((orbit == r).sum() == n for r in reps if col[r])
    assert (
        min(len(arrange(tuple(i for i in range(n) if x >> i & 1))[2]) for x in support)
        == rad
    )
    # All proper marginals follow by summing these. The plain totals remain fixed.
    for q in combinations(range(n), m - 1):
        a = mask(q)
        assert sum(col[a | 1 << j] for j in range(n) if not a >> j & 1) == 0
    assert int(col.sum()) == 0
    complement = (1 << n) - 1 - mask(t)
    union = sum(int(col[x]) for x in support if x & complement)
    signed = sum(
        int(col[x]) * (-1) ** (m - int(x & mask(t)).bit_count()) for x in support
    )
    assert union == -price and signed == price * (1 << m)
    offsets = offset_map(m)

    def shift(order):
        return sum(
            int(col[x]) * offsets[tuple(i for i, b in enumerate(order) if x >> b & 1)]
            for x in support
        )

    assert shift(order) == int(price) * 4 ** (m - 1)
    assert all(shift(list(range(k, n)) + list(range(k))) == 0 for k in range(n))
    return {
        "side": int(abs(col[reps]).sum() // 2),
        "window": list(t),
        "price": int(price),
        "radius": rad,
        "cut": (start + m) % n,
        "swaps": path,
        "offset": shift(order),
        "union": union,
        "signed": signed,
    }


def progression(m):
    n = 2 * m
    masks, _store, orbit, reps, pairs = board(m)
    upper = cuts(n)
    allbits = available(m, np.intersect1d(upper, masks))
    assert allbits[1] == 0
    absent = [int(x) for x in pairs[:, 0] if x not in orbit[upper]]
    rows = []
    for s in range(11):
        a, b = [ideal(n, s, k) for k in (False, True)]
        assert set(a) <= set(upper)
        rows.append([available(m, np.intersect1d(w, masks)) for w in (a, b)])
    return {"reps": reps.tolist(), "affine": allbits, "absent": absent, "ideal": rows}


def run(times, inputs):
    result = {}
    for m in (6, 7):
        stamp = perf_counter()
        block = progression(m)
        block["witnesses"] = {str(j): witness(m, j) for j in (0, -1)}
        times[f"ideal{m}"] = perf_counter() - stamp
        block["bands"] = {}
        windows = [(*b, True, False) for b in BANDS] + [
            (6144, 12287, False, False),
            (12288, 24575, False, False),
        ]
        for t in range(6):
            if t >= 4:
                a = 24576 << (t - 4)
                windows.append((a, 2 * a - 1, False, True))
            a, b, extra, filtered = windows[t]
            stamp = perf_counter()
            stats = census(m, a, b, extra, filtered)
            block["bands"][str(a)] = stats
            times[f"ring{m}_{a}"] = perf_counter() - stamp
            if (
                t >= 3
                and len(stats["table"]["1/prime"]["attained"]) == board(m)[1].shape[1]
            ):
                break
        result[str(2 * m)] = block
    return result

"""A universal reduction of guarded terminal menus keeping both lie and change caps."""

from itertools import combinations, pairwise

from ..fiftyseven.movement import read
from ..sixtyfive import movement_six as old
from ..sixtyfive.movement_codes import bits
from ._write import emit

p = old.p


def budget(word, j):
    # Minimum changes after exactly e nontruths, with arbitrary terminal ratio v.
    T = [[0] * 12] + [[99] * 12 for _ in range(8)]
    for i, b in enumerate(word, 1):
        true = p.C[b][j] - 1
        H = [[99] * 12 for _ in range(9)]
        for e in range(9):
            V = T[e]
            H[e][true] = min(V[true], min(V) + 1)
            if e:
                U = T[e - 1]
                extra = min(U) + 1
                H[e] = [min(s, t, extra) for s, t in zip(H[e], U)]
            # Ignore all but the last guard in the necessary test.
        T = H
    return T


def ends(indices, d):
    if d <= 5:
        sub = old.base.menus(d)[0]
        return [sub[i] for i in indices]
    Z = old.base.menus(5)[0]

    def iterate(w):
        if len(w) == d:
            yield w
        else:
            for a in range(14):
                if all(t != r for j in w[-2:] for t, r in zip(p.C[j], p.C[a])):
                    yield from iterate(w + (a,))

    def cost(w):
        return sum(
            1 << (6 + i - k)
            for i, k in combinations(range(len(w)), 2)
            for x, y in zip(p.C[w[i]], p.C[w[k]])
            if x == y
        )

    base = old.base.LAST + (0, 1)[: d - 5]
    out = [base]
    for w in Z:
        if len(out) > max(indices):
            break
        u = min(iterate(w), key=cost)
        if u != base:
            out.append(u)
    return [out[i] for i in indices]


def footprint(word, indices):
    d = 23 - len(word)
    specs = []
    for j in range(6):
        T = budget(word, j)
        for e, row in enumerate(T):
            for v, s in enumerate(row, 1):
                for b in range(max(s, len(word) - 2 - e), 13):
                    specs.append((j, v, 12 - b, 8 - e))
    masks = {}
    for a, w in enumerate(ends(indices, d)):
        bad = 0
        for j in range(6):
            R = [p.C[t][j] for t in w]
            best = {}
            for k in range(d):
                rows = [
                    (u[0], sum(x != y for x, y in pairwise(u)))
                    for u in combinations(R, d - k)
                ]
                for v in range(1, 13):
                    best[v, k] = min(
                        best.get((v, k - 1), 99), min(n + (v != r) for r, n in rows)
                    )
            for h, (i, v, s, e) in enumerate(specs):
                if i == j and best[v, e] <= s:
                    bad |= 1 << h
        masks[indices[a]] = bad
    cover = []
    for i, b in masks.items():
        saved = min((a.bit_count(), k) for k, a in masks.items() if not a & ~b)[1]
        cover.append([i, saved])
    print(word[14:], len(indices), len({b for a, b in cover}), flush=True)
    return cover


def run():
    data = read("movement_six", 65)
    phases = read("movement_double", 65)["nodes"]
    plans = {tuple(q["h"]): q["actions"] for q in phases}
    book = []

    def price(v, indices):
        rows = footprint(p.W + v, indices)
        tail = [price(v + tuple(sub), lab) for sub, _, _, _, lab in plans.get(v, [])]
        k = bits([0] * len({j for i, j in rows}) + tail)
        book.append([v, rows, tail, k])
        return k

    out = []
    for v, z in zip(((2, 11), (10, 11)), data["sides"]):
        out.append(price(v, sorted({i for i, n in z["fixed"]} | {0})))
    return {"cover": book, "price": bits(out)}


if __name__ == "__main__":
    emit(run)

"""Pay every bit, inspect every date and restore every incoming socket."""

from collections import Counter
from itertools import combinations, permutations, product

from ..sixtyone.rightsets_inspect import guard, read, stock
from ._write import emit


def pushes():
    W = [V for r, V in stock() if r == 7][26]
    block = read("rightsets_rank", 60)["payment"]["blocks"][6]
    for T in read("rightsets_inspect", 61)["new"]:
        a = guard(W, T)
        assert T[a - 7 : a + 9] == block
    # Last action can be delayed only inside the block in this experiment.
    regs = [0, 0]
    actions = []
    for i, (op, k, u, v) in enumerate(block):
        if op == "p":
            regs[k] = 1 << u
        elif op == "s":
            regs[k] = regs[0] ^ regs[1]
        else:
            regs[k] = 0
            continue
        end = next((j for j in range(i + 1, 16) if block[j][1] == k), 16)
        actions.append([i, regs[k], end, v])
    rows = {}
    for mask in range(1 << len(actions)):
        x = 0
        for j, (_, v, _, _) in enumerate(actions):
            if mask >> j & 1:
                x ^= v
        rows.setdefault(x, []).append(mask)
    paid = sum(v.bit_count() for *_, v in actions)
    support = rows.keys()
    active = [j for j in range(15) if 1 << j in support]
    assert set(active) == {3, 10, 12, 13, 14}
    allplans = []
    for limit in (0, 1, 2):
        paths = {(0, 0, 0): []}
        for bit in (1, 2, 4, 8, 16, 32, 64, 128):
            goal = sum(1 << j for j in active if W[j][2] & bit)
            offers = {}
            for mask in rows[goal]:
                use = [t for j, t in enumerate(actions) if mask >> j & 1]
                for dates in product(
                    *(
                        range(d, min(15, d if limit == 0 else e - 2 + limit) + 1)
                        for d, f, e, v in use
                    )
                ):
                    delay = sum(
                        t != d for t, (d, _, _, _) in zip(dates, use, strict=True)
                    )
                    if delay > 2:
                        continue
                    live = 0
                    fault = 0
                    for j in range(16):
                        for t, (_, f, _, _) in zip(dates, use, strict=True):
                            if t == j:
                                live ^= f
                        if live & ~goal:
                            fault |= 1 << j
                    assert live == goal
                    offers.setdefault((len(use), delay, fault), [bit, mask, dates])
            P = {}
            for (p, d, f), Y in paths.items():
                for (u, y, q), row in offers.items():
                    if d + y <= 2 and p + u <= paid + 6:
                        P.setdefault((p + u, d + y, f | q), Y + [row])
            paths = P
        assert min(t[0] for t in paths) == paid
        cuts = {}
        for (u, d, v), certificate in sorted(paths.items()):
            # Ignore a clean prefix and suffix when counting islands.
            k = (v & ~(v << 1)).bit_count()
            kind = "clean" if not k else ("one" if k == 1 else "split")
            cuts.setdefault((kind, d), [u + 44 - paid, v, certificate])
        allplans.append(
            [
                limit,
                [list(k) + v for k, v in sorted(cuts.items())],
                sorted({f for p, d, f in paths if p == paid}),
            ]
        )
    return {"actions": actions, "paid": paid, "plans": allplans}


def tariffs(v, w):
    n = sum(a != b for a, b in zip(v, w, strict=True))
    return n, n + sum(a // 14 != b // 14 for a, b in zip(v, w, strict=True))


def layouts(D):
    # All states respecting the initial homes, dual order in mixed states.
    banks = []
    for base in (0, 14):
        beds = list(range(base, base + 12))
        absent = [i for i in beds if i in D]
        spare = [j for j in (base + 12, base + 13) if j not in D]
        banks.append(
            [
                (
                    [i if i not in D else p[absent.index(i)] for i in beds],
                    p[len(absent) :],
                )
                for p in permutations(spare)
            ]
        )
    return sorted({tuple(a + b + list(e + f)) for (a, e), (b, f) in product(*banks)})


def folding():
    S = {frozenset(D): layouts(set(D)) for D in combinations(range(28), 2)}
    counts = Counter()
    for D, L in S.items():
        for v in L:
            assert set(v) == set(range(28)) - D
            for u in D:
                for w in v:
                    R = S[(D - {u}) | {w}]
                    b = min(tariffs(v, t) for t in R)
                    assert b[0] <= 3 and b[1] <= 4
                    counts[b] += 1
    close = Counter()
    for D, L in S.items():
        if not D <= {12, 13, 26, 27}:
            continue
        for v in L:
            for u in D:
                for w in v:
                    for m in S[(D - {u}) | {w}]:
                        a = tariffs(v, m)
                        assert a[0] <= 3 and a[1] <= 4
                        close[a] += 1
    return {
        "states": sum(map(len, S.values())),
        "transitions": sorted(counts.items()),
        "reset": sorted(close.items()),
    }


def run():
    return {
        "inspection": pushes(),
        "fold": folding(),
        "control": read("rightsets_delay", 62)["fold"]["triangles"],
    }


if __name__ == "__main__":
    emit(run)

"""Which named clients force an early count or an after-loss distinction?"""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations

from ..fiftyeight._rightsets_clients import FULL, active, command, lv, tables, union
from ..fiftyseven.rightsets import read
from .rightsets_common import emit


def minimal(A):
    V = []
    for q in sorted(set(A), key=lambda q: (q.bit_count(), q)):
        if not any(w & q == w for w in V):
            V.append(q)
    return V


def redundant(family, copies=0, n=21):
    # Bits n..2n-1 name a second physical customer of the same type.
    out = []
    for mask in family:
        choices = [mask]
        for j in range(n):
            if not mask >> j & 1:
                continue
            add = [w for w in family if not w >> j & 1]
            if copies >> j & 1:
                add.append(1 << (j + n))
            choices = minimal(v | w for v in choices for w in add)
        out.extend(choices)
    return minimal(out)


def forced(rows, full=FULL):
    """Minimal client sets on which no row can serve all clients individually."""
    A = [0]
    for v in minimal(full & ~w for w in rows):
        L = []
        for q in A:
            if q & v:
                L.append(q)
            else:
                L.extend(q | 1 << j for j in range(full.bit_length()) if v >> j & 1)
        A = minimal(L)
    return A


def base(P, h):
    S = [P[1 + 2 * j] | P[2 + 2 * j] for j in range(5)]

    # At least h+1 different live domains are available before protection.
    def threshold():
        bit = [FULL] + [0] * (h + 1)
        for q in S:
            for j in range(h + 1, 0, -1):
                bit[j] |= q & bit[j - 1]
        return bit[-1]

    return threshold() | P[0]


@cache
def budgets(H, h):
    # The first column is no reserve. The other ten are protected singletons.
    a = base(H, h)
    return [a, *[v | a for v in H[1:]]]


def cost_zero(values, h):
    # Removing a single command matters precisely on the clients it
    # serves alone at some loss. Count once, then remove one column.
    S = command(3)
    out = {x: [] for x in [None, *S]}
    for site in command(1):
        common = FULL
        missing = defaultdict(int)
        for m in lv.stocks(h):
            one = two = 0
            live = [
                (x, v)
                for x, v in zip(S, values, strict=True)
                if v and not x & ~(m | site)
            ]
            for x, v in live:
                two |= one & v
                one |= v
            common &= one
            for x, v in live:
                missing[x] |= v & ~two
        for x, vals in out.items():
            vals.append(common & ~missing[x])
    return out


def panel(lines, clients):
    mobile = [defaultdict(list) for _ in range(3)]
    before = [defaultdict(list) for _ in range(3)]
    compare = [[0] * 1024 for _ in range(3)]
    sites = [defaultdict(list) for _ in range(3)]
    constant = None

    def track(k, u, a, C, fixed, late):
        for d, y in ((before[k], union(fixed)), (mobile[k], late)):
            if y:
                d[y].append([u, a, C])
        compare[k][u] |= union(fixed)
        if fixed[0]:
            sites[k][0].append(fixed[0])
        if fixed[-1]:
            sites[k][9].append(fixed[-1])
        if u == 576 and fixed[8]:
            sites[k]["narrow"].append(fixed[8])

    for row in lines:
        u, a, c, e, r, f, *vals = map(int, row.split())
        C = [c, e, r, f]
        if not a:
            assert u == 1023
            constant = vals
            continue
        for k in range(3):
            if a == 2:
                fixed = [vals[0]] * 11
                late = vals[0]
            else:
                p, q = tuple(vals[:11]), tuple(vals[11:])
                fixed = [
                    v & w
                    for v, w in zip(budgets(p, k + 1), budgets(q, k + 1), strict=True)
                ]
                late = union(p) & union(q)
            track(k, u, a, C, fixed, late)
    assert constant
    # When no bits are spent on the first bin, all second masks of width up
    # to three are legal except the exact same first command.
    for k in range(3):
        F = cost_zero(constant, k + 1)
        for u in range(1024):
            banned = u if u in F else None
            fixed = F[banned]
            track(
                k,
                u,
                0,
                [(1 << min(6, 1 + u.bit_count())) - 1, 0, 0, 0],
                fixed,
                union(fixed),
            )

    old = read("rightsets_witness", 60)
    assert list(map(list, clients)) == old["clients"]
    for k in range(3):
        assert compare[k] == [FULL ^ t[k][3] for t in old["counts"]]

    def summarize(records):
        controls = records[FULL]
        masks = Counter(x[0] for x in controls)
        alts = [r for r, Q in records.items() if r != FULL and Q]
        other = [r for r, Q in records.items() if any(q[0] not in masks for q in Q)]
        return {
            "counts": sorted(masks.items()),
            "all": sorted(controls),
            "rules": forced(alts),
            "forces_mask": forced(other),
            "classes": [[z, records[z][0]] for z in sorted(set(alts))],
        }

    out = []
    for k in range(3):
        detail = {}
        for name, S in sites[k].items():
            maxima = [FULL ^ v for v in minimal(FULL ^ x for x in S)]
            detail[str(name)] = [maxima, FULL ^ union(S)]
            if name == "narrow":
                detail["two"] = forced(a | b for a in maxima for b in maxima)
        out.append(
            {
                "sites": detail,
                "now": summarize(before[k]),
                "later": summarize(mobile[k]),
            }
        )
    return out


def local(games, clients):
    _, permit = lv.direct(games)
    stocks = [1023] + [m for h in range(1, 4) for m in lv.stocks(h)]
    active_ids = {i for row in clients for i in row}
    auto = set(games) - active_ids
    info = []
    for g in (15, 48):
        op = []
        for v in command(1):
            good = {i for i in games if permit(i, 887, g, v)}
            assert auto <= good
            op.append((v, sum(1 << j for j, z in enumerate(clients) if set(z) <= good)))
        row = []
        for q in range(10):
            for m in stocks:
                reachable = {v: s for v, s in op if not v & ~(m | 1 << q)}
                failure = FULL ^ union(reachable.values())
                common = next((v for v, s in reachable.items() if s == FULL), None)
                if common is not None:
                    continue
                entry = [q, 1023 ^ m, failure, forced(reachable.values())]
                if not failure:
                    choices = next(
                        (
                            (a, b)
                            for a, b in combinations(reachable, 2)
                            if reachable[a] | reachable[b] == FULL
                        ),
                        None,
                    )
                    entry.append(choices)
                row.append(entry)
        universals = [v for v, s in op if s == FULL]
        goodsites = [q for q in range(10) if all(r[0] != q for r in row)]
        info.append(
            {
                "bin": g,
                "op": op,
                "conflicts": row,
                "all": universals,
                "sites": goodsites,
            }
        )
    return info


def postage(data, games, clients, multip):
    copies = sum(1 << j for j, v in enumerate(multip) if v > 1)
    results = []
    for z in data[-1]["now"], data[-1]["later"]:
        rules = z["rules"]
        res = redundant(rules, copies)
        results.append({"robust": res, "unique": redundant(rules)})
    _, permit = lv.direct(games)
    rules = []
    for u, a, C in data[-1]["later"]["all"]:
        assert a == 1
        sites = [
            [v for v in command(1) if u != v and all(permit(i, u, g, v) for i in games)]
            for g in C[:2]
        ]
        rules.append([u, C, sites])
    return {"price": results, "postponed": rules}


def run():
    games = active()
    clients, multip, _ = lv.pack(games)
    data = panel(tables(games), clients)
    return {
        "clients": clients,
        "multiplicities": multip,
        "coverage": data,
        "retiming": postage(data, games, clients, multip),
        "local": local(games, clients),
    }


if __name__ == "__main__":
    emit(run)

"""The third vulnerable address can disappear at any remaining deadline."""

from functools import cache
from itertools import combinations

from ..sixtythree import movement_third as old
from ._write import emit

m = old.m
K = old.K | {1420}


def names(x):
    while x:
        yield (x & -x).bit_length() - 1
        x &= x - 1


def schedule(H, stock, at, focus=False):
    keys = sorted(stock)
    B = sum(1 << j for j, v in enumerate(keys) if v in m.B)
    truth = [sum(1 << u for u, (_, r, e) in enumerate(H) if r >> j & 1) for j in keys]
    classes = [
        sum(1 << u for u, (w, r, e) in enumerate(H) if w == i)
        for i in {v[0] for v in H}
    ]
    credit = sum(1 << u for u, (w, r, e) in enumerate(H) if e)

    @cache
    def solve(c, t, Q, d, owed):
        a = c | t
        if not a or any(v & a == a for v in classes):
            return (-1,)
        if not d or sum(d + 1 if v & c else int(bool(v & t)) for v in classes) > 1 << d:
            return ()
        used = set()
        found = []
        date = 6 - d
        opts = (
            [0, 1]
            if owed and date in at and date < max(at)
            else [int(owed and date == max(at))]
        )
        for j in names(Q):
            q = truth[j] & a
            # Only suppress repeated/complementary questions when no
            # later vulnerability affects either participant.
            if (not owed and date > 2 or not Q & B) and (q in (0, a) or q in used):
                continue
            used.update([q, a ^ q])
            turn = Q ^ (1 << j)
            paid = turn & B
            drops = [
                (sum(1 << w for w in L), owed - extra)
                for extra in opts
                for L in combinations(
                    names(paid), min(int(date <= 2) + extra, paid.bit_count())
                )
            ]
            if all(
                solve(c & h, (t & h) | (c & ~h), turn ^ r, d - 1, o)
                for h in (q, a ^ q)
                for r, o in drops
            ):
                found.append(keys[j])
                if d != 5 or not focus:
                    break
        return tuple(found)

    w = solve(credit, ((1 << len(H)) - 1) ^ credit, (1 << len(keys)) - 1, 5, 1)
    solve.cache_clear()
    return w


def prices():
    data = m.read("movement_third", 63)["late"]
    # Preserve the topic list.  One further signal asks for *every* group.
    total = [0] * 3
    for ticket, r, p, s, extra, checksum in data["partitions"]:
        early = 1050 + 945 - r + 105 - p
        late = 1050 + s + extra + 105 - p
        both = late + (945 - r - extra)
        for i, k in enumerate((early, late, both)):
            total[i] += k
    assert total[:2] == [245447, 144877] and total[2] - total[0] == 1375
    return total


def run():
    _, raw, _arcs, ids = old.reconstruct()
    patch = m.read("movement_third", 63)["patch"]
    links = m.read("movement_double_policies", 60)["results"][1]["trees"]
    fixed = 0
    missing = {i: v for i, b, v in patch if b}
    assert sorted(ids) == sorted(i for i, t in links)
    pilots = []
    print("prepared", len(ids), len(missing), flush=True)
    for i, tree in links:
        H = m.t.bt.options(i, raw)
        used, _ = m.t.bt.replay(H, tree)
        if i not in missing:
            if not set(used) <= K - m.B:
                assert old.check(H, K - m.B, ()) is not None
            fixed += 1
            continue
        row = []
        for at in [(3, 4, 5), (2,), (2, 3, 4, 5)]:
            row.append(list(schedule(H, K, at, i in (7717535748, 4294983684))))
        if not row[-1]:
            row.append(list(schedule(H, K | {1426}, (2, 3, 4, 5))))
        pilots.append([i, row])
        print(i, row, flush=True)
    assert fixed == 644 and all(r[0] and r[-1] for i, r in pilots)
    V = m.t.bt.options(7717535748, raw)
    G = []
    for a, b in combinations(V, 2):
        if a[0] == b[0] or not min(a[2], b[2]):
            continue
        row = sorted(names((a[1] ^ b[1]) & m.mask(K)))
        if len(row) <= 5:
            G.append(row)
    result = {"all": pilots, "retained": fixed, "pressure": G, "prices": prices()}
    return result


if __name__ == "__main__":
    emit(run)

"""Move one auxiliary across any number of fixed calls on the 538 repair."""

from ..sixtyone.choicesrepair import checker, compact, contacts, inputs, local
from ._write import emit


class AnyDate:
    """Let the greedy physical clock determine the date of every old occurrence."""

    def __eq__(self, value):
        return True


def candidates(tables, needed, forbidden):
    owners = [[] for i in range(130)]
    allowed = {}
    for t, (scope, cuts, full) in tables.items():
        allowed[t] = full
        for bit in cuts:
            owners[bit.bit_length() - 1].append(t)

    def visit(A, x, y, todo):
        while todo:
            b = todo & -todo
            todo ^= b
            for t in owners[b.bit_length() - 1]:
                scope, cuts, _ = tables[t]
                z = A[t] & (cuts[b] if x & b else ~cuts[b])
                if not z:
                    return
                if z == A[t]:
                    continue
                A[t] = z
                rest = scope & ~(x | y)
                while rest:
                    c = rest & -rest
                    rest -= c
                    u = z & cuts[c]
                    if u == z:
                        x |= c
                        todo |= c
                    if u == 0:
                        y |= c
                        todo |= c
        if x.bit_count() > 124:
            return
        rest = ((1 << 130) - 1) ^ (x | y)
        if not rest:
            yield x
            return
        b = rest & -rest
        yield from visit(A.copy(), x | b, y, b)
        yield from visit(A, x, y | b, b)

    yield from visit(allowed, needed, forbidden, needed | forbidden)


def shifts(data):
    P, L, paid, V, _old, proof = data
    seen = set()
    for i, (k, *q) in enumerate(paid):
        if not i:
            continue
        for t in sorted(range(1, 17), key=lambda d: abs(k - d)):
            changes = tuple(
                j for j in range(min(t, k), max(t, k)) if set(P[2][j][1:]) & set(q[1:])
            )
            if not changes or (i, changes) in seen:
                continue
            seen.add((i, changes))
            altered = paid[:]
            altered[i] = [t, *q]
            # After this one date change retain the original subsequence.
            # All reversals in (old index, new date) must use a dropped row.
            forbidden = sum(
                1 << j for j, (d, *_) in enumerate(paid) if (j - i) * (d - t) < 0
            )
            if forbidden & 1:
                continue
            # A step at terminal date sixteen can only repay. Append a dummy
            # fixed event with no participating terms to close the table.
            matrix = (*P[:2], [*P[2], []])
            new = local(matrix, L, altered, V, set(q[1:]), proof)
            yield (
                i,
                t,
                changes,
                forbidden,
                compact({s: row for s, row in new.items() if s > 0}),
            )


def run():
    data = inputs()
    P, L, paid, V, old, proof = data
    baseline = compact(local(*data))
    check = checker((P, L, [[AnyDate(), *q] for k, *q in paid], V, old, proof))
    variants = [(0, 1, (), 0, {}), *shifts(data)]
    stats = [[i, t, c, y, 0, 0, 0, 0] for i, t, c, y, _ in variants]
    hits = []
    for a, b in contacts(L, old):
        omitted = set(L[a] + L[b])
        R = {k: v for k, v in baseline.items() if k not in omitted}
        seen = set()
        for row, (i, t, c, y, updates) in zip(stats, variants):
            localrows = R | {k: v for k, v in updates.items() if k not in omitted}
            for w in candidates(localrows, 1 | (1 << i), y):
                row[4] += 1
                if w in seen:
                    continue
                seen.add(w)
                row[5] += 1
                n, v, ok = check(a, b, w, True)
                row[6] += n
                row[7] = max(row[7], v)
                if ok:
                    hits.append([a, b, i, t, w])
    print(
        len(stats),
        stats[0],
        list(map(sum, zip(*(r[4:7] for r in stats)))),
        len(hits),
        flush=True,
    )
    return {"variants": stats, "viable": hits}


if __name__ == "__main__":
    emit(run)

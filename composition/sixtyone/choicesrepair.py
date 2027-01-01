"""One linked overlap anywhere in the 130-action physical program."""

import json
from collections import Counter, defaultdict
from itertools import combinations

from composition.fiftyseven import outwalk as o
from composition.sixty.choicesstock import invert

from ..sixty.choicesbase import emit

s = o.s


def inputs():
    P, _, S, V = o.params()
    labels = [None, *sorted(V), *(q for w in o.fringe(S).values() for q in w)]
    paid = json.loads((o.pen.HERE / "_paid538.json").read_text())
    ids = {v: j for j, v in enumerate(labels)}
    V = [ids[v[2:]] for v in map(s.normalize, paid)]
    old = {t for v in labels[1:311] for t in v}
    proof = s.history(*P, paid)
    return P, labels, paid, V, old, proof


def local(P, labels, paid, V, old, proof):
    I, _, T = P
    used = defaultdict(list)
    for i, k in enumerate(V):
        used[k].append(i)
    clauses = {}
    for t in old:
        ops = []
        for j in range(len(T)):
            for i, (l, *a) in enumerate(paid):
                if l == j and t in a[1:]:
                    ops.append((i, a))
            if t in T[j][1:]:
                ops.append((-1, T[j]))
        states = [(t in I, 0, 0)]
        scope = 0
        for i, q in ops:
            take, _ = s.sides(q)
            rest = []
            if i >= 0:
                rest = states.copy()
                scope |= 1 << i
            for live, debt, w in states:
                if live != (t in take):
                    continue
                nd = debt
                if i >= 0:
                    if q[0] == 1 and t == q[1]:
                        if not nd:
                            continue
                        nd -= 1
                    if q[0] == 2:
                        if t in take and nd:
                            continue
                        if t == q[-1]:
                            nd += 1
                rest.append((not live, nd, w | (0 if i < 0 else 1 << i)))
            states = rest
        if scope:
            clauses[t] = [
                scope,
                [
                    w
                    for live, debt, w in states
                    if live == (t in proof["terminal"]) and not debt
                ],
            ]
    for k, J in used.items():
        scope = sum(1 << j for j in J)
        clauses[-k] = [
            scope,
            [
                sum(1 << j for j in a)
                for l in range(0, len(J) + 1, 2)
                for a in combinations(J, l)
                if sum(1 if paid[j][1] == 2 else -1 for j in a) == 0
            ],
        ]
    return clauses


def compact(clauses):
    rows = {}
    for t, (scope, good) in clauses.items():
        cuts = {}
        for j in range(scope.bit_length()):
            if scope >> j & 1:
                cuts[1 << j] = sum(1 << l for l, v in enumerate(good) if v >> j & 1)
        rows[t] = (scope, cuts, (1 << len(good)) - 1)
    return rows


def propagation(rows, omitted):
    constraints = {i: [] for i in range(130)}
    allowed = {}
    for t, (scope, cuts, m) in rows.items():
        if t in omitted:
            continue
        allowed[t] = m
        for bit in cuts:
            constraints[bit.bit_length() - 1].append(t)

    def force(allowed, w, z, todo):
        while todo:
            b = todo & -todo
            todo ^= b
            for t in constraints[b.bit_length() - 1]:
                scope, cuts, _ = rows[t]
                prev = allowed[t]
                good = prev & (cuts[b] if w & b else ~cuts[b])
                if not good:
                    return None
                if good == prev:
                    continue
                allowed[t] = good
                free = scope & ~(w | z)
                while free:
                    x = free & -free
                    free ^= x
                    a = cuts[x] & good
                    if a == good:
                        w |= x
                        todo |= x
                    if not a:
                        z |= x
                        todo |= x
        return allowed, w, z

    root = force(allowed, 1, 0, 1)

    def visit(node):
        if not node:
            return
        m, w, z = node
        if w.bit_count() > 124:
            return
        unassigned = ((1 << 130) - 1) ^ (w | z)
        if not unassigned:
            yield w
            return
        bit = unassigned & -unassigned
        yield from visit(force(m.copy(), w | bit, z, bit))
        yield from visit(force(m.copy(), w, z | bit, bit))

    return root[1].bit_count(), visit(root)


def pairs(labels, old):
    for i, j in combinations(range(311, 631), 2):
        common = set(labels[i]) & set(labels[j]) - old
        if common:
            yield i, j


def contacts(L, old):
    for i, j in pairs(L, old):
        e, f = L[i], L[j]
        (r,) = set(e) & set(f) - old
        if (e[2] == r) == (f[2] == r):
            yield i, j


def checker(data):
    (I, protected, T), L, paid, _V, _old, proof = data
    terms = sorted(
        {*I, *protected, *(t for v in L[1:] for t in v), *(t for r in T for t in r[1:])}
    )
    bit = {t: 1 << i for i, t in enumerate(terms)}
    aliases = Counter()
    for t in terms:
        aliases[s.column(t)] |= bit[t]

    def op(r):
        x, y = s.sides(r)
        a = sum(bit[t] for t in x)
        return a, sum(bit[t] for t in y), sum(aliases[s.column(t)] for t in y) & ~a

    holes = [op(r) for r in T]

    def action(q):
        n, a, _b, c = q
        return *op(q), n, bit[c if n == 2 else a]

    installed = [action(v[1:]) for v in paid]
    start = (1, sum(bit[t] for t in I))
    goal = (16, sum(bit[t] for t in proof["terminal"]))

    def wait(k, h):
        while k < 16:
            a, b, conflict = holes[k]
            if h & a != a or conflict & h:
                break
            h ^= a | b
            k += 1
        return k, h

    assert wait(0, start[1]) == (1, sum(bit[t] for t in proof["slots"][0][1]))
    start = (1, sum(bit[t] for t in proof["slots"][0][1]))

    def test(i, j, w, swaps=False):
        from collections import deque

        ext = []
        for t in (i, j):
            x, y, z = L[t]
            assert x not in protected and y not in protected
            ext.append([action([2, x, y, z]), action([1, z, x, y])])
        seq = [k for k in range(130) if w >> k & 1]
        assert seq[0] == 0
        cap = 128 - len(seq)
        todo = deque([(0, 0, *start, (), 0, 0, False)])
        seen = set()
        depth = 0
        while todo:
            d, p, k, h, owe, l, r, pending = todo.popleft()
            key = p, k, h, owe, l, r, pending
            if key in seen:
                continue
            seen.add(key)
            depth = max(depth, p)
            if p == len(seq) and (k, h) == goal and not owe and l == r == 0:
                return len(seen), depth, True
            assert len(seen) < 150000
            wants = holes[k][0] if k < 16 else 0
            due = 0
            for y in owe:
                due |= y

            def step(
                op,
                move,
                dl,
                dr,
                p=p,
                d=d,
                k=k,
                h=h,
                owe=owe,
                due=due,
                wants=wants,
                l=l,
                r=r,
                pending=pending,
            ):
                take, give, conflict, n, result = op
                if h & take != take or h & conflict:
                    return
                if n == 2:
                    if take & (due | wants) or k >= 16 or (p and h & wants == wants):
                        return
                    debt = tuple(sorted((*owe, result)))
                else:
                    if not due & result:
                        return
                    at = owe.index(result)
                    debt = owe[:at] + owe[at + 1 :]
                v, z = wait(k, h ^ take ^ give)
                if move:
                    todo.appendleft(
                        (
                            d,
                            p + (0 if move == 2 else 1 + pending),
                            v,
                            z,
                            debt,
                            l,
                            r,
                            move == 2,
                        )
                    )
                else:
                    todo.append((d + 1, p, v, z, debt, l + dl, r + dr, pending))

            if p < len(seq) and paid[seq[p]][0] == k:
                step(installed[seq[p]], 1, 0, 0)
                if (
                    swaps
                    and p
                    and not pending
                    and p + 1 < len(seq)
                    and paid[seq[p + 1]][0] == k
                ):
                    a, b, *_ = installed[seq[p]]
                    u, v, *_ = installed[seq[p + 1]]
                    if not (a | b) & (u | v):
                        step(installed[seq[p + 1]], 2, 0, 0)
            if p and d < cap:
                for t, (dl, dr) in enumerate(((1, 0), (0, 1))):
                    for b, q in enumerate([1, -1]):
                        f, g = dl * q, dr * q
                        if d + 1 + abs(l + f) + abs(r + g) <= cap:
                            step(ext[t][b], 0, f, g)
        return len(seen), depth, False

    return test


def run():
    data = inputs()
    P, L, paid, _V, old, proof = data
    rev = invert(P, paid, proof)
    clauses = compact(local(*data))
    assert propagation(clauses, set())[0] == 130
    check = checker(data)
    rows = []
    tally = Counter()
    upper = []
    for i, j in contacts(L, old):
        U = set(L[i] + L[j])
        fixed, possible = propagation(clauses, U)
        c = 0
        peaks = 0
        states = 0
        free = 0
        if fixed <= 124:
            for w in possible:
                c += 1
                n, v, ok = check(i, j, w)
                if ok:
                    upper.append([i, j, w])
                extra, _h, yes = check(i, j, w, True)
                assert not yes
                free += extra
                peaks = max(peaks, v)
                states += n
        tally[c > 0] += 1
        rows.append([i, j, fixed, c, states, peaks, free])
    return {
        "reverse": rev,
        "contacts": rows,
        "counts": sorted(tally.items()),
        "viable": upper,
    }


if __name__ == "__main__":
    emit(run)

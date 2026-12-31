"""Price antipodes after allocating singleton inventories to seams."""

from functools import cache
from itertools import accumulate, chain, permutations, product

from ..fiftyfive.halfprice import EXPLICIT
from ..fiftyfour.rulers import verify


def count(N, core, starts):
    held = {
        s + x
        for s, W in zip(starts, core, strict=True)
        for x in accumulate(W, initial=0)
    }
    return sum(u + N // 2 in held for u in held), held


def minimum(N, core, bags):
    assert N % 2 == 0 and len(core) == len(bags)
    h = N // 2
    starts = []
    intervals = []
    t = 0
    for W, B in zip(core, bags, strict=True):
        starts.append(t)
        t += sum(W) + 1
        e = t + sum(B) + len(B)
        intervals.append(range(t, e))
        t = e
    assert t <= N
    price, held = count(N, core, starts)

    def opposite(a):
        return {(u + h) % N for u in a}

    mates = {}
    for i, X in enumerate(intervals):
        Y = opposite(X)
        for j in range(i):
            if Y.intersection(intervals[j]):
                assert i not in mates and j not in mates
                mates[i], mates[j] = j, i
        assert not Y.intersection(X)

    def cost(i, w):
        t = intervals[i].start
        A = set()
        for b in w:
            A.update((t, t + b))
            t += b + 1
        return opposite(A)

    def finish(i, additional=()):
        marks = opposite(held) | set(additional)

        @cache
        def extend(S):
            if not S:
                return 0, ()
            t = intervals[i].stop - sum(S) - len(S)

            def ans(j, b):
                a, w = extend(S[:j] + S[j + 1 :])
                return a + int(t in marks) + int(t + b in marks), (b,) + w

            return min(ans(j, b) for j, b in enumerate(S))

        return extend(tuple(bags[i]))

    chosen = {}
    for i in range(len(bags)):
        if i in chosen:
            continue
        if i not in mates:
            extra, chosen[i] = finish(i)
        else:
            a, b = sorted((i, mates[i]), key=lambda j: len(bags[j]))

            def extend(w, a=a, b=b):
                Z = cost(a, w)
                d, t = finish(b, Z)
                return d + len(Z & held), w, t

            extra, chosen[a], chosen[b] = min(map(extend, permutations(bags[a])))
        price += extra
    order = []
    for i, x in enumerate(core):
        order.append(x)
        order.extend([[u] for u in chosen[i]])
    starts = list(accumulate([sum(w) + 1 for w in order], initial=0))
    assert count(N, order, starts[:-1])[0] == price
    return price, order, len(mates) // 2


def controls():
    core = EXPLICIT[32]
    singles = [i for i in range(1, 33) if i not in set(chain.from_iterable(core))]
    D = []
    for order in permutations(core):
        a, b, h = minimum(572, order, [[], [], [], singles])
        if not any(z[0] == bool(a <= 1) for z in D):
            test = verify(32, 572, b)
            D.append([bool(a <= 1), a, b, test])
    # Deliberately reproduce the two internal antipodes that the earlier
    # contiguous-tail control found, even if reversing a long path is needed.
    for signs in product((1, -1), repeat=4):
        if len(D) > 1:
            break
        for items in permutations(core):
            order = [x[::k] for x, k in zip(items, signs, strict=True)]
            a, b, h = minimum(572, order, [[], [], [], singles])
            if a > 1:
                D.append([False, a, b, verify(32, 572, b)])
                break
    assert len(D) == 2 and all(t == bool(v) for t, m, w, v in D)
    mixed = []
    accepted = []
    for N in (540, 572):
        for k in range(1, 7):
            bags = [singles[:k], [], singles[k:], []]
            a, b, h = minimum(N, core, bags)

            def literal(u, v, N=N):
                order = [
                    core[0],
                    *[[x] for x in u],
                    *core[1:3],
                    *[[x] for x in v],
                    core[3],
                ]
                starts = list(accumulate([sum(w) + 1 for w in order], initial=0))
                return count(N, order, starts[:-1])[0]

            m = min(
                literal(u, v)
                for u, v in product(permutations(bags[0]), permutations(bags[2]))
            )
            assert m == a
            mixed.append([N, k, a, h])
            if N == 572 and not a and not accepted:
                v = verify(32, 572, b)
                assert v
                accepted.append(v)
    return {
        "extremes": D,
        "split": mixed,
        "witness": accepted,
        "core": critical(572, core),
    }


def critical(N, core):
    """Fixed antipodes and compulsory contacts with neighboring endpoints."""
    internal = exposed = 0
    h = N // 2
    for path in core:
        a = set(accumulate(path, initial=0))
        internal += sum(u + h in a for u in a)
        exposed += int(h - 1 in a) + int(max(a) - h + 1 in a)
    return internal, exposed

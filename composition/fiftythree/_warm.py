"""Observe each read and certify all four answer sets against original game 14."""

from collections import Counter
from functools import cache

from ..thirtythree.marks import renew


def options(x, warm, cert, due, reset, d, bit, keep, fee):
    need = int(bool(x & bit)) + 2 * int(bool(x & (bit >> 1)))
    omit = int(due == d and not need & 2)
    release = int(need > 0 and keep == 0)
    extra = (keep & ~(warm | need)).bit_count()
    marked = ((need | keep) & warm & ~cert) if reset else 0
    units = release + omit + extra
    height = (
        x.bit_count()
        + bool(keep | need)
        + ((need | keep) & ~warm).bit_count()
        + marked.bit_count()
        + units * fee
    )
    return (
        height,
        marked,
        units,
        release + 2 * omit + 4 * int(bool(extra)),
        renew(cert, warm, keep, reset, 2),
        max(0, due - int(bool(need & 2) or omit)),
    )


def scan(game, seq, fee=0):
    states, bit, _ = game[0]
    it = iter(seq)
    tree = {}
    marks = []
    changed = []

    def visit(s, path, stage, depth, used, warm, cert, due):
        a = next(it)
        done = any(s & ~v == 0 for v in game[stage][2])
        if stage == 2 and (done or any(s & ~v == 0 for v in game[3][2])):
            assert a == -2
            return max(
                visit(s, path + (-1 - k,), k, depth, used, warm, cert, due)
                for k in range(2)
            )
        if stage < 2 and done:
            assert a == 0
            return 0
        assert depth > 0 and a > 0
        x, k = divmod(a, 4)
        live = 0
        p = states[(s & -s).bit_length() - 1]
        groups = Counter()
        for i, z in enumerate(states):
            if s >> i & 1:
                groups[(x & z).bit_count()] |= 1 << i
                live |= p ^ z
        assert len(groups) >= 2 and not x & ~(live | (bit >> 1))
        reset = bool(used & x)
        assert not reset or depth <= 2
        h, q, u, t, c, r = options(x, warm, cert, due, reset, depth, bit, k, fee)
        tree[path] = [depth, used, x, reset, k]
        if q:
            marks.append((path, q))
        if u:
            changed.append((path, x, warm, k, t, u))
        return h + max(
            visit(
                groups[v],
                path + (v,),
                stage,
                depth - 1,
                x if reset else used | x,
                k,
                c,
                r,
            )
            for v in sorted(groups)
        )

    z = visit((1 << len(states)) - 1, (), 2, 4, 0, 1, 0, 3)
    assert next(it, None) is None
    return (
        z,
        sum(q.bit_count() for p, q in marks),
        sum(r[-1] for r in changed),
        marks,
        changed,
    ), tree


def reroute(game, seq, mode, fee):
    # Every old read, every possible retention. Preserve every answer branch.
    _, T = scan(game, seq)
    bit = game[0][1]
    children = {t: [] for t in T}
    for t in T:
        if t:
            p = max((q for q in T if t[: len(q)] == q and t != q), key=len)
            children[p].append(t)

    @cache
    def best(t, warm, cert, due, cap):
        d, _used, x, reset, _base = T[t]
        ways = {}
        for k in range(4):
            h, q, u, f, c, r = options(x, warm, cert, due, reset, d, bit, k, fee)
            if f & ~mode or h > cap:
                continue
            entries = {(q.bit_count(), u): (1, (), (t,) if u else ())}
            for p in children[t]:
                side = best(p, k, c, r, cap - h)
                crossed = {}
                for (a, i), (n, z, L) in entries.items():
                    for (b, j), (m, y, R) in side.items():
                        key = (a + b, i + j)
                        if key[0] > 6:
                            continue
                        count, proof, path = crossed.get(key, (0, z + y, L + R))
                        crossed[key] = count + n * m, proof, path
                entries = crossed
            for key, (n, z, L) in entries.items():
                opt = ((t, k),) + z
                m, proof, path = ways.get(key, (0, opt, L))
                ways[key] = m + n, proof, path
        return ways

    W = best((), 1, 0, 3, 18)
    proof = []
    for q in range(7):
        a = min((v for v in W if v[0] <= q), key=lambda v: (v[1], v[0]), default=None)
        if not a:
            proof.append(None)
            continue
        n, z, _L = W[a]
        K = dict(z)
        assert set(K) == set(T)
        it = iter(T)
        w = [x if x <= 0 else (x & ~3) + K[next(it)] for x in seq]
        audit, _tree = scan(game, w, fee)
        assert tuple(audit[1:3]) == a and audit[0] <= 18
        proof.append([a, n, audit, w])
    return [[a, b, n] for (a, b), (n, _, _) in sorted(W.items())], proof

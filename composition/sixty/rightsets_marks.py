"""Variable-root fifth-count experiment on the actual 162 histories."""

from collections import Counter
from functools import cache
from itertools import product

from ..fiftyseven.rightsets_marks import branch, cash, instance, options
from .rightsets_common import emit


class Game:
    def __init__(self):
        s, b, d, _ = instance(1)
        self.s, self.b, self.d = s, b, d
        self.top = (1 << len(s)) - 1
        g = self.top
        for z, r in ((516, 1), (129, 0), (768, 1), (556, 1)):
            g = branch(s, g, z, b)[1][r]
        self.V = g
        assert g.bit_count() == 7 and len(s) == 162 and b == 512
        self.masks = tuple(sorted(range(1, 1024), key=int.bit_count))
        self.tries = 0
        for name in ("live", "bins", "disclosed", "finished", "flags", "quick"):
            setattr(self, name, cache(getattr(self, name)))

    def live(self, g):
        t = self.s[(g & -g).bit_length() - 1]
        a = 256
        while g:
            a |= t ^ self.s[(g & -g).bit_length() - 1]
            g &= g - 1
        return a

    def bins(self, z):
        L = [0] * 6
        for i, v in enumerate(self.s):
            L[(v & z).bit_count()] |= 1 << i
        return tuple(v for v in L if v)

    def fork(self, g, z):
        if z & ~self.live(g):
            return ()
        L = tuple(a & g for a in self.bins(z) if a & g)
        return L if len(L) > 1 else ()

    def disclosed(self, g):
        return self.d(g, 2) or self.d(g, 3)

    def finished(self, g):
        return self.disclosed(g) and self.d(g, 0) and self.d(g, 1)

    def goal(self, g, y):
        return (
            g.bit_count() == 7
            and not self.disclosed(g)
            and bool(L := self.fork(g, y))
            and all(self.finished(t) for t in L)
        )

    def flags(self, F, R):
        D = {(1, 0, 3, 0): (0, 0, ())}
        for j, (f, t) in enumerate(zip(F, R, strict=True)):
            E = {}
            for (w, c, d, m), (h, e, P) in D.items():
                for a in range(4):
                    p, q, u, _, nc, nd = options(f, w, c, d, t, 5 - j, self.b, a, 0)
                    Q = m + q.bit_count()
                    if Q > 1:
                        continue
                    k = (a, nc, nd, Q)
                    v = (h + p, u + e, P + (a,))
                    E[k] = min(E.get(k, v), v)
            D = E
        out = {}
        for (_, _, _, m), val in D.items():
            for j in range(m, 2):
                out[j] = min(out.get(j, (100,)), val)
        return out

    def named(self):
        legal = {x: r for x in self.masks for r in self.bins(x) if r & self.V == self.V}
        assert len(legal) == 31
        summary = Counter()
        count = Counter()
        best = {}
        moved = {}
        routes = []

        def rec(G, H, R, U, V):
            if len(H) == 4:
                if G != self.V:
                    return
                routes.append(H)
                for y in (596, 636):
                    F = H + (y,)
                    A = R + (bool(y & U),)
                    costs = self.flags(tuple(x & 768 for x in F), A)
                    free = sum((x & 255).bit_count() for x in F)

                    def gains(j, F=F, A=A):
                        return [(0, 0)] + [
                            (r + 1, F[j].bit_count() - (x ^ F[j]).bit_count())
                            for r, x in enumerate(H[:j])
                            if A[j]
                            and A[j - 1]
                            and cash(F[j], x, self.live(V[j]), self.b)
                        ]

                    for (u, p), (v, q) in product(gains(3), gains(4)):
                        if u and v and v not in (u, 4):
                            continue
                        for m, (h, e, K) in costs.items():
                            for w in range(len({u, v} - {0}), 3):
                                key = (y, m, w)
                                val = (h + free - p - q, e, H, K, u, v)
                                if key not in best or best[key] > val:
                                    best[key] = val
                                if H[0] != 516 and (
                                    key not in moved or val < moved[key]
                                ):
                                    moved[key] = val
                                count[key, val[:2]] += 1
                                summary[key, H[0]] = min(
                                    summary.get((key, H[0]), 100), val[0]
                                )
                return
            for z, t in legal.items():
                if len(H) == 1 and z & U or z & ~self.live(G):
                    continue
                g = G & t
                if g == G or self.disclosed(g):
                    continue
                rec(g, H + (z,), R + (bool(z & U),), z if z & U else z | U, V + (g,))

        rec(self.top, (), (), 0, (self.top,))
        return {
            "paths": len(routes),
            "live": sorted(legal),
            "budget": [[k, v, count[k, v[:2]]] for k, v in sorted(best.items())],
            "roots": sorted(summary.items()),
            "moved": sorted(moved.items()),
        }

    def fresh(self, y):
        # Drop all order and legality constraints except the terminal one.
        # The four distinct physical masks must still partition the original
        # population down to the requested seven. None can expose a live
        # singleton of the final read.
        masks = [x for x in self.masks if x.bit_count() > 1 or not x & y]
        hits = []

        def walk(cost, H, start, P):
            if len(H) == 4:
                for g in P:
                    if self.goal(g, y):
                        hits.append([cost, H, g])
                return
            for i in range(start, len(masks)):
                x = masks[i]
                if cost + (4 - len(H)) * x.bit_count() > 6:
                    break
                L = [
                    g & t
                    for g in P
                    for t in self.bins(x)
                    if (g & t).bit_count() >= 7 and not y & ~self.live(g & t)
                ]
                if L:
                    walk(cost + x.bit_count(), H + (x,), i + 1, L)

        walk(0, (), 0, [self.top])
        # The only extra case at 636 is seven ordinary positions.
        if y == 636:

            def check(start, H, cost, P):
                if len(H) == 4:
                    assert not any(self.goal(g, y) for g in P)
                    return
                for i in range(start, len(masks)):
                    x = masks[i]
                    if cost + (4 - len(H)) * x.bit_count() > 7:
                        break
                    if x & 768:
                        continue
                    G = [
                        g & t
                        for g in P
                        for t in self.bins(x)
                        if (g & t).bit_count() >= 7 and not y & ~self.live(g & t)
                    ]
                    if G:
                        check(i + 1, H + (x,), cost + x.bit_count(), G)

            check(0, (), 0, [self.top])
        return hits

    def terminal(self, g, i):
        return self.finished(g) if i == 2 else self.d(g, i)

    def quick(self, g, i, d, used, w, c, due, room):
        if i == 2 and self.disclosed(g):
            L = [self.quick(g, t, d, used, w, c, due, room) for t in (0, 1)]
            if None in L:
                return None
            return [-2, *L]
        if i < 2 and self.d(g, i):
            return [0]
        if not d or room <= 0:
            return None
        self.tries += 1
        if self.tries > 2500:
            raise ValueError("side budget")
        choices = []
        for z in self.masks:
            if z.bit_count() > room:
                break
            r = bool(z & used)
            if r and d >= 4:
                continue
            if z & ~self.live(g):
                continue
            p, m, e, _, nc, nd = options(z, w, c, due, r, d, self.b, 0, 0)
            if p > room or m:
                continue
            L = self.fork(g, z)
            if not L:
                continue
            left = [x.bit_count() for x in L if not self.terminal(x, i)]
            if not left:
                return [
                    z,
                    0,
                    *[
                        self.quick(
                            t, i, d - 1, z if r else used | z, 0, nc, nd, room - p
                        )
                        for t in L
                    ],
                ]
            if d == 1 or room <= p:
                continue
            choices.append((max(left) + p * 3, sum(left), p, e, z, L, nc, nd))
        for _, _, p, _, z, L, nc, nd in sorted(choices)[:12]:
            T = [z, 0]
            for t in L:
                item = self.quick(
                    t, i, d - 1, z if used & z else used | z, 0, nc, nd, room - p
                )
                if item is None:
                    break
                T.append(item)
            else:
                return T
        return None

    def sew(self, G, F, K, H, slots):
        # A stored count is written after its own selected answer, before
        # the next answer. No sibling depends on this right.
        def visit(t, g, used, w, c, due, room):
            if t == 5:
                assert g == G
                return self.quick(g, 2, 0, used, w, c, due, room)
            if self.disclosed(g):
                return
            x, k = F[t], K[t]
            r = bool(used & x)
            z, _m, _e, _, nc, nd = options(x, w, c, due, r, 5 - t, self.b, k, 0)
            if t >= 3 and slots[t - 3]:
                y = F[slots[t - 3] - 1]
                z -= x.bit_count() - (x ^ y).bit_count()
            U = x if r else used | x
            choices = self.fork(g, x)
            if not choices or z > room:
                return
            T = [x, k]
            for p in choices:
                if t < 4 and p & G == G:
                    v = visit(t + 1, p, U, k, nc, nd, room - z)
                else:
                    v = self.quick(p, 2, 4 - t, U, k, nc, nd, room - z)
                if v is None:
                    return
                T.append(v)
            return T

        return visit(0, self.top, 0, 1, 0, 3, H)

    def refine(self, G, slots, H, root):
        # Hold the entire decision tree and ordinals fixed. On siblings the
        # retained flags remain free. Minimize their total edits, both games.
        nodes = {}

        def tag(T):
            nodes[id(T)] = T
            for v in T[1:] if T[0] == -2 else T[2:]:
                tag(v)

        tag(root)

        @cache
        def rec(g, i, d, used, w, c, due, room, pointer, on):
            T = nodes[pointer]
            if T[0] == 0:
                return 0, T
            if T[0] == -2:
                X = [
                    rec(g, k, d, used, w, c, due, room, id(v), False)
                    for k, v in enumerate(T[1:])
                ]
                if None not in X:
                    return X[0][0] + X[1][0], [-2, X[0][1], X[1][1]]
                return
            z, a, *children = T
            r = bool(z & used)
            L = self.fork(g, z)
            best = None
            for k in [a] if on else range(4):
                p, m, e, _, nc, nd = options(z, w, c, due, r, d, self.b, k, 0)
                if m and not on:
                    continue
                if on and d <= 2 and slots[2 - d]:
                    x = F[slots[2 - d] - 1]
                    p -= z.bit_count() - (x ^ z).bit_count()
                if p > room:
                    continue
                R = [z, k]
                for h, v in zip(L, children, strict=True):
                    q = rec(
                        h,
                        i,
                        d - 1,
                        z if r else used | z,
                        k,
                        nc,
                        nd,
                        room - p,
                        id(v),
                        on and d > 1 and h & G == G,
                    )
                    if q is None:
                        break
                    e += q[0]
                    R.append(q[1])
                else:
                    if best is None or e < best[0]:
                        best = e, R
            return best

        F = []
        g = self.top
        T = root
        for t in range(5):
            F.append(T[0])
            if t == 4:
                break
            g, T = next(
                (v, h)
                for v, h in zip(self.fork(g, T[0]), T[2:], strict=True)
                if v & G == G
            )
        return rec(self.top, 2, 5, 0, 1, 0, 3, H, id(root), True)

    def inspect(self, G, F, slots, root):
        out = Counter()
        designated = []
        rows = []

        def rec(g, i, P, R, used, w, c, due, reg, H, T, on):
            if i == 2 and self.disclosed(g):
                assert T[0] == -2
                for k, v in enumerate(T[1:]):
                    rec(g, k, P, R, used, w, c, due, reg, H, v, on)
                return
            if i < 2 and self.d(g, i):
                assert T == [0]
                out["peak"] = max(out["peak"], H)
                out["leaves"] += 1
                return
            z, k, *arms = T
            j = len(P) + 1
            r = bool(z & used)
            assert j <= 5 and (j > 2 or not r)
            L, Q = branch(self.s, g, z, self.b)
            h, m, e, kind, nc, nd = options(z, w, c, due, r, 6 - j, self.b, k, 0)
            out["marks"] += m.bit_count()
            out["edits"] += e
            out["release"] += kind & 1
            out["waive"] += (kind >> 1) & 1
            out["reads"] += 1
            read = 0
            if on:
                assert z == F[j - 1]
                if j >= 4 and slots[j - 4]:
                    read = slots[j - 4]
                    a = P[read - 1]
                    assert reg == read and r and R[-1] and cash(z, a, L, self.b)
                    _, D = branch(self.s, g, z ^ a, self.b)
                    assert D == (Q if z > a else Q[::-1])
                    h -= z.bit_count() - (a ^ z).bit_count()
                if j == 5:
                    assert g == G and all(self.finished(t) for t in Q)
                designated.append([z, k, H + h, m, e, read])
            reached = False
            for t, arm in zip(Q, arms, strict=True):
                target = on and j < 5 and t & G == G
                reached |= target
                new = j if target and j in slots else reg
                out["writes"] += int(new != reg)
                rec(
                    t,
                    i,
                    (*P, z),
                    (*R, r),
                    z if r else used | z,
                    k,
                    nc,
                    nd,
                    new,
                    H + h,
                    arm,
                    target,
                )
            if on and j < 5:
                assert reached
            rows.append([j, g, i, z, k, H + h, reg, read])

        rec(self.top, 2, (), (), 0, 1, 0, 3, 0, 0, root, True)
        assert len(designated) == 5 and out["writes"] == len(set(slots) - {0})
        return {
            "bill": dict(out),
            "route": designated,
            "arrival": G,
            "tree": root,
            "writes": slots,
        }


def run():
    m = Game()
    summaries = m.named()
    W = []
    fresh = {}

    def submit(z, K, U, G, H):
        tree = m.sew(G, z, K, H, U)
        if not tree:
            print("failed", z, K, U, H, m.tries, flush=True)
            return False
        raw = m.inspect(G, z, U, tree)["bill"]
        e, edited = m.refine(G, U, H, tree)
        result = m.inspect(G, z, U, edited)
        assert (
            e == result["bill"]["edits"] <= raw["edits"] and result["bill"]["peak"] <= H
        )
        result["before"] = raw["edits"]
        W.append(result)
        print(z, K, U, H, result["bill"], m.tries, flush=True)
        return True

    targets = {
        596: ((530, 1, 32, 128), 3894233185734267760964275684772864),
        636: ((530, 1, 128, 6), 1070435769529469910793714484581814819673341952),
    }
    for y, (H, q) in targets.items():
        fresh[str(y)] = m.fresh(y)
        print(
            y, "moved", [(k, v) for k, v in summaries["moved"] if k[0] == y], flush=True
        )
        assert m.goal(q, y)
        for z, K, U, G, cap in [
            (H + (y,), (0, 0, 0, 0, 1), (0, 0), q, 13 if y == 596 else 16),
            (
                (516, 129, 40, 768, y),
                (1, 0, 0, 0, 1),
                (0, 1),
                m.V,
                16 if y == 596 else 18,
            ),
            (
                (516, 129, 40, 768, y),
                (1, 0, 0, 0, 1),
                (0, 0),
                m.V,
                18 if y == 596 else 20,
            ),
        ]:
            submit(z, K, U, G, cap)
        for (u, mk, b), (h, _, R, K, t, r) in summaries["moved"]:
            if u == y and (mk, b) in [(0, 1), (0, 0)]:
                submit(R + (y,), K, (t, r), m.V, h)
    submit((516, 129, 768, 556, 636), (1, 0, 1, 1, 1), (1, 4), m.V, 17)
    return {"seven": m.V, "lower": summaries, "fresh": fresh, "examples": W}


if __name__ == "__main__":
    emit(run)

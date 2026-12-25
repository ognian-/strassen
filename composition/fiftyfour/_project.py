"""Exact terminal cache for the binary U32 price screening algorithm."""

from collections import Counter


def project(p, ones, common, variation):
    """Exclusive nibbles equivalent to p for testing disagreement."""
    missing = 3 * ones ^ p
    x = ((missing & ones) << 1) | ((missing & (2 * ones)) >> 1)
    return (x & common).bit_count(), x & variation


def masks(ones, values):
    common = 3 * ones
    union = 0
    for y, _ in values:
        k = 3 * ones ^ y
        common &= k
        union |= k
    return common, union ^ common


def rule(adaptive, stats):
    from u29_region import pair
    from u30_suffix import Node
    from u32_blocks import Screened
    from u32_center import add, orient

    class Projected(Screened):
        def debit(self, name, n=1):
            self.pay("checks", n)
            stats[name] += n

        def front(self, last, rest, splits, cap):
            """Recreate U32's size groups including its two safe lower tests."""
            join = self.r.f.join
            low = last[0][0]
            store = {}
            for a, b in splits:
                left, right = self.groups(a), self.groups(b)
                for f, l, xs in left:
                    for g, h, ys in right:
                        if f + g + low > cap:
                            break
                        self.pay("front", 1)
                        p, d = join(l, h)
                        for q, w, _ in last:
                            if f + g + d + q > cap:
                                break
                            self.pay("floor", 1)
                            if f + g + d + q + join(p, w)[1] > cap:
                                continue
                            if len(xs) == len(ys) == 1:
                                add(store, rest, p, f + g + d, xs[0][1], ys[0][1])
                            else:
                                for x, u in xs:
                                    for y, v in ys:
                                        self.pay("front", 1)
                                        m, cost = join(x, y)
                                        if f + g + cost + low <= cap:
                                            add(store, rest, m, f + g + cost, u, v)
                            break
            return sorted(store.items(), key=lambda z: z[1].cost)

        def evaluate(self, p, right, ones, memo, key, enable):
            if not enable:
                for y, z in right:
                    self.pay("exact", 1)
                    yield self.r.f.join(p, y)[1], z
                return
            if key not in memo:
                self.debit("read", len(right))
                memo[key] = (*masks(ones, right), {})
            common, var, table = memo[key]
            self.debit("project")
            shift, s = project(p, ones, common, var)
            self.debit("lookup")
            if s not in table:
                best = 10**9
                hits = []
                for y, z in right:
                    self.pay("exact", 1)
                    cost = (s & (3 * ones ^ y)).bit_count()
                    if cost < best:
                        hits = []
                        best = cost
                    if cost == best:
                        hits.append(z)
                self.debit("write", 1 + len(hits))
                table[s] = best, hits
            else:
                stats["hits"] += 1
                stats["saved_tests"] += len(right)
            k, support = table[s]
            for z in support:
                yield k + shift, z

        def solve_center(self):
            self.by = {}
            r = self.r
            ones = r.f.ones
            assert all(p & ~(3 * ones) == 0 for p in r.tips.values())
            cap = self.cap - r.offset
            root = Node(r.all, self.cap, 0, [])
            for c, splits in self.partitions():
                last = self.groups(c)
                if not last:
                    continue
                front = self.front(last, r.all ^ c, splits, cap)
                memo = {}
                if adaptive:
                    self.debit("size", len(last))
                enabled = {
                    q: (not adaptive or (len(v) >= 4 and len(front) >= 8))
                    for q, _, v in last
                }
                for p, l in front:
                    for q, allowed, values in last:
                        total = l.cost + q
                        if total > cap:
                            break
                        if len(values) > 1:
                            self.pay("probes", 1)
                            if total + r.f.join(p, allowed)[1] > cap:
                                continue
                        for cost, z in self.evaluate(
                            p, values, ones, memo, q, enabled[q]
                        ):
                            if total + cost < cap:
                                cap = total + cost
                                root = Node(r.all, cap + r.offset, 0, [])
                            if total + cost == cap:
                                root.edges.append((l, z))
                                root.count += l.count * z.count
                stats["peak"] = max(
                    stats["peak"],
                    sum(1 + len(v) for _, _, b in memo.values() for _, v in b.values()),
                )

            def first(x):
                return pair(*map(first, x.edges[0])) if x.edges else (x.mask,)

            self.pay("verify", self.original.size)
            assert (
                root.count
                and self.original.price(orient(first(root), self.ua)) == root.cost
            )
            return [root]

    return Projected


def attempt(r, policy, k):
    import u33_walk as w

    stat = Counter()
    prev = w.Screened
    try:
        job = policy
        if policy in ("PROJECT", "ADAPT"):
            w.Screened = rule(policy == "ADAPT", stat)
            job = "BLOCKS"
        entry, ledger, times, _, lines = w.attempt(r, job, k)
    finally:
        w.Screened = prev
    head = dict(zip(w.HEAD.split(), entry, strict=True))
    stages = [dict(zip(w.STAGE.split(), t, strict=True)) for t in ledger]
    return head, stages, times, [t[2:] for t in lines], stat

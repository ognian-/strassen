"""Intersect whole optimizer sets before revealing the price."""

from ..thirtysix.common import get
from ..thirtythree.dictionary import run as legacy


def run(times, inputs, required=3, catalogue_only=False, stock=3):
    import numpy as np

    catalogue = {}
    patterns = []
    old = get("lifts")

    def rescue(alpha, price, a, b, u, x, L, R, req, fee):
        n = len(alpha)
        indices = np.arange(1 << n)
        wt = np.bitwise_count(indices).astype("int64")
        bases = [np.array(c) + 2 * x * wt for c in (L, R, list(map(max, L, R)))]

        def transform(base, mask, bill):
            cost = base + 2 * x * bill * ((indices & mask) != mask)
            for i in range(n):
                y = cost.reshape((-1, 2, 1 << i))
                np.minimum(y[:, 0], y[:, 1], out=y[:, 0])
            return cost

        vals = [np.zeros_like(indices) for _ in range(3)]
        add = [[], [], []]
        for j, h in enumerate(alpha):
            m = req[j]
            if not m:
                m = sum(
                    1 << k
                    for k, t in enumerate(alpha)
                    if t & h and (t & ~h).bit_count() == 2
                )
                assert m
            A, B, C = [transform(base, m, fee[j])[indices | 1 << j] for base in bases]
            d = np.maximum(A, B)
            for k, c in enumerate([d, C if j % 2 == 0 else d, C]):
                if req[j]:
                    np.maximum(vals[k], c, out=vals[k])
                else:
                    add[k].append((j, m, c))
        ref = next(r for r in old if r[:1] == [price] and r[2:4] == [str(a), str(b)])
        assert [int(min(v - x * wt)) for v in vals] == [q[0] for q in ref[5:]]
        rows = []
        bothdirs = []
        for rev in [False, True]:

            def rescue_fee(j, m):
                return max(
                    min(
                        (8 - i if rev else i + 1, i)
                        for i in range(8)
                        if not (t | alpha[j]) >> i & 1
                    )
                    for k, t in enumerate(alpha)
                    if m >> k & 1
                )

            from itertools import product

            def mask(q):
                return int.from_bytes(
                    np.packbits(q, bitorder="little").tobytes(), "little"
                )

            limits = [int(ref[5 + k][0]) + x * wt for k in range(3)]
            tables = []
            for k in range(3):
                base = mask(
                    (vals[k] <= limits[k])
                    & ((indices & required) == required)
                    & (wt == stock)
                    & (((indices & 5) != 5) | catalogue_only)
                )
                extra = []
                for j, m, v in add[k]:
                    h = rescue_fee(j, m)[0] + int(k == 1 and j % 2 == 0) + int(k == 2)
                    extra.append(mask(v + 2 * x * h <= limits[k]))
                tables.append([base, extra])
            bothdirs.append(tables)
        for policy in [0, 1, 2]:
            if policy == 2:
                tables = [
                    (a & b, [x & y for x, y in zip(u, v)])
                    for (a, u), (b, v) in zip(*bothdirs)
                ]
            else:
                tables = bothdirs[policy]
            entries = []
            hist = {}
            first = {}
            for flags in sorted(
                product(range(4), repeat=6), key=lambda q: sum(map(bool, q))
            ):
                colors = set(flags) - {0}
                if len(colors) < 2:
                    continue
                both = (1 << len(indices)) - 1
                common = both
                for c in colors:
                    base, extra = tables[c - 1]
                    common &= base
                    for i, k in enumerate(flags):
                        if k == c:
                            base &= extra[i]
                    if not base:
                        break
                    both &= base
                else:
                    if both:
                        entries.append(
                            [flags, catalogue.setdefault(both, len(catalogue))]
                        )
                    key = (len(colors), sum(map(bool, flags)), bool(common), bool(both))
                    hist[key] = hist.get(key, 0) + 1
                    first.setdefault(
                        key,
                        [
                            flags,
                            common.bit_count(),
                            both.bit_count(),
                            (both & -both).bit_length() - 1,
                        ],
                    )
            patterns.append([[price, str(a), str(b), policy], entries])
            rows.append([policy, [[k, hist[k], first[k]] for k in sorted(hist)]])
        return [price, str(a), str(b), u, ref[5][0], rows]

    legacy(times, inputs, 3, [1, 3, 6], rescue)
    from collections import Counter, defaultdict
    from itertools import combinations

    if catalogue_only:
        return catalogue, patterns
    by = defaultdict(list)
    masks = list(catalogue)
    for (p, a, b, d), entries in patterns:
        for flags, k in entries:
            by[d, flags].append(([p, a, b], k))
    hist = Counter()
    examples = {}
    for (d, flags), prices in by.items():
        seen = {}
        for pair, k in prices:
            seen.setdefault(k, pair)
        choices = list(seen)

        def common(keys):
            h = masks[keys[0]]
            for k in keys[1:]:
                h &= masks[k]
            return h

        failed = []
        if not common(choices):
            failed = next(
                t
                for r in range(2, len(choices) + 1)
                for t in combinations(choices, r)
                if not common(t)
            )
        key = d, len(failed)
        hist[key] += 1
        if key not in examples:
            ids = failed or choices
            plan = []
            for j in range(len(ids) if failed else 1):
                m = common(ids[:j] + ids[j + 1 :] if failed else ids)
                plan.append((m & -m).bit_length() - 1)
            examples[key] = [flags, [seen[h] for h in ids], plan]
    return [len(catalogue), [[k, hist[k], examples[k]] for k in sorted(hist)]]

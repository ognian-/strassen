"""One absent coordinate may augment a two-fresh successor."""

from ..thirtythree.dictionary import run as legacy
from ..thirtysix.common import get


def run(times, inputs):
    import numpy as np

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

            for subset in range(64):
                for k, z in enumerate(vals):
                    c = z.copy()
                    log = []
                    for ix, (j, m, v) in enumerate(add[k]):
                        if not subset >> ix & 1:
                            continue
                        h = rescue_fee(j, m)
                        h = (h[0] + (k == 1 and j % 2 == 0) + (k == 2), h[1])
                        log.append([j, m, h])
                        np.maximum(c, v + 2 * x * h[0], out=c)
                    c -= x * wt
                    threshold = int(ref[5 + k][0])
                    idx = int(c.argmin())
                    # To test a common optimizer, evaluate the union
                    # of the proper subsets. Its pointwise cost is their max.
                    rows.append(
                        [
                            subset,
                            rev,
                            k,
                            int(c[idx]) - threshold,
                            idx,
                            int(np.count_nonzero(c == threshold)),
                        ]
                    )
        return [price, str(a), str(b), u, ref[5][0], rows]

    return legacy(times, inputs, 3, [1, 3, 6], rescue)

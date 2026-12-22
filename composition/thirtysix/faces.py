"""Path and terminal class disclosed after retention. Exact terminal at last purchase."""

from .common import get, past
from functools import cache
from itertools import product, combinations


def run(times, inputs):
    result = []
    for i, (a, c, rate, x, y, vals, k, u, v, w, b, other) in enumerate(
        past(34, "disclosure")["faces"]
    ):
        old = get("disclosure")["faces"][9 * i : 9 * i + 9]
        if all(r[4] == r[5] for r in old):
            continue

        @cache
        def banks(h, d):
            bits = [
                1 << j for j in range(h.bit_length()) if h >> j & 1 and not d >> j & 1
            ]
            return tuple(d | sum(z) for z in combinations(bits, min(c, len(bits))))

        @cache
        def play(h, path, T):
            if not path:
                loss, t = max(
                    ((t & ~h).bit_count() + rate * (t & ~h & 0x55555555).bit_count(), t)
                    for t in T
                )
                return loss, (), t
            d = path[0]
            z, next_h, p, t = min(
                (z, bank, p, t)
                for bank in banks(h, d)
                for z, p, t in [play(bank, path[1:], T)]
            )
            return z + (d & ~h).bit_count(), (next_h, *p), t

        menu = tuple(sorted([a, b, *other]))
        for j, path in enumerate([None, *product(other, repeat=3)]):
            if old[j][4] == old[j][5]:
                continue
            R = [path] if path else list(product(other, repeat=3))
            options = []
            for m in [0, *range(1, 15, 2), 15]:
                parts = (
                    [(t,) for t in menu]
                    if m == 0
                    else [
                        tuple(t for i, t in enumerate(menu) if (m >> i) & 1 == q)
                        for q in range(2 if m != 15 else 1)
                    ]
                )
                if m == 15:
                    parts = [menu]
                policies = []
                for bank in banks(a, b):
                    branches = [[r, T, *play(bank, r, T)] for r in R for T in parts]
                    z = max(t[2] for t in branches) + (b & ~a).bit_count()
                    policies.append((z, bank, branches))
                options.append(
                    [
                        m,
                        *min(policies),
                        [max(t[2] for t in rows) for _, _, rows in policies],
                    ]
                )
            assert options[0][1] == old[j][5]
            result.append([i, j, old[j][:6], options])
    return result

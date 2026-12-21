"""One forwarded sensor reply per site, before either site commits."""

from functools import cache
from itertools import combinations_with_replacement

from ..twentyeight import recovery as r
from .common import old


@cache
def groups(n):
    return [
        tuple(sorted((*rest, q)))
        for q in r.BITS
        for rest in combinations_with_replacement(r.BITS, n - 1)
    ]


@cache
def policy(n):
    return [(g, a) for g in sorted(set(groups(n))) for a in sorted(set(g))]


def run(times, inputs):
    panel = old("recovery")
    out = []
    for m in range(1, 64):
        cases = [v["cases"][m - 1] for v in panel["panels"]]

        @cache
        def good(g, late):
            code = {}
            for i in range(6):
                if not m >> i & 1:
                    continue
                q = sum((x >> i & 1) << j for j, x in enumerate(g))
                for t in [q, *[q ^ 1 << j for j in range(len(g))]]:
                    code[t] = code.get(t, 0) | 1 << i
            return all(
                r.bill(v, late)[0][0] <= cases[int(late)]["target"]
                for v in code.values()
            )

        ans = []
        for late in (False, True):
            for h in range(6):
                if any(good(g, late) for g in combinations_with_replacement(r.BITS, h)):
                    break
            assert h == cases[int(late)]["opt"][1]
            ans.append(h)
        # With one error at each site a single foreign bit can always be
        # inverted at its source, independently of the local transcript.
        upper = sum(ans)
        best = [upper, 0, [], []]
        for total in range(2, upper):
            win = None
            for n in range(1, total):
                if n + 1 < ans[0] or total - n + 1 < ans[1]:
                    continue
                for a, i in policy(n):
                    for b, j in policy(total - n):
                        if good(a + (j,), False) and good(b + (i,), True):
                            win = [total, 2, [a, i], [b, j]]
                            break
                    if win:
                        break
                if win:
                    break
            if win:
                best = win
                break
        out.append([m, ans, best])
    return out

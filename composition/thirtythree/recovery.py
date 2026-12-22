"""Charge the second outward reply and bound the return alphabet."""

from functools import cache
from itertools import combinations_with_replacement
from ..twentynine.sites import r
from ..thirty.common import old, earlier


def run(times, inputs):
    panel = earlier("recovery")

    def probes(n):
        return combinations_with_replacement(r.BITS, n)

    out = []
    for z, bills, sim in old("sites"):
        cases = [v["cases"][z - 1] for v in panel["panels"]]

        @cache
        def good(g, d):
            return not g or r.bill(g, d)[0][0] <= cases[d]["target"]

        def answers(u, t):
            k = sum((x >> t & 1) << j for j, x in enumerate(u))
            yield k, 0
            for j in range(len(u)):
                yield k ^ (1 << j), 1

        def solve(d, sep, ret):
            # Two fixed outward values. The return message selects one
            # final reading at the first site. Include a no-reading symbol.
            for total in range(3 + ret, sim[0] + 1):
                for a in probes(2):
                    for bcount in range(total - 2 - ret + 1):
                        for alphabet in combinations_with_replacement(
                            [0, *r.BITS], min(1 << ret, len(r.BITS) + 1)
                        ):
                            if total - 2 - ret - bcount not in (0, 1):
                                continue
                            if any(alphabet) != (total - 2 - ret - bcount == 1):
                                continue
                            plan = []
                            for v in range(4):
                                for b in probes(bcount):
                                    hist = {}
                                    for t in range(6):
                                        if not z >> t & 1:
                                            continue
                                        for q, e in answers(a, t):
                                            if q != v:
                                                continue
                                            for w, f in answers(b, t):
                                                if sep or e + f <= 1:
                                                    hist.setdefault(w, []).append(
                                                        (t, e if sep else e + f)
                                                    )
                                    options = {}
                                    for w, vals in sorted(hist.items()):
                                        if not good(
                                            sum(1 << t for t, k in vals), 1 - d
                                        ):
                                            break
                                        for h in sorted(set(alphabet)):
                                            # Different second-site transcripts can
                                            # share a symbol only if their union works.
                                            options.setdefault(w, []).append(h)
                                    else:
                                        words = list(options)

                                        def assign(j, bank):
                                            if j == len(words):
                                                return []
                                            w = words[j]
                                            for x in options[w]:
                                                new = dict(bank)
                                                for t, k in hist[w]:
                                                    for y, f in answers(
                                                        (x,) if x else (), t
                                                    ):
                                                        if k + f <= 1:
                                                            new[x, y] = (
                                                                new.get((x, y), 0)
                                                                | 1 << t
                                                            )
                                                if all(
                                                    good(g, d) for g in new.values()
                                                ):
                                                    child = assign(j + 1, new)
                                                    if child is not None:
                                                        return [[w, x], *child]

                                        result = assign(0, {})
                                        if result is not None:
                                            plan.append([b, result])
                                            break
                                else:
                                    break
                            if len(plan) == 4:
                                return [total, a, plan]

        out.append(
            [
                z,
                sim[0],
                [
                    solve(d, sep, ret)
                    for ret in [1, 2]
                    for sep in (0, 1)
                    for d in (0, 1)
                ],
            ]
        )
    return out

"""Forward prime-yield check with the same unscreened verifier on every shortlist."""

import json
from collections import Counter
from math import gcd, isqrt

from ..campaign8 import ARCHIVE
from ..prime_search import eligible_masks, score, segmented, sieve, verify
from ..six.yields import BUDGET, CONSTANTS, LENGTH, SMALL, base, timeit


def run(times, inputs, *, archive=ARCHIVE, frozen_start=240, starts=(272, 304)):
    old = json.loads((archive / "primes.json").read_text())
    data = []
    for degree in (4, 5):
        frozen = next(x for x in old if x["degree"] == degree and x["start"] == frozen_start)["selected"][
            "union"
        ]["constants"]
        good = [c for c in CONSTANTS if degree == 4 or gcd(c, 15) == 1]
        for start in starts:
            t = Counter()
            bases = [base(degree, x) for x in range(start, start + LENGTH)]

            def build():
                return {c: eligible_masks([b + c for b in bases], SMALL) for c in good}

            masks = timeit(t, "screen", build)
            selected = dict(frozen=frozen)
            for name in ("single", "pair", "union", "spectral"):
                selected[name] = timeit(
                    t,
                    "rank_" + name,
                    lambda: sorted(good, key=lambda c: -score(masks[c], name))[:BUDGET],
                )
            # Independent confirmation via sieving one small interval per x.
            oracle = [set(segmented([b + c for c in CONSTANTS])) for b in bases]
            primes = sieve(isqrt(max(bases) + max(CONSTANTS)))
            reports = {}
            for name, constants in selected.items():

                def check():
                    hits = divs = 0
                    for b, truth in zip(bases, oracle):
                        found, n = verify([b + c for c in constants], primes)
                        if found != [i for i, c in enumerate(constants) if (c - 1) // 2 in truth]:
                            raise ArithmeticError("oracle")
                        hits += len(found)
                        divs += n
                    return dict(hits=hits, divisions=divs, constants=constants)

                reports[name] = timeit(t, "verify_" + name, check)
            times[f"{degree}-{start}"] = t
            data.append(
                dict(
                    degree=degree,
                    start=start,
                    selected=reports,
                    oracle=sum(
                        sorted(
                            (sum(j in truth for truth in oracle) for j in range(len(CONSTANTS))),
                            reverse=True,
                        )[:BUDGET]
                    ),
                )
            )
    return data

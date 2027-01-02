"""LXVI. Price of knowing the third damage earlier on chosen pairs."""

from collections import Counter
from itertools import combinations as choose

from ..fiftysix.sparebits import U, allowed
from ..sixty.calibrationskits import P, extend, names
from ..sixtyfive.calibrationsrows import kits, mask, old
from ..sixtyfour.calibrationsrows import certificates
from ._write import emit


def trial(A, leaves):
    C = certificates(A)
    K = kits(C)
    full = mask(i for i, f in enumerate(P) if i not in A and f <= 3613)
    fee = mask(i for i, f in enumerate(P) if i not in A and f <= 3377)
    masks = {
        d: extend(tuple(A[i] for i in U if i not in d)) & full for d in choose(U, 4)
    }
    free = {tuple(d): s for d, *_, s in C}
    table = {}
    for d in choose(U, 3):
        table[d] = [masks[tuple(sorted((*d, j)))] for j in U if j not in d]
    whole = [(tuple(t), list(map(tuple, W))) for t, W, _ in leaves]
    units = [(None, [tuple(p)]) for p in choose(U, 2)]
    out = []
    for same, cost in [(0, full), (1, full), (0, fee), (1, fee)]:
        skipped = Counter()
        tests = []
        for k in K:
            quote = {}
            for d, D in table.items():
                if allowed(d):
                    quote[d] = k
                    continue
                q = 0
                for m in D:
                    if not same or (m & k).bit_count() >= 2:
                        q |= m & k
                assert same or q == k & free[d]
                quote[d] = q & cost
                if not quote[d]:
                    skipped[d] += 1
                    break
            else:

                def check(groups, k=k, cost=cost, quote=quote, same=same):
                    bad = []
                    pay = []
                    for t, W in groups:
                        if len(W) == 1:
                            p = W[0]
                            good = k & cost
                            for j in U:
                                if j not in p:
                                    good &= quote[tuple(sorted((*p, j)))]
                        else:
                            good = k & cost
                            for m in table[t]:
                                good &= m if (m & k).bit_count() >= 2 or not same else 0
                        if not good:
                            bad.extend(W)
                        pay.append(names(good))
                    return len(bad), bad, pay

                tests.append([names(k), check(units), check(whole)])
        rec = []
        for i in (1, 2):
            h = Counter(item[i][0] for item in tests)
            item = min(tests, key=lambda x: x[i][0], default=None)
            rec.append(
                [sorted(h.items()), [item[0], item[i][1], item[i][2]] if item else None]
            )
        print(
            same,
            cost == fee,
            len(tests),
            [r[0] for r in rec],
            list(skipped.items())[:2],
            flush=True,
        )
        out.append([same, cost == fee, sorted(skipped.items()), rec])
    return out


def run():
    return [
        trial(p["start"], b["leaves"])
        for p, b in zip(
            old(59, "cohort")["spares"], old(58, "calibrations_spares"), strict=True
        )
    ]


if __name__ == "__main__":
    emit(run)

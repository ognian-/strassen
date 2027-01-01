"""Unknown drift on posted prices and reversible late contacts."""

from collections import Counter
from itertools import combinations

from ..fiftyseven.movement import read
from ..sixtythree import movement_reuse as smooth
from ._write import emit

U = 2_000_000


def lattice():
    old = read("movement_receipts", 62)
    records = []
    pairs = [tuple(sorted(p)) for p in old["fees"][:5:2]]
    for h in range(1, 602):
        step = U * h
        a, b = pairs[1]
        width, left, j, k = max(
            (min(e + k * step, b) - max(d + k * step, a), max(d + k * step, a), j, k)
            for j in (0, 2)
            for d, e in (pairs[j],)
            for k in range((a - e) // step, (b - d) // step + 1)
        )

        def status(i, l, r, step=step):
            low, high = pairs[i]
            return (low - l) // step < (high - r) // step

        assert width > 0
        assert all(status(q, left + 1, left + width) for q in (j, 1))
        unshifted = [status(q, 0, step - 1) for q in range(3)]
        records.append([h, width, left, j, k, sum(unshifted) >= 2])
    return {
        "types": pairs,
        "every": records,
        "full": [h for h, w, *_ in records if w == pairs[1][1] - pairs[1][0]],
        "origin": [h for h, *_, ok in records if ok],
        "losses": [row[1] for row in old["earlier"]],
    }


def service():
    bank = read("stopwork")
    charges = read("movement_leaf", 61)
    choices = [bank["names"][j] for j in [12, 15, 3]]
    allnames = [choices[0]] + [v["labels"] for v in charges["prices"]] + choices[1:]
    words = {tuple(z) for z in allnames}
    assert len(words) == 16
    # Earliest modified gate that forces a distinct service instruction.
    head = [0] + [1] * 13 + [2, 3]
    instruction = []
    for i in range(18):
        ties = [
            (a, b)
            for a, b in combinations(range(16), 2)
            if head[a] != head[b] and allnames[a][:i] == allnames[b][:i]
        ]
        instruction.append([i, len(ties), ties[:1]])
    M, L = smooth.geometry()
    N = sum(L)
    assert N.bit_count() == 116820

    def mixed(q):
        return q.bit_count() if q & L[0] and q & ~L[0] else 0

    bounds = sorted(
        [N.bit_count() + mixed(m) + mixed(N ^ m), j] for j, m in enumerate(M, 1)
    )
    # A two-stage policy first decides whether to reserve a repair worker,
    # then completes an actual order on demand.
    assert L[0] == M[40] & M[15]
    two = N.bit_count() + M[40].bit_count()
    common = charges["fixed"][0][0]
    assert common == 14_553_976_000
    payment = 2 * N.bit_count() - two
    control = charges["best"][0][0][0]
    return {
        "names": len(words),
        "prefix": instruction,
        "minimum": bounds[:6],
        "reserve": two,
        "incomplete": payment,
        "full": common,
        "fixed": control,
        "services": read("movement_walk", 60)["base"][1],
    }


def contact():
    # Hidden sign before and after the date. Give the earlier readings the
    # old positive endpoint. Both final positions remain possible.
    proof = []
    for u in range(3):
        hist = Counter()
        for v in range(1 << u):
            rivals = [
                sign for sign in (0, 1) if (v ^ ((1 << u) - 1) * sign).bit_count() <= 1
            ]
            hist[len(rivals)] += 1
        proof.append([u, sorted(hist.items())])
    rights = read("movement_contact", 63)["one_lie"]
    return {
        "corner": proof + [[3, [[1, 8]]]],
        "capacity": [[t, q, 1, 2 if t >= 1 else 1] for t, q, *_ in rights],
    }


def run():
    return {"receipt": lattice(), "decision": service(), "pascal": contact()}


if __name__ == "__main__":
    emit(run)

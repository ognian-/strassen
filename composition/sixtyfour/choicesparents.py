"""Seeing a prefix parent via every subset invoice on its two late dates."""

from itertools import combinations, product

from ..sixtythree.choicescalendar import past, sumset
from ._write import emit


def run():
    masks = [v for v, t in past(61, "choicesexpiry")["paid"]["original"]]
    records = past(63, "choicescalendar")["bookings"]
    base = records[0][1]
    full = (1 << 64) - 1

    def frontier(active, held):
        sets = {masks[j] & ~held for j in active}
        return tuple(
            sorted(
                x
                for x in sets
                if x.bit_count() > 1 and not any(x != y and x & ~y == 0 for y in sets)
            )
        )

    def cost(active, held, goal=full):
        q = [(held, 0)]
        for x in frontier(active, held):
            q.extend([(K | x, t + 1) for K, t in q[:]])
        return min(t + (goal & ~K).bit_count() for K, t in q)

    answer = []
    for t, U, V, links, N, P, _ in records:
        families = list(product(*links))
        physical = families.index(tuple(P))
        assert len(families) == N
        log = []
        for k in range(4):
            for rights in combinations(base, k):
                early = sumset(rights, masks)
                classes = {}
                sums = []
                for par in families:
                    sig = []
                    totals = []
                    for f in range(len(U)):
                        F = [a for i, a in enumerate(U) if i != f]
                        first = cost(F, early)
                        for g in range(-1, len(V)):
                            G = [a for j, a in enumerate(V) if j != g and par[j] != f]
                            sig.append(frontier(G, early))
                            if g >= 0:
                                second = cost(G, early)
                                totals.append((k + first + second, first, second, f, g))
                    classes.setdefault(tuple(sig), []).append(par)
                    sums.append(max(totals))
                pairs = []
                menus = list(classes)
                for a, b in combinations(range(len(menus)), 2):
                    A, B = menus[a], menus[b]
                    j = next(j for j, (aa, bb) in enumerate(zip(A, B)) if aa != bb)
                    x, y = next(
                        (x, y)
                        for x, y in ((A[j], B[j]), (B[j], A[j]))
                        if any(all(r & ~s for s in y) for r in x)
                    )
                    d = next(r for r in x if all(r & ~s for s in y))
                    f, g = divmod(j, len(V) + 1)
                    pairs.append([a, b, f, g - 1, d])
                log.append(
                    [
                        rights,
                        list(classes.values()),
                        pairs,
                        sums[physical],
                        min(sums),
                        max(sums),
                    ]
                )
        answer.append([t, U, V, P, log])
    return answer


if __name__ == "__main__":
    emit(run)

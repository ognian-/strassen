"""Fourth site tariffs on the complete optimal stock-four layer."""

from itertools import combinations

from .common import old


def run(times, inputs):
    data = old("lifts")
    assert data["sets"] == 1
    x = data["hist"][0][2]
    count = x[-1].bit_count()
    n = next(n for n in range(3, 100) if n * (n - 1) // 2 == count)
    # Index the two free sites after fixing the required pair.
    pairs = list(combinations(range(n), 2))

    def winners(tariff):
        price = [max(tariff[i], tariff[j]) for i, j in pairs]
        return {k for k, t in enumerate(price) if t == min(price)}

    shared = winners(range(n))
    # Each client has three cheap sites and pays the larger of the two free-site fees.
    candidates = []
    for cheap in combinations(range(4), 3):
        t = [int(j not in cheap) for j in range(n)]
        candidates.append(winners(t))
    A, B, C = candidates[:3]
    assert all((A & B, B & C, C & A)) and not A & B & C
    return {
        "sites": n,
        "common": sorted(shared),
        "costs": [sorted(t) for t in (A, B, C)],
        "pairs": pairs,
        "weighted": data["triples"],
    }

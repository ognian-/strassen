"""Pay the number of ordinary partitions and then the second replies."""

from itertools import combinations

from ..fiftynine.addressjets import old
from ._write import emit
from .horizons_clock import board, solve


def run():
    data = board()
    P = old(65, "horizons_clock")[0]
    table = {1 << i: c[2]["price"] for i, c in enumerate(P[:4])}
    records = []
    for n in range(2, 5):
        for I in combinations(range(4), n):
            label = sum(1 << j for j in I)
            v = solve(data, 0, I, 8 * n)
            if "price" not in v:
                records.append([label, None, v])
                continue
            k = v["price"]
            while True:
                u = solve(data, 0, I, k - 1)
                if "price" not in u:
                    break
                k = u["price"]
                v = u
            table[label] = k
            records.append([label, v, u])

    def groups(n):
        if not n:
            yield []
            return
        for label in sorted(table):
            if label & -n and not (label & ~n) and (label & n & -n):
                for G in groups(n ^ label):
                    yield [label, *G]

    offers = sorted([len(g), sum(table[t] for t in g), g] for g in groups(15))
    print(offers, flush=True)
    return {"records": records, "partitions": offers}


if __name__ == "__main__":
    emit(run)

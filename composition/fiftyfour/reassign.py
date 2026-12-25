"""Census of all eight-position equality graphs, including every absent date."""

from collections import defaultdict

from ..fortyseven.common import get
from ._equal import Library, relations, scan, sizes, words


def run(times, inputs):
    S = get("shelves", inputs)
    lib = Library(S)
    families = defaultdict(list)
    for w in words(8):
        families[sizes(w)].append((w, relations(w), lib.evaluate(w)))
    assert sum(map(len, families.values())) == 4140
    records = []
    for shape, V in sorted(families.items()):
        R = scan(V)
        records.append([shape, R, V])
        for a, z, h, d, w, path in R["witness"]:
            Q = [w] + [v for i, j, v in path]
            assert d == (relations(w) ^ relations(Q[-1])).bit_count()
            assert all(sizes(v) == shape for v in Q)
    return records

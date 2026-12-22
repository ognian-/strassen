from ..thirtythree import union
from itertools import combinations


def run(times, inputs):
    result = []
    for table in union.run(times, inputs, True):
        needs = [{a for a, v, z in r[5]} for r in table["records"] if r[3]]
        assert len(needs) == 66
        for n in range(1, 15):
            choices = [
                p
                for p in combinations(range(14), n)
                if all(g.intersection(p) for g in needs)
            ]
            if choices:
                break
        result.append([choices, table])
    return result

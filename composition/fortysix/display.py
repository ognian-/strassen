"""One cold and one resident alternating sequence. Include cold setup."""

from time import perf_counter

from ..fortyfive.display import run as benchmark


def schedule(times, cases, base, compiled):
    ref = {}
    rows = []
    for rep in range(2):
        bills = [0.0, 0.0]
        for j in [1, 0, 1, 0]:
            name, g = cases[j]
            for i in [rep, 1 - rep]:
                start = perf_counter()
                z = (base, compiled)[i](g, 6, threshold=12)
                bills[i] += perf_counter() - start
                if name in ref:
                    assert ref[name] == z
                ref[name] = z
        fee = times["compilation"] + times["load"] if not rep else 0
        rows.append([*bills, fee, bills[0] - bills[1] - fee])
    return rows


def run(times, inputs):
    return benchmark(times, inputs, schedule=schedule)

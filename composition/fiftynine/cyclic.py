"""Sharp readout loss for each length and holonomy in the dyadic cycle family."""

from ._relations import best


def run(times, inputs):
    out = []
    for n in range(2, 29):
        for s in (1, -1):
            row = best(n, s)
            out.append(row)
    return out

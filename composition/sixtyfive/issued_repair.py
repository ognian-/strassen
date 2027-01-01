"""Literal incident and separated witnesses on recombined offers."""

from functools import cache

from ..sixtytwo.issued_pairs import additional, inspect, lift, read
from ._write import emit
from .issued_physical import environment, trial


def run():
    G, D, z, _, bank, far = environment()
    old = read("issued_reach", 63)["prefix"]
    H = inspect(G, D, z)[0] + additional(G)

    @cache
    def W(v):
        return lift(G, H[v // 16384], v % 16384)

    def inputs():
        for p, q, r, a, b, c in read("issued_ports", 65)["all"]:
            R = old.copy()
            R[p], R[q], R[r] = W(a), W(b), W(c)
            yield [p, q, r, a, b, c], R

    return trial(G, D, z, bank, far, inputs())


if __name__ == "__main__":
    emit(run)

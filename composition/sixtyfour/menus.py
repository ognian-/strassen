"""Synchronized angular menus using two groups of shared entries."""

from itertools import combinations
from math import comb

from ._write import emit


def build(n):
    m = 2
    while comb(m - 1, m // 2 - 1) < n:
        m += 1
    k = m // 2
    full = (1 << m) - 1
    fields = []
    for group in combinations(range(1, m), k - 1):
        block = 1 + sum(1 << j for j in group)
        fields.append((block, full ^ block))
        if len(fields) == n:
            break
    return fields, full


def choose(fields, full, demand):
    # Entry m + j - 2 names the common station j, j >= 2.
    # Core entry i names station 0 on positions whose first mask contains i.
    missing = set(range(2, len(fields))) - set(demand)
    if missing:
        return full.bit_length() + min(missing) - 2
    left = full
    for blocks, j in zip(fields, demand, strict=True):
        if j < 2:
            left &= ~blocks[j]
    assert left
    return (left & -left).bit_length() - 1


def proof(n):
    fields, full = build(n)
    m = full.bit_count()
    worst = 0
    count = 0
    for a, b in combinations(fields, 2):
        for x in a:
            for y in b:
                size = (x | y).bit_count()
                assert size < m
                if size > worst:
                    worst, count = size, 0
                count += size == worst
    return {
        "stations": n,
        "menu": n + m - 2,
        "max_pair_union": worst,
        "tight_pairs": count,
        "mask_pairs": fields,
    }


def run():
    return [proof(n) for n in (4, 10, 200, 300, 800)]


if __name__ == "__main__":
    emit(run)

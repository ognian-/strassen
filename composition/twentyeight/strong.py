"""Strict odd IX prefixes for the seven other singleton edits."""

from concurrent.futures import ThreadPoolExecutor

from .representations import TemporaryDirectory, compiled, prefix, scan, tables

EDITS = (0, 1, 2, 3, 4, 6, 7)


def run(times, inputs):
    ix = tables()[2][1]
    with TemporaryDirectory() as d:
        exe = compiled(d, prefix(False, 101), "ix")

        def one(i):
            rows = scan(exe, i, ix)
            return [i, len(rows), [r[1:] for r in rows if r[0] == 1]]

        with ThreadPoolExecutor(3) as pool:
            return list(pool.map(one, EDITS))

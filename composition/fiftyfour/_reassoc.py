"""Literal training names and canonical trees. No later labels used here."""

from functools import cache
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftythree._forests import base, identify, number, synthesize
from ..fiftythree.templates import atom, lookup
from ..fiftythree.walks import source
from ..fortyfour.compiler import alternatives
from .common import old, past


def training():
    @cache
    def path(E):
        if not E:
            return base()
        return next(t for a, t in alternatives(path(E[:-1])) if tuple(a) == E[-1])

    cases = past(45, "third")["cases"]
    assert len(cases) == 1952
    for _, *edits in cases:
        t = path(tuple(map(tuple, edits)))
        key = identify(t)
        dictionary = lookup(t)
        standard = synthesize(key)
        names = [dictionary[atom(standard, i)] for i in range(50, 67)]
        assert sorted(names) == list(range(50, 67))
        yield number(key), names
    path.cache_clear()


def replay(name, queries):
    with TemporaryDirectory() as d:
        path = Path(d) / name
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name(name + ".cpp")),
                "-o",
                str(path),
            ]
        )
        text = check_output([str(path)], input=source() + queries, text=True)
    return [list(map(int, line.split())) for line in text.splitlines()]


def examples():
    trials = list(training())
    assert old("focus")["ids"][: len(trials)] == [i for i, names in trials]
    return "".join(" ".join(map(str, [i, *names])) + "\n" for i, names in trials)


def census(name, keys, preamble, ncol, workers=6):
    from concurrent.futures import ThreadPoolExecutor

    import numpy as np

    axes = source() + preamble
    with TemporaryDirectory() as d:
        path = Path(d) / name
        check_call(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                str(Path(__file__).with_name(name + ".cpp")),
                "-o",
                str(path),
            ]
        )

        def call(chunk):
            text = check_output(
                [str(path)],
                input=axes + "".join(str(k) + "\n" for k in chunk),
                text=True,
            )
            data = np.fromstring(text, sep=" ", dtype=np.int64).reshape(-1, ncol)
            assert np.array_equal(data[:, 0], chunk)
            return data

        with ThreadPoolExecutor(max_workers=workers) as pool:
            return np.concatenate(
                list(pool.map(call, np.array_split(keys, workers * 4)))
            )

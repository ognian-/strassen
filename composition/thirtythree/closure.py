from ..thirtytwo.stems import problems, load
from .common import get
from subprocess import check_output
from tempfile import TemporaryDirectory
from pathlib import Path
from collections import Counter


def run(times, inputs):
    load()
    out = []
    with TemporaryDirectory() as d:
        exe = Path(d) / "resolve"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("resolutions.cpp"),
                "-o",
                exe,
            ]
        )
        for mode, ref in get("stems").items():
            b, k, s, n, calc = list(problems(mode))[-1]
            sites = [166, 279, 696, 735, 891, 1170, 1455, 1692]
            cols = [sorted(v) for v in calc(tuple(s.index(x) for x in sites), True)]
            txt = [str(len(cols))]
            for col in cols:
                txt.append(
                    " ".join(
                        map(
                            str,
                            [
                                len(col),
                                *[
                                    sum(x << (4 * i) for i, x in enumerate(v))
                                    for v in col
                                ],
                            ],
                        )
                    )
                )
            size, pairs, *values = map(
                int, check_output([exe], input="\n".join(txt), text=True).split()
            )
            valid = {
                (i, j): set(tuple(v) for v, w in q)
                for (i, j), q in ref[-1]["joints"]
                if i in sites and j in sites
            }
            labels = Counter()
            for z in values:
                mask = {t: z >> (4 * i) & 15 for i, t in enumerate(sites)}
                if any((mask[i], mask[j]) not in v for (i, j), v in valid.items()):
                    continue
                costs = {1: 0}
                for i, j, c, terms, *_ in ref[-1]["rows"]:
                    if i == 1 and j in (3, 9):
                        costs[j] = -c - sum(dict(g)[mask[t]] for t, g in terms)
                labels[
                    tuple(j for j, v in costs.items() if v == min(costs.values()))
                ] += 1
            out.append(
                dict(
                    mode=mode,
                    sites=sites,
                    cols=cols,
                    size=size,
                    pairs=pairs,
                    values=values,
                    labels=sorted(labels.items()),
                )
            )
    return out

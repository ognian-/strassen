"""Literal LIV moving-centre paths and seam observers before any complex coupling."""

import argparse
import json
from itertools import pairwise
from pathlib import Path

from composition.lvi_pilot import transport as T

SHORT = ("AAABBABB", "AABAABBB")
LONG = ("AAAABBABBB", "AAABAABBBB")


def correlation(v, cycle):
    data = v + v if cycle else v
    out = []
    for j in range(len(v)):
        w = data[j : j + len(v)]
        pairs = list(zip(v[: len(w)], w, strict=True))
        out.append(
            [
                sum(x * a + y * b for (x, y), (a, b) in pairs),
                sum(x * b - y * a for (x, y), (a, b) in pairs),
            ]
        )
    return out


def record(word):
    sites = T.path(word)
    g = T.I
    history = []
    v = []
    for p, q in pairwise(sites):
        v.append((q[0] - p[0], q[1] - p[1]))
        step = T.edge(p, q)
        if step != T.I:
            assert T.automorphism(step)
            assert step == (T.A if word[len(history)] == "A" else T.B)
            g = T.compose(step, g)
            history.append(g)
    assert len(history) == len(word)
    seam = {}
    for quadratic in (False, True):
        f, m = T.experiment(word, quadratic)
        ff, mm = T.experiment(word, quadratic, T.gauge)
        assert f == g and ff == T.compose(T.C, T.compose(f, T.inverse(T.C))) and mm == m
        seam["quadratic" if quadratic else "linear"] = list(map(str, m))
    m = T.I
    for order in range(1, 17):
        m = T.compose(g, m)
        if m == T.I:
            break
    assert m == T.I
    return {
        "word": word,
        "open": correlation(v[:-1], False),
        "closed": correlation(v, True),
        "velocity": v,
        "transport": history,
        "order": order,
        "seam": seam,
    }


def compare(pair):
    a, b = map(record, pair)
    assert pair[0].count("A") == pair[1].count("A")
    lost = next(j for j in range(len(pair[0])) if pair[0][j] != pair[1][j])
    return {
        "readouts": [a, b],
        "first_winding": lost,
        "first_frame": next(
            j for j in range(len(pair[0])) if a["transport"][j] != b["transport"][j]
        ),
        "open_match": a["open"] == b["open"],
        "closed_match": a["closed"] == b["closed"],
        "terminal_match": a["transport"][-1] == b["transport"][-1],
    }


def run():
    return [compare(pair) for pair in (SHORT, LONG)]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")

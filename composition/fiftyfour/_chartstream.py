"""Run one typed physical miss experiment and bill interventions independently."""

from collections import defaultdict
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyseven.common import get
from ._prioritysets import build
from .orderflips import cohorts, patterns, windows

FIELDS = [
    "queries",
    "approvals",
    "hits",
    "markedHits",
    "misses",
    "evictions",
    "comparisons",
    "descent",
    "normalized",
    "keys",
    "flags",
    "early",
    "late",
    "equations",
    "xors",
    "images",
    "direct",
    "bypass",
    "negativeHits",
    "peak",
    "discarded",
    "cold",
    "linkWrites",
]
MODES = ("direct", "six", "six-natural", "grid", "ten", "grid-natural", "ten-natural")
LANES = (
    "thin",
    "interleaved",
    "grouped",
    "original alternating",
    "original reversed",
    "second alternating",
    "second reversed",
    "99a",
    "99b",
    "171a",
    "171b",
    "194a",
    "194b",
)


def extra():
    a, b = cohorts()
    for word in (a, b):
        x, y = windows(word)
        for pair in ((x + y), (y + x)):
            yield pair * 4
    for U in patterns().values():
        for v in U:
            yield [b[i] for i in v]


def encoded(inputs, jobs, rounds):
    learn = get("chartlearn", inputs)
    result = [str(rounds)]
    A = learn["known"]
    g, t = learn["general"]["grid"], learn["general"]["ten"]
    for i, (l, k) in enumerate(
        (
            (A, "best"),
            (A, "natural"),
            (g, "best"),
            (t, "best"),
            (g, "natural"),
            (t, "natural"),
        )
    ):
        order = l[k][1]
        if i < 2:
            order = [2 * x for x in order]
        result.append(" ".join(map(str, [len(order), *order])))
    result.append(str(len(LANES) - 3))
    for w in extra():
        result.append(str(len(w)))
        result.extend(f"{u} {int(y)}" for _, u, y in w)
    result.extend(" ".join(map(str, (j, *t))) for j, t in enumerate(jobs))
    return ("\n".join(result) + "\n").encode()


def execute(inputs, jobs, rounds=3):
    assert len(set(jobs)) == len(jobs)
    data = encoded(inputs, jobs, rounds)
    # Import the earlier generator, exact direct test and packed bank literally.
    source = Path(__file__).parents[1] / "fiftythree" / "metasearch.cpp"
    header = source.read_text().split("struct Dictionary {")[0]
    instruction = "memcpy(start(v) + K + 1 + 2 * d, &x, 2);"
    assert header.count(instruction) == 1 and "struct Bank" in header
    header = header.replace(instruction, "++linkWrites; " + instruction)
    header = header.replace("struct Bill {", "Z linkWrites; struct Bill {")
    with TemporaryDirectory() as d:
        path = Path(d) / "chart.hpp"
        path.write_text(header)
        with build("chartstream", ("-include", str(path))) as exe:
            lines = check_output([exe], input=data).splitlines()
    results = defaultdict(list)
    for line in lines:
        t, j, *values, ns = map(int, line.split())
        assert len(values) == len(FIELDS) and 0 <= t < rounds and ns > 0
        results[j].append((values, ns))
    assert len(results) == len(jobs)
    rows = []
    for j, key in enumerate(jobs):
        v = results[j]
        assert len(v) == rounds and all(r[0] == v[0][0] for r in v)
        f = dict(zip(FIELDS, v[0][0], strict=True))
        _lane, _mode, c, s, _q, d, _raw = key
        if c:
            assert f["queries"] == f["bypass"] + f["hits"] + f["misses"]
            assert f["normalized"] >= f["keys"] == f["hits"] + f["misses"]
            assert f["flags"] == s * f["keys"]
            assert f["misses"] == f["evictions"] + f["discarded"]
            assert f["peak"] <= c
            assert f["direct"] == d * f["misses"]
        else:
            assert f["direct"] == d * (f["queries"] - f["bypass"])
        rows.append([list(key), v[0][0], [r[1] for r in v]])
    return {"modes": MODES, "lanes": LANES, "fields": FIELDS, "rows": rows}

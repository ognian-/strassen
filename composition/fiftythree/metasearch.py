"""Literal and normalized cache traffic, reservations and retrospective payments."""

from collections import defaultdict

from ._priority import execute

NAMES = [
    "direct",
    "labelled",
    "recency",
    "split",
    "trained",
    "windows",
    "reserved",
    "audit",
    "paid",
    "rent",
]
FIELDS = [
    "queries",
    "hits",
    "hotHits",
    "misses",
    "evicted",
    "tree",
    "descent",
    "keys",
    "flags",
    "trainKeys",
    "fit",
    "probe",
    "decrements",
    "shadow",
    "changes",
    "arms",
    "credit",
    "fee",
    "entries",
    "capacity",
    "quota",
    "live",
    "approvals",
]


def run(times, inputs):
    log = execute("metasearch", "")
    records = defaultdict(list)
    for rep, lane, mode, cap, size, *u, time in log:
        assert len(u) == len(FIELDS) and 0 <= rep < 3 and time > 0
        record = dict(zip(FIELDS, u, strict=True))
        n = record["queries"]
        assert record["approvals"] * 2 == n
        if mode >= 2:
            assert n == record["hits"] + record["misses"]
            assert (size + 9) * record["capacity"] + record["fee"] + 128 <= cap
            assert record["live"] <= record["capacity"]
            assert record["tree"] >= record["hits"]
            assert record["shadow"] == int(mode in (7, 8)) * n
            assert record["keys"] == n * (
                1 + (mode in (7, 8)) + (mode == 4 and size == 5)
            )
        if mode == 4:
            assert (
                record["trainKeys"] == 2081
                and record["probe"] >= n
                and record["fee"] == 36 * (cap // 144)
            )
        if mode == 9:
            assert (
                record["credit"] + record["quota"] * record["arms"] == record["hotHits"]
            )
        records[lane, mode, cap, size].append([u, time])
    assert len(records) == 200
    output = []
    for k, row in sorted(records.items()):
        assert len(row) == 3 and row[0][0] == row[1][0] == row[2][0]
        output.append([*k, row[0][0], [r[-1] for r in row]])
    return {"names": NAMES, "fields": FIELDS, "runs": output}

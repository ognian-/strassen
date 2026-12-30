"""Replay finite declaration contexts. This does not run a proof checker."""

import argparse
import json
from hashlib import sha256
from itertools import combinations
from pathlib import Path
from time import perf_counter

BASE = Path(__file__).parent
OLD = BASE.parents[1] / "artifacts/campaign57_pilot/gln_checkpoint.json"
RECORD = BASE / "geometry_proof_input.json"
MODE = ("values", "terms", "packages")


def digest(path):
    hasher = sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def import_table(folder, listing):
    # The numerical panel below only needs the small incidence counts.
    data = {}
    for s in listing.read_text().splitlines():
        code, *fields = s.split()
        if code == "I":
            data["intersection"] = list(map(int, fields))
        elif code == "S":
            key = fields[0]
            block = data[key] = {
                "summary": list(map(int, fields[1:])),
                "cuts": [],
                "classes": [],
            }
        else:
            assert code in ("C", "R")
            block["classes" if code == "C" else "cuts"].append(list(map(int, fields)))
    assert set(data) == {"s1", "g1", "qb", "tpu", "five", "intersection"}
    inputs = ["intersection.pick", "intersection.keep"]
    for k in ("s1", "g1", "qb", "tpu", "five"):
        edit = "joint" if k == "five" else k + "alt"
        inputs.extend((k + ".tsv", edit + ".raw.tsv", edit + ".keep", edit + ".json"))
        if k != "s1":
            inputs.append(k + ".pick")
    return {
        "summaries": data,
        "source": digest(BASE / "geometryread.cpp"),
        "files": {name: digest(folder / name) for name in inputs},
        "names": [
            s.split("\t")[1] for s in (folder / "five.pick").read_text().splitlines()
        ],
    }


def evaluate(table, mode, choice):
    n, old, whole, total = table["summary"]
    assert n == len(table["cuts"])
    limit = (1 << n) - 1
    assert 0 <= choice <= limit

    def select(mask):
        return (mask & (limit ^ choice)) | ((mask >> n) & choice)

    origins = [1 << i for i in range(n)]

    def lift(bits):
        ans = 0
        while bits:
            i = bits & -bits
            ans |= origins[i.bit_length() - 1]
            bits ^= i
        return ans

    for _ in range(n):
        roots = [lift(select(c[mode])) | (1 << i) for i, c in enumerate(table["cuts"])]
        if roots == origins:
            break
        origins = roots
    assert origins == [
        lift(select(c[mode])) | (1 << i) for i, c in enumerate(table["cuts"])
    ]
    hist = [0] * (limit + 1)
    for row in table["classes"]:
        hist[lift(select(row[mode]))] += row[3]
    assert sum(hist) == total
    union = total - hist[0]
    if mode == 2 and choice in (0, limit):
        assert union == (whole if choice else old)
    separate = [sum(c for k, c in enumerate(hist) if k >> j & 1) for j in range(n)]
    return {
        "edit": choice,
        "union": union,
        "separate": separate,
        "shared_all": hist[limit],
        "origins": origins,
    }


def transitions(graph, mode, values):
    n = graph["summary"][0]
    allbits = (1 << n) - 1
    old, new = {}, {}
    for row in graph["classes"]:
        a, b = row[mode] & allbits, row[mode] >> n
        if not (a & b):
            assert not (a and b)
            if a:
                old[a] = old.get(a, 0) + row[3]
            if b:
                new[b] = new.get(b, 0) + row[3]
    assert set(old) == set(new)
    delta = [v - values[0] for v in values]
    assert all(
        d == sum(new[h] * bool(h & s) - old[h] * ((h & s) == h) for h in old)
        for s, d in enumerate(delta)
    )

    # Minimax paths with simultaneous changes. Disallowing rollback gives
    # edge witnesses. The strict sublevel component allows arbitrary rollback.
    paths = []
    for m in range(1, n + 1):
        costs = [(0, [0])]
        for k in range(1, allbits + 1):
            costs.append(
                min(
                    (max(delta[k], a), path + [k])
                    for i, (a, path) in enumerate(costs)
                    if i & k == i and (i ^ k).bit_count() <= m
                )
            )
        cost, path = costs[-1]
        reached = {0}
        todo = [0]
        while todo:
            i = todo.pop()
            for k, d in enumerate(delta):
                if d < cost and (i ^ k).bit_count() <= m and k not in reached:
                    reached.add(k)
                    todo.append(k)
        assert allbits not in reached
        paths.append(
            {"simultaneous": m, "peak": cost, "path": path, "below": sorted(reached)}
        )
    return {"changes": [[i, old[i], new[i]] for i in sorted(old)], "paths": paths}


def analyze(graph, mode):
    n = graph["summary"][0]
    cases = [evaluate(graph, mode, choice) for choice in range(1 << n)]
    values = [v["union"] for v in cases]
    coeff = values.copy()
    for j in range(n):
        for s in range(1 << n):
            if s >> j & 1:
                coeff[s] -= coeff[s ^ (1 << j)]
    assert all(
        v == sum(c for s, c in enumerate(coeff) if s & k == s)
        for k, v in enumerate(values)
    )
    signs = []
    for i, j in combinations(range(n), 2):
        u, v = (1 << i), (1 << j)
        mixed = [
            values[k + u + v] - values[k + u] - values[k + v] + values[k]
            for k in range(1 << n)
            if not k & (u + v)
        ]
        signs.append([i, j, min(mixed), max(mixed)])
    return {
        "outcomes": cases,
        "transitions": transitions(graph, mode, values),
        "mobius": coeff,
        "conditioned_pair_differences": signs,
        "least": [s for s, v in enumerate(values) if v == min(values)],
    }


def run(times, inputs):
    begin = perf_counter()
    saved = json.loads(RECORD.read_text())
    assert saved["source"] == digest(BASE / "geometryread.cpp")
    old = json.loads(OLD.read_text())
    controls = old["checker_logs"]
    selections = old["interrupted_pruning"]
    interrupted = {
        k: v["last_report"]
        for k, v in controls.items()
        if v["outcome"] == "interrupted"
    }
    assert len(interrupted) == 7 and len(selections) == 3
    report = {}
    for k, g in saved["summaries"].items():
        if k == "intersection":
            continue
        report[k] = {name: analyze(g, j) for j, name in enumerate(MODE)}
    times["finite_graphs"] = perf_counter() - begin
    return {
        "names": saved["names"],
        "tables": report,
        "interrupted": interrupted,
        "selection_names": selections,
        "intersection": saved["summaries"]["intersection"],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("listing", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    record = (
        json.dumps(import_table(args.folder, args.listing), indent=2, sort_keys=True)
        + "\n"
    )
    if args.out:
        args.out.write_text(record)
    else:
        assert RECORD.read_text() == record

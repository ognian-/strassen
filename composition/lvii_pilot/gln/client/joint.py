"""Substitute the three weaker results into all five actual callers together.

Run in scratch on the closed selection of the five callers. This constructs
a byte stream for re-pruning and independent kernel checking. Only theorem
bodies at the five specified sites may differ for shared declarations.
"""

import argparse
import hashlib
import json
import mmap
import sys
from pathlib import Path

from ..conversion import last_ids
from ..group_ring.join import source_names
from ..type_alignment import read_match
from .applications import TRIALS
from .graft import (
    GREDUCED,
    GSTEP,
    ORIGINAL,
    QREDUCED,
    QSTEP,
    REDUCED,
    REPLACEMENTS,
    STEP,
    Graft,
    additions_for,
    expr_at,
    match_names,
    spine,
    table,
)

SOURCES = {"direct": STEP, "other": GSTEP, "single": QSTEP}
RULES = {STEP: (REDUCED, 6, 1), GSTEP: (GREDUCED, 3, 1), QSTEP: (QREDUCED, 10, 5)}
CALLS = {
    TRIALS[k]: s
    for k, s in (
        ("use", STEP),
        ("closed", STEP),
        ("useG", GSTEP),
        ("cut", QSTEP),
        ("single", QSTEP),
    )
}
BASE = Path("five.ndjson")
AFTER = Path("joint.ndjson")
SUFFIX = Path("joint.suffix")
INDEX = Path("joint.json")


def extra(name):
    return Path(f"joint.{name}.ndjson")


def select():
    catalog = table(BASE)
    seen = set(catalog)
    out = {}
    for name, target in SOURCES.items():
        local = table(Path(name + ".ndjson"))
        assert not (REPLACEMENTS.keys() | {ORIGINAL}) & local.keys()
        add = local.keys() - seen
        assert additions_for(target) <= add
        assert all(local[k][1] == catalog[k][1] for k in local.keys() & seen)
        lines = [f"{i}\t{tag}\t{s}\n" for s, (i, tag) in local.items() if s in add]
        extra(name).with_suffix(".keep").write_text("".join(lines))
        out[name] = len(add)
        catalog.update(local)
        seen.update(add)
    return out


def affected(lines):
    """Take transitive closure of dependents of changed calls in export order."""
    reserve = {}
    for line in lines:
        i, t, n, a, b = line.rstrip("\n").split("\t")
        if n in CALLS or any(j in reserve for col in (a, b) for j in col.split(",")):
            assert t == "thm", n
            reserve[i] = n
    assert set(CALLS) <= set(reserve.values())
    return {int(i): s for i, s in reserve.items()}


def removed(data, reserve):
    """Preserve expressions. Delay only the indicated theorem records."""
    key = b'\n{"thm":{"all":['
    pos = 0
    saved = []
    while (i := data.find(key, pos)) >= 0:
        pos = i + len(key)
        j = pos
        while 48 <= data[j] <= 57:
            j += 1
        if pos == j:
            continue
        num = int(data[pos:j])
        if num not in reserve:
            continue
        end = data.find(b"\n", j) + 1
        obj = json.loads(data[i + 1 : end])["thm"]
        assert obj["name"] == num and obj["all"] == [num]
        saved.append((reserve[num], i + 1, end, obj))
    assert [s for s, *_ in saved] == list(reserve.values())
    return saved


def alter(name, old, read, public, new, emit):
    """Reuse all arguments outside the altered application, including binders."""
    client = CALLS[name]
    replacement, n, missing = RULES[client]

    def check(i, s):
        assert read(i)["const"] == {"name": public[s][0], "us": []}, s

    def apply(i, args):
        for arg in args:
            i = emit({"app": {"fn": i, "arg": arg}})
        return i

    def subterm(i):
        head, args = spine(read, i)
        check(head, client)
        assert len(args) == n
        check(args[missing], ORIGINAL)
        node = emit({"const": {"name": new[replacement], "us": []}})
        return apply(node, args[:missing] + args[missing + 1 :])

    def body(i):
        node = read(i)
        if "lam" in node:
            lam = node["lam"]
            return emit({"lam": dict(lam, body=body(lam["body"]))})
        if client == STEP:
            head, args = spine(read, i)
            check(head, "SolubleTowers.tPc")
            assert len(args) == 8
            args[2] = subterm(args[2])
            return apply(head, args)
        return subterm(i)

    return body(old)


def merged_names(sources):
    """Reconcile repeated name components in the three open exports."""
    parts, sub = {}, {}
    for name in sources:
        rel = [0]
        for (parent, k, s), i in source_names(extra(name)).items():
            assert i == len(rel)
            rel.append(parts.setdefault((rel[parent], k, s), len(parts) + 1))
        sub[name] = rel
    return parts, sub


def make():
    public = table(BASE)
    with BASE.with_suffix(".tsv").open() as f:
        reserve = affected(f)
    parts, local = merged_names(SOURCES)
    with (
        BASE.open("rb") as stream,
        mmap.mmap(stream.fileno(), 0, access=mmap.ACCESS_READ) as data,
        SUFFIX.open("xb") as out,
    ):
        saved = removed(data, reserve)
        names = match_names(data, parts)
        ids = last_ids(BASE)
        new = {}
        seen = set(public)
        for k, target in SOURCES.items():
            src = extra(k)
            labels = set(table(src))
            assert labels.isdisjoint(seen)
            seen.update(labels)
            merger = Graft(BASE, src, out)
            merger.n, merger.l, merger.e = ids
            merger.nmap = [names[i] for i in local[k]]
            entries, last = merger.additions(target)
            new.update({s: e["name"] for s, e in entries.items()})
            for i, j in enumerate(local[k]):
                assert names[j] in (0, merger.nmap[i])
                names[j] = merger.nmap[i]
            n, l, e = last_ids(src)
            assert last == ids[2] + e + 1 and n + 1 == len(local[k])
            ids = merger.n, ids[1] + l, last
        assert all(names[1:])
        size = ids[2]
        edits = {}

        def put(z):
            nonlocal size
            size += 1
            merger.send(dict(z, ie=size))
            return size

        for s, start, stop, old in saved:
            if s in CALLS:
                value = alter(
                    s,
                    old["value"],
                    lambda i, end=start: expr_at(data, i, end),
                    public,
                    new,
                    put,
                )
                edits[s] = {"type": old["type"], "old": old["value"], "new": value}
                merger.send({"thm": dict(old, value=value)})
            else:
                out.write(data[start:stop])
        assert set(edits) == set(CALLS)
    index = {
        "edits": edits,
        "delayed": [(s, a, b) for s, a, b, _ in saved],
        "new_declarations": len(seen) - len(public),
        "suffix_sha256": hashlib.sha256(SUFFIX.read_bytes()).hexdigest(),
    }
    INDEX.write_text(
        json.dumps(index, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    )
    return index


def emit(pipe):
    info = json.loads(INDEX.read_bytes())
    with BASE.open("rb") as f:
        start = 0
        for _, a, b in [
            *info["delayed"],
            ("", BASE.stat().st_size, BASE.stat().st_size),
        ]:
            assert start <= a <= b
            while start < a:
                buf = f.read(min(1 << 20, a - start))
                assert buf
                pipe.write(buf)
                start += len(buf)
            f.seek(b)
            start = b
    suffix = SUFFIX.read_bytes()
    assert hashlib.sha256(suffix).hexdigest() == info["suffix_sha256"]
    pipe.write(suffix)


def report():
    before, after = table(BASE), table(AFTER)
    assert set(CALLS) <= after.keys() & before.keys()
    forbidden = {
        TRIALS[k]
        for k in (
            "pair_order",
            "pair_ram",
            "one_order",
            "one_ram",
            "core",
            "sep",
            "step",
            "stepG",
            "general",
        )
    }
    forbidden.update(REPLACEMENTS.values())
    forbidden.add("SolubleTowers.AlgebraicTwistSeparation")
    assert not forbidden & after.keys(), sorted(forbidden & after.keys())
    assert {rule[0] for rule in RULES.values()} <= after.keys()
    with Path("joint.diff.tsv").open() as f:
        comparison = read_match(f)
    assert set(comparison) == set(before)
    assert not (set(comparison) - after.keys()) & {
        s for s, d in comparison.items() if d.other != "absent"
    }
    shared = before.keys() & after.keys()
    diff = {s: comparison[s].checks() for s in shared if comparison[s].checks()}
    assert diff == {s: ["body"] for s in CALLS}, list(diff.items())[:12]
    return {
        "before": len(before),
        "after": len(after),
        "shared": len(shared),
        "different": sorted(diff),
        "absent": sorted(forbidden),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("step", choices=("select", "make", "emit", "report"))
    args = cli.parse_args()
    if not __debug__:
        cli.error("assertions required")
    if args.step == "emit":
        emit(sys.stdout.buffer)
    else:
        f = {"select": select, "make": make, "report": report}[args.step]
        print(json.dumps(f(), sort_keys=True, ensure_ascii=False))

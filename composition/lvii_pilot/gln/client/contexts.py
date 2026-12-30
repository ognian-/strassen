"""What reaches the five uses and what changes when their bodies change?

Run after joint.py and reach --contexts. Graph calculations only. The new
private declarations count as fresh. They do not gain additional connections
by sharing a printed name with a declaration outside the five original cones.
"""

import argparse
import hashlib
import json
from collections import Counter
from pathlib import Path

from ..routes import ARCHIVE
from .applications import TRIALS
from .joint import CALLS

SHIFT = 56
INTERNAL = 63 << SHIFT
AUX = 1 << 62
SUPPORT = 1 << 63
MODES = ("value", "any", "packages")


def parts(x):
    return x & ~INTERNAL, (x & INTERNAL) >> SHIFT


def lookup(masks):
    """Which external roots reach at least one of a specified set of calls?"""
    out = [0]
    for m in masks:
        out.extend([x | m for x in out])
    return out


def evaluate(incidence, subset, touched):
    """Least solution of reachability equations, including cycles between calls.

    incidence[x] = (outside sources, old internal sources, new internal sources)
    for every x. subset has bit j set if the j-th new body is used.
    """
    assert 0 <= subset < (1 << len(touched))
    direct = [incidence[i] for i in touched]
    masks = [b for b, _, _ in direct]
    for _ in range(len(touched) + 1):
        reach = lookup(masks)
        updated = [
            b | reach[(old & ~subset) | (new & subset)] for b, old, new in direct
        ]
        if updated == masks:
            return reach
        masks = updated
    raise AssertionError("reachability did not stabilize")


def sources(row, reach, subset):
    batch, old, new = row
    return batch | reach[(old & ~subset) | (new & subset)]


def read_tables(stream):
    order = []
    calls = {}
    local = {}
    other = [Counter() for _ in MODES]
    for line in stream:
        kind, *items = line.rstrip("\n").split("\t")
        if kind == "D":
            idx, tag, name = items
            assert tag == "thm" and idx not in calls
            calls[idx] = name
        elif kind == "P":
            order.append(calls[items[0]])
        elif kind == "W":
            n, tag, a, b, c = items
            assert n not in local
            local[n] = (tag, int(a), int(b), int(c))
        else:
            assert kind == "H"
            i, mask, count = map(int, items)
            assert not (mask & INTERNAL) and mask not in other[i] and count > 0
            other[i][mask] = count
    assert len(set(order)) == len(calls) == len(order)
    for j, k in enumerate(order):
        assert local[k][0] == "thm"
        assert all(m & (1 << (SHIFT + j)) for m in local[k][1:])
    for _, x, y, z in local.values():
        assert not x & ~y and not y & ~z and z & INTERNAL
        assert parts(z)[1] < (1 << len(order))
    return order, local, other


def incidence(left, right, axis):
    """Keep the original external entry masks and vary only the five interiors."""
    slices = {}
    for name, row in left.items():
        b, c = parts(row[axis])
        a = right.get(name)
        if a is not None:
            assert row[0] == a[0]
        slices[name] = (b, c, parts(a[axis])[1] if a else 0)
    for name in right.keys() - left.keys():
        slices[name] = (0, 0, parts(right[name][axis])[1])
    return slices


def delta(diff, key):
    lost = gained = old = new = 0
    for (x, y), count in diff.items():
        if x & key:
            old += count
            if not y & key:
                lost += count
        if y & key:
            new += count
            if not x & key:
                gained += count
    assert new == old - lost + gained
    return {"before": old, "dropped": lost, "added": gained, "after": new}


def analyze(data, mode, labels, old, new, external):
    pa = data["primary"]
    roots = data["public"]
    all_public = (1 << len(roots)) - 1
    primary = sum(1 << j for j, s in enumerate(roots) if s in pa)
    wanted = {
        "primary": primary,
        "all_public": all_public,
        "requested": all_public | AUX,
        "exported_seeds": all_public | AUX | SUPPORT,
    }
    single = {s: 1 << j for j, s in enumerate(roots)}
    axis = MODES.index(mode) + 1
    table = incidence(old, new, axis)
    classes = Counter(table.values())
    before = evaluate(table, 0, labels)
    report = {"subset": [], "modes_of_entry": len(classes)}
    copied = {}
    for sub in range(1 << len(labels)):
        after = evaluate(table, sub, labels)
        groups = Counter({(x, x): v for x, v in external.items()})
        for row, n in classes.items():
            groups[sources(row, before, 0), sources(row, after, sub)] += n
        costs = {m: delta(groups, mask) for m, mask in wanted.items()}
        for k, r in costs.items():
            if mode != "packages":
                assert r["before"] == data["closure"][mode][k]
            elif k == "exported_seeds":
                assert r["before"] == data["counts"]["declarations"]
        see = {
            k: sources(table[n], after, sub) & primary
            for k, n in TRIALS.items()
            if n in table
        }
        report["subset"].append(
            {
                "bits": sub,
                "cost": costs["primary"],
                "remaining": [k for k, m in see.items() if m],
            }
        )
        if sub not in (0, (1 << len(labels)) - 1):
            continue

        def observed(n, after=after, sub=sub):
            return [
                j
                for j, s in enumerate(roots, 1)
                if n in table and sources(table[n], after, sub) & single[s]
            ]

        copied["after" if sub else "before"] = {
            k: observed(n) for k, n in TRIALS.items()
        }
    report["reach"] = copied
    report["joint"] = costs
    report["individual"] = {s: delta(groups, mask) for s, mask in single.items()}
    for k, r in report["individual"].items():
        if mode != "packages":
            assert r["before"] == data["roots"][k]["closure"][mode]
    lost = [
        n
        for n, row in table.items()
        if sources(row, before, 0) & primary and not sources(row, after, sub) & primary
    ]
    extra = [
        n
        for n, row in table.items()
        if sources(row, after, sub) & primary and not sources(row, before, 0) & primary
    ]
    assert (
        len(lost) == costs["primary"]["dropped"]
        and len(extra) == costs["primary"]["added"]
    )
    report["loss_by_kind"] = dict(Counter(old[n][0] for n in lost))
    report["gain_by_kind"] = dict(Counter((new.get(n) or old[n])[0] for n in extra))
    report["loss_sha256"] = names_digest(lost)
    report["gain_sha256"] = names_digest(extra)
    return report


def names_digest(names):
    return hashlib.sha256("".join(n + "\n" for n in sorted(names)).encode()).hexdigest()


def external_names(file, needed):
    """Report names that are counted as fresh copies in this experiment."""
    keys = {n.encode() for n in needed}
    hits = set()
    h = hashlib.sha256()
    with file.open("rb") as f:
        for record in f:
            h.update(record)
            x = record.split(b"\t", 3)[2]
            if x in keys:
                hits.add(x.decode())
    return sorted(hits), h.hexdigest()


def compute(folder):
    data = json.loads((ARCHIVE / "gln_terms.json").read_bytes())
    original = folder / "context.tsv"
    patched = folder / "joint.context.tsv"
    with original.open() as stream:
        labels, left, others = read_tables(stream)
    with patched.open() as stream:
        order, right, outside = read_tables(stream)
    assert order == labels and set(order) == set(CALLS) and all(not x for x in outside)
    with (folder / "context.pick").open() as f:
        lines = f.read().splitlines()
    assert [s[2:] for s in lines if s.startswith("R\t")] == [
        "Results." + n for n in data["public"]
    ]
    assert [s[2:] for s in lines if s.startswith("P\t")] == order
    total = data["counts"]["declarations"]
    assert all(x.total() + len(left) == total for x in others)
    with (folder / "five.keep").open() as f:
        assert set(left) == {s.rstrip("\n").split("\t")[2] for s in f}
    with (folder / "joint.keep").open() as f:
        assert set(right) == {s.rstrip("\n").split("\t")[2] for s in f}
    collisions, digest = external_names(
        folder / "terms.tsv", right.keys() - left.keys()
    )
    a = json.loads((ARCHIVE / "gln_applications.json").read_bytes())
    assert digest == a["terms_sha256"]
    report = {
        "scope": "proof graph, private additions disjoint, no full solution rebuild",
        "terms_sha256": digest,
        "before": len(left),
        "after": len(right),
        "new": len(right.keys() - left.keys()),
        "omitted": len(left.keys() - right.keys()),
        "external_names": collisions,
        "call_order": labels,
        "reading": {
            m: analyze(data, m, labels, left, right, v)
            for m, v in zip(MODES, others, strict=True)
        },
    }
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("--write", type=Path)
    if not __debug__:
        cli.error("assertions required")
    args = cli.parse_args()
    state = compute(args.folder)
    text = json.dumps(state, sort_keys=True, indent=2, ensure_ascii=False) + "\n"
    if args.write:
        args.write.write_text(text)
    else:
        assert (ARCHIVE / "gln_contexts.json").read_text() == text
    print({k: v["joint"] for k, v in state["reading"].items()})

"""Trace the actual uses of the three separation arguments in the exported terms."""

import argparse
import json
import re
from hashlib import sha256
from itertools import combinations
from pathlib import Path

from ..routes import ARCHIVE, backwards, distances, parsed_rows
from .graft import GSTEP, ORIGINAL, STEP, USE

TRIALS = {
    "general": ORIGINAL,
    "pair_ram": "SolubleTowers.S1.exists_heckePair_ratio_prod_ramified",
    "pair_order": "SolubleTowers.S1.exists_heckePair_ratio_orderOf_gt",
    "step": STEP,
    "stepG": GSTEP,
    "one_ram": "SolubleTowers.Qb.exists_char_conj_ratio_prod_ramified",
    "one_order": "SolubleTowers.Qb.exists_char_conj_ratio_orderOf_gt",
    "core": "SolubleTowers.Qb.core",
    "sep": "SolubleTowers.N.sep1",
    "use": USE,
    "closed": "ClosedImplications.SO.M.assembled_auxiliary_statement",
    "useG": "AdmissibleClasses.T.step1G",
    "single": "SolubleTowers.M.s1",
    "cut": "AdmissibleField.Cut.SO.M.s1",
}


def requests(a):
    rows = (a["roots"][x]["declaration"] for x in a["public"])
    return "".join(f"R\t{i}\n" for i in rows) + "".join(
        f"P\t{i}\n" for i in TRIALS.values()
    )


def occurrences(lines, ids):
    """Match only numeric IDs in the type and value columns, including list ends."""
    assert len(set(ids)) == len(ids)
    key = {str(x).encode(): x for x in ids}
    word = re.compile(b"|".join(key))
    result = {i: {"type": [], "value": []} for i in ids}
    seen = {}
    count = 0
    digest = sha256()
    for line in lines:
        digest.update(line)
        count += 1
        i, _, name, t, v = line.rstrip(b"\n").split(b"\t")
        if i in key:
            assert key[i] not in seen
            seen[key[i]] = name.decode()
        for part, col in (("type", t), ("value", v)):
            if not word.search(col):
                continue
            for hit in key.keys() & col.split(b","):
                ident = key[hit]
                result[ident][part].append((int(i), name.decode()))
    assert set(seen) == result.keys()
    return count, digest.hexdigest(), seen, result


def omit_incoming(rev, probe, roots):
    """Reachability through each last edge independently of the others.

    A simple path to the endpoint first visits it at the end. Count, for
    each predecessor, sources that reach it without passing the endpoint.
    Then compare all unions with actual last-edge deletions.
    """
    callers = rev[probe]
    before = {p: distances(rev, p, avoid=probe) for p in callers if p != probe}
    support = {p: [i for i, x in roots.items() if x in d] for p, d in before.items()}
    subsets = 0
    lost = []
    for k in range(len(callers) + 1):
        for blocked in combinations(callers, k):
            remaining = set(callers) - set(blocked)
            d = distances({**rev, probe: remaining}, probe)
            actual = sorted(i for i, x in roots.items() if x in d)
            predicted = {i for i, x in roots.items() if x == probe}
            predicted.update(i for p in remaining if p in support for i in support[p])
            assert sorted(predicted) == actual
            subsets += 1
            if not actual and not any(b <= set(blocked) for b in lost):
                lost.append(set(blocked))
    return support, subsets, [sorted(b) for b in lost]


def index(path, a):
    graph, names, public, probes = parsed_rows(path, a)
    assert [a["roots"][x]["id"] for x in a["public"]] == public
    assert [names[i] for i in probes] == list(TRIALS.values())
    roots = {
        i: x for i, x in enumerate(public, 1) if a["public"][i - 1] in a["primary"]
    }
    return graph, names, roots, dict(zip(TRIALS, probes, strict=True))


def summarize(a, corridor, terms):
    graph, names, roots, ids = index(corridor, a)
    rev = backwards(graph)
    with terms.open("rb") as f:
        count, digest, seen, uses = occurrences(f, list(ids.values()))
    assert count == a["counts"]["declarations"]
    assert seen == {j: names[j] for j in ids.values()}
    read = {}
    for key, ident in ids.items():
        incoming = uses[ident]
        assert set(rev[ident]) == {i for i, name in incoming["value"] if i in graph}
        d = distances(rev, ident)
        e = {
            "id": ident,
            "name": names[ident],
            "type_users": [name for i, name in incoming["type"]],
            "value_users": [name for i, name in incoming["value"]],
            "from_primary": {str(k): d[i] for k, i in roots.items() if i in d},
        }
        if len(rev[ident]) <= 6:
            through, num, lost = omit_incoming(rev, ident, roots)
            e["last_edge_only"] = {names[i]: r for i, r in through.items()}
            e["subset_count"] = num
            e["minimal_deletions"] = [[names[i] for i in row] for row in lost]
        read[key] = e
    return {
        "revision": a["revision"],
        "solution_sha256": a["solution_sha256"],
        "terms_sha256": digest,
        "constants": count,
        "corridor_sha256": sha256(corridor.read_bytes()).hexdigest(),
        "vertices": len(graph),
        "edges": sum(map(len, graph.values())),
        "records": read,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--requests", type=Path)
    p.add_argument("--graph", type=Path)
    p.add_argument("--terms", type=Path)
    p.add_argument("--out", type=Path)
    args = p.parse_args()
    if not __debug__:
        p.error("assertions required")
    a = json.loads((ARCHIVE / "gln_terms.json").read_bytes())
    if args.requests:
        args.requests.write_text(requests(a))
    else:
        if not (args.graph and args.terms):
            p.error("--terms and --graph required")
        d = summarize(a, args.graph, args.terms)
        for k, r in d["records"].items():
            print(
                k, len(r["from_primary"]), len(r["type_users"]), len(r["value_users"])
            )
        if args.out:
            assert args.out.resolve().parent != ARCHIVE.resolve()
            args.out.write_text(
                json.dumps(d, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
            )
        else:
            assert d == json.loads((ARCHIVE / "gln_applications.json").read_bytes())
            print("Confirmed the direct uses, route lengths and last-edge checks.")

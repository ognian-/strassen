"""Claim census in the challenge and structural comparison with a second export.

No conversion, kernel check or inductive metadata comparison. "Statement
support" follows expression occurrences through types and definition bodies,
never the body of a theorem. Recursor rules count as references for reach,
but are not compared as bodies.
"""

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path
from typing import NamedTuple

from .term_reference import parse_tsv
from .trace_export import ARCHIVE, REVISION, SUPPORT, configure


class Match(NamedTuple):
    ref: str
    other: str
    params: str
    typ: str
    val: str
    type_hole: str
    value_hole: str

    def checks(self):
        if self.other == "absent":
            return ["absent"]
        issues = []
        if self.ref != self.other:
            issues.append("kind")
        if self.params != "1":
            issues.append("parameters")
        if self.typ != "1":
            issues.append("type")
        if self.val == "0":
            issues.append("body")
        return issues


def read_match(lines):
    out = {}
    for line in lines:
        n, *vals = line.rstrip("\n").split("\t")
        assert n and n not in out
        m = Match(*vals)
        assert all(
            s in {"1", "0"} for s in (m.params, m.typ, m.type_hole, m.value_hole)
        )
        assert m.val in {"1", "0", "-"}
        out[n] = m
    return out


def support(graph, index, roots, include_proofs=False):
    """Reflexive closure in the challenge graph for the supplied seed names."""
    marked = set()
    q = [index[n] for n in roots]
    while q:
        i = q.pop()
        if i not in marked:
            marked.add(i)
            tag, _, t, v = graph[i]
            q.extend(t)
            if include_proofs or tag != "thm":
                q.extend(v)
    return {graph[i][1] for i in marked}


def summary(matches, names):
    out = Counter(total=0)
    for n in names:
        m = matches[n]
        out["total"] += 1
        if m.type_hole == "1":
            out["hole_in_type"] += 1
        if m.value_hole == "1":
            out["hole_in_body"] += 1
        if m.other == "absent":
            out["absent"] += 1
            continue
        out["present"] += 1
        if m.ref == m.other and m.params == m.typ == "1":
            out["same_statement"] += 1
        for field in m.checks():
            out["different_" + field] += 1
        if m.val == "1":
            out["same_body"] += 1
        if m.val == "-":
            out["without_body"] += 1
    return dict(out)


def evaluate(gln, reference, control, rows, compare_log=None):
    public, primary, aux = configure(gln)
    selected = set(public + aux)
    generated = {s for s in aux if re.search(r"\._proof_\d+$", s)}
    assert len(generated) == 3337
    graph = {i: r for i, *r in reference}
    index = {x[1]: k for k, x in graph.items()}
    assert len(index) == len(graph)
    assert rows.keys() == index.keys() == control.keys()
    for n, m in rows.items():
        tag, _, t, v = graph[index[n]]
        x = control[n]
        assert x.ref == m.ref == tag and not x.checks()
        assert m.type_hole == x.type_hole == str(int(index["sorryAx"] in t))
        if tag != "recs":
            assert m.value_hole == x.value_hole == str(int(index["sorryAx"] in v))
    holes = {n for n, m in rows.items() if m.value_hole == "1"}
    assert not any(m.type_hole == "1" for m in rows.values())
    if compare_log is not None:
        reported = re.findall(
            r"^con-leche: theorem (.*?) justified by the solution$",
            compare_log.read_text(),
            re.MULTILINE,
        )
        assert holes == set(reported) and len(holes) == len(reported)
    assert set(public) <= holes <= selected
    assert len(holes) == 516 and not (generated & holes)
    roots = selected | set(SUPPORT)
    covered = support(graph, index, roots, True)
    sets = {
        "all_reference": set(rows),
        "requested": selected,
        "public": set(public),
        "primary": set(primary),
        "holes": holes,
        "generated": generated,
        "other_auxiliary": set(aux) - generated,
        "automatic": selected - holes - generated,
        "extra_roots": set(SUPPORT),
        "outside_requests": set(rows) - roots,
        "from_all_roots": covered,
        "public_support": support(graph, index, public),
        "hole_support": support(graph, index, holes),
    }
    categories = {}
    for k in ("def", "thm", "opaque", "types", "ctors", "recs", "axiom", "quot"):
        if k in {m.ref for m in rows.values()}:
            categories[k] = {n for n, m in rows.items() if m.ref == k}
    assert sum(map(len, categories.values())) == len(rows)
    by_root = {}
    for n in public:
        visible = support(graph, index, [n])
        r = rows[n]
        by_root[n] = {
            "primary": n in primary,
            "tag": r.ref,
            "differences": r.checks(),
            "statement_support": summary(rows, visible),
            "other_admitted_names_in_support": len((visible & holes) - {n}),
        }
    diffs = {n: m.checks() for n, m in rows.items() if m.checks() and n not in holes}
    exceptions = {n: rows[n].checks() for n in holes if rows[n].checks() != ["body"]}
    return {
        "revision": REVISION,
        "challenge_sha256": "8877c7ea795aab5af1b892d4075718b2ac6d5c36be3914a2c45814faa4363803",
        "control": summary(control, control),
        "groups": {k: summary(rows, ns) for k, ns in sets.items()},
        "kind": {k: summary(rows, ns) for k, ns in categories.items()},
        "public": by_root,
        "automatic": sorted(sets["automatic"]),
        "hole_name_sha256": hashlib.sha256(
            ("\n".join(sorted(holes)) + "\n").encode()
        ).hexdigest(),
        "con_leche_names_checked": compare_log is not None,
        "hole_exceptions": exceptions,
        "other_discrepancies": diffs,
    }


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("gln", type=Path)
    cli.add_argument("expected", type=Path, help="terms TSV of challenge")
    cli.add_argument("control", type=Path, help="compare TSV against itself")
    cli.add_argument("candidate", type=Path, help="compare TSV against solution")
    cli.add_argument("--log", type=Path, help="MIT con-leche compare log")
    cli.add_argument("--out", type=Path)
    args = cli.parse_args()
    if not __debug__:
        cli.error("assertions required")
    with args.control.open() as f:
        control = read_match(f)
    with args.candidate.open() as f:
        rows = read_match(f)
    with args.expected.open() as f:
        report = evaluate(args.gln, parse_tsv(f), control, rows, args.log)
    expected = ARCHIVE / "gln_alignment.json"
    if args.out:
        assert args.out.resolve() != expected.resolve()
        args.out.write_text(
            json.dumps(report, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
        )
    else:
        archive = json.loads(expected.read_text())
        if not args.log:
            archive["con_leche_names_checked"] = False
        assert report == archive
    print(report["groups"]["requested"], len(report["other_discrepancies"]))


if __name__ == "__main__":
    main()

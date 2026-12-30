"""Selection and integrity checks for the independent Lean audit.

Run with -m, see verification.md. A .pick lists roots for reach --pick.
A .keep lists selected declarations for prune mark and prune write. The
diagnostic and union slices are INTERMEDIATE DATA, not closed theories.
"""

import argparse
import hashlib
from pathlib import Path

from .trace_export import SUPPORT, configure
from .type_alignment import read_match


def roots(path, names):
    names = sorted(names)
    assert names and len(set(names)) == len(names)
    path.write_text(
        "".join(("A" if i else "R") + "\t" + n + "\n" for i, n in enumerate(names))
    )


def diagnosis(path, comparison, public, aux):
    """Keep the exceptions, all public terms, and the complete Selberg block."""
    public = set(public)
    holes = {n for n, m in comparison.items() if m.value_hole == "1"}
    assert public <= holes and holes - public <= set(aux)
    diff = {
        n
        for n, m in comparison.items()
        if m.other != "absent"
        and m.checks()
        and (n not in holes or "type" in m.checks())
    }
    block = "MainClauses.ArithmeticGeometry.Selberg"
    assert {block + ".mk", block + ".rec"} <= diff
    assert {n for n in diff if comparison[n].ref in ("types", "ctors", "recs")} == {
        block + ".mk",
        block + ".rec",
    }
    diag = set(diff) | public | {block}
    assert len(holes - public) == 487
    roots(path / "aux.pick", holes - public)
    roots(path / "decls.pick", set(aux) | set(SUPPORT))
    return diag


def select(out, gln, comparison, table, side):
    public, _, aux = configure(gln)
    with comparison.open() as f:
        diag = diagnosis(out, read_match(f), public, aux)
    # Get one pass over the export for the diagnostic records and all
    # constants mentioned in the 29 statement expressions.
    assert side in {"challenge", "candidate"}
    found = {}
    public = set(public)
    parents = set()
    with table.open() as f, (out / (side + ".keep")).open("w") as a:
        for line in f:
            i, tag, n, tail = line.split("\t", 3)
            if n not in diag:
                continue
            assert n not in found
            a.write(f"{i}\t{tag}\t{n}\n")
            found[n] = int(i)
            if n in public:
                parents.update(
                    map(int, filter(None, tail.partition("\t")[0].split(",")))
                )
    assert found.keys() == diag
    assert not {found[n] for n in public} & parents
    parent_names = set()
    with table.open() as f:
        for line in f:
            i, tag, n, _ = line.split("\t", 3)
            if int(i) in parents:
                parent_names.add(n)
    assert len(parent_names) == len(parents)
    roots(out / (side + ".pick"), parent_names | set(aux) | set(SUPPORT))
    print(
        side,
        len(found),
        "diagnostic constants,",
        len(parents),
        "direct public type refs",
    )


def merge(out, keep, table):
    """Merge ordered selections from a common export and check the labels."""
    needed = {}
    for pick in keep:
        with pick.open("rb") as f:
            for row in f:
                k = row.partition(b"\t")[0]
                assert needed.setdefault(k, row) == row
    size = len(needed)
    with out.open("wb") as w, table.open("rb") as f:
        for line in f:
            i = line.partition(b"\t")[0]
            row = needed.pop(i, None)
            if row is not None:
                assert line.startswith(row[:-1] + b"\t")
                w.write(row)
    assert not needed
    print(size, out)


def validate(table, keep, actual):
    """Check all direct edges for every retained named constant in order."""
    count = 0
    digest = hashlib.sha256()
    with table.open("rb") as f, keep.open("rb") as k, actual.open("rb") as a:
        row = next(k, b"")
        for line in f:
            if not row:
                break
            if line.startswith(row[:-1] + b"\t"):
                assert line == next(a)
                digest.update(line)
                count += 1
                row = next(k, b"")
        assert not row and not next(a, b"") and count
    print(count, digest.hexdigest(), actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    s = sub.add_parser("select")
    s.add_argument("side", choices=["challenge", "candidate"])
    for k in ("out", "gln", "comparison", "table"):
        s.add_argument(k, type=Path)
    s = sub.add_parser("merge")
    s.add_argument("out", type=Path)
    s.add_argument("table", type=Path)
    s.add_argument("keep", nargs="+", type=Path)
    s = sub.add_parser("validate")
    for k in ("table", "keep", "actual"):
        s.add_argument(k, type=Path)
    args = vars(parser.parse_args())
    if not __debug__:
        parser.error("assertions required")
    func = {"select": select, "merge": merge, "validate": validate}[args.pop("action")]
    func(**args)


if __name__ == "__main__":
    main()

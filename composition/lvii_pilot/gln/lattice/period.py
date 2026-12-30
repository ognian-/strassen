"""Attach new corollaries to the solution's period-ring theorem, with no stubs.

Preserve the complete byte prefix of the published proof closure. Add only
declarations needed for the two corollaries. The final file is for a trusted
kernel to check from scratch, with no challenge file supplied.
"""

import argparse
import json
import mmap
from collections import Counter
from pathlib import Path

from ..checks import accepted_plain
from ..client.graft import Graft, match_names, table
from ..conversion import last_ids
from ..group_ring.audit import AXIOMS, digest, names
from ..group_ring.join import source_names
from ..trace_export import REVISION

ROOT = "Results.periodRings"
NS = "LVII.PeriodReading."
ENDS = frozenset((NS + "reading", NS + "crystalline"))
ALL = ENDS | {NS + x for x in ("additive", "supplied", "geometric")}
FILES = ("PeriodSlope.lean", "PeriodUse.lean")


def pick(before, local):
    assert ROOT in before and ROOT in local
    assert "sorryAx" in local and "sorryAx" not in before
    assert ALL <= (local.keys() - before.keys())
    assert all(local[k][1] == before[k][1] for k in before.keys() & local.keys())
    rest = {k: v for k, v in local.items() if k not in before and k != "sorryAx"}
    assert all(v[1] != "axiom" for v in rest.values())
    return rest


def select():
    old, candidate = table(Path("period.tsv")), table(Path("reading.tsv"))
    rest = pick(old, candidate)
    Path("reading.extra.keep").write_text(
        "".join(f"{i}\t{tag}\t{s}\n" for s, (i, tag) in rest.items())
    )
    print(len(rest), "additional constants")


def extend():
    base, extra = Path("period.ndjson"), Path("reading.extra.ndjson")
    assert table(extra) == pick(table(base), table(Path("reading.tsv")))
    with (
        base.open("rb") as f,
        mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as data,
        Path("reading.suffix").open("xb") as w,
    ):
        merger = Graft(base, extra, w)
        merger.nmap = match_names(data, source_names(extra))
        _, last = merger.additions(ALL)
        print(last + 1, "expressions")


def references(path):
    ids, values = {}, {}
    with path.open() as f:
        for line in f:
            i, _, name, _, value = line.rstrip("\n").split("\t")
            ids[i] = name
            if name in ALL:
                values[name] = value.split(",")
    assert values.keys() == ALL
    result = {
        name: sorted(ids[k] for k in uses if ids[k] in ALL | {ROOT})
        for name, uses in values.items()
    }
    for name in ENDS:
        assert ROOT in result[name]
    return result


def report(log):
    base = Path("period.ndjson")
    whole = Path("realperiod.ndjson")
    old, extended = names(base.with_suffix(".tsv")), names(whole.with_suffix(".tsv"))
    assert not old.keys() & ALL
    assert old.items() <= extended.items()
    assert ALL <= extended.keys() and "sorryAx" not in extended
    assert extended.keys() - old.keys() == table(Path("reading.extra.tsv")).keys()
    assert (
        whole.stat().st_size
        == base.stat().st_size + Path("reading.suffix").stat().st_size
    )
    # Each inductive family contributes one record for all its constants.
    marker = b'\n{"inductive":'
    previous, families = b"", 0
    with whole.open("rb") as f, base.open("rb") as b:
        while chunk := b.read(1 << 20):
            assert f.read(len(chunk)) == chunk
            families += (previous + chunk).count(marker)
            previous = chunk[1 - len(marker) :]
        suffix = f.read()
        assert suffix == Path("reading.suffix").read_bytes()
        families += (previous + suffix).count(marker)
    kinds = Counter(extended.values())
    checked = accepted_plain(log.read_text())
    assert (
        checked
        == len(extended) - sum(kinds[k] for k in ("types", "ctors", "recs")) + families
    )
    return {
        "revision": REVISION,
        "public": ROOT,
        "source_sha256": {f: digest(Path(__file__).with_name(f)) for f in FILES},
        "published_prefix": {
            "bytes": base.stat().st_size,
            "constants": len(old),
            "sha256": digest(base),
        },
        "new_constants": len(extended) - len(old),
        "direct_value_references_within_panel": references(whole.with_suffix(".tsv")),
        "combined": {
            "constants": len(extended),
            "records_accepted": checked,
            "expressions": last_ids(whole)[-1] + 1,
            "axioms": sorted(AXIOMS),
            "sha256": digest(whole),
            "bytes": whole.stat().st_size,
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("select", "extend", "report"))
    parser.add_argument("--log", type=Path)
    args = parser.parse_args()
    if args.step == "select":
        select()
    elif args.step == "extend":
        extend()
    else:
        print(json.dumps(report(args.log), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

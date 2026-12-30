"""Independent selection and closure checks on a small, locally exported graph."""

import argparse
import hashlib
import json
import subprocess
import tempfile
from pathlib import Path

from .term_reference import check_graph, parse_tsv, read_small
from .trace_export import parse


def run(program, rows, scratch, name):
    n = scratch / (name + ".tsv")
    n.write_text(
        "".join(
            "\t".join(map(str, row[:3]))
            + "\t"
            + "\t".join(",".join(map(str, col)) for col in row[3:])
            + "\n"
            for row in rows
        )
    )
    with n.open("rb") as f:
        return subprocess.check_output(program, stdin=f).decode().splitlines()


def check(reader, reach, path):
    with tempfile.TemporaryDirectory() as td:
        scratch = Path(td)
        if path:
            sha = hashlib.sha256(path.read_bytes()).hexdigest()
            with path.open("rb") as f:
                rows = list(read_small(f))
            with path.open("rb") as f:
                result = subprocess.check_output([reader, str(scratch)], stdin=f)
            assert list(parse_tsv(result.decode().splitlines())) == rows
        else:
            # Legal TSV for the abstract reachability test. These cyclic
            # graphs do not describe type-checked Lean environments.
            sha = None
            rows = [
                (11, "types", "X", [], []),
                (15, "def", "only_type", [11], []),
                (18, "def", "p", [21], [15, 18]),
                (21, "def", "q", [18], [11, 24]),
                (24, "def", "r", [15], [18]),
                (37, "thm", "a", [15], [18]),
                (39, "thm", "b", [21], []),
                (41, "thm", "z", [], [41]),
            ]
        requests = []
        # More than one root and both batch masks. Probe all targets
        # on the cyclic example, including a return to the initial vertex.
        step = max(1, len(rows) // 25)
        for tag, i in [
            ("R", -1),
            ("C", -2),
            ("A", 0),
            ("K", -3),
            ("C", len(rows) // 2),
        ]:
            requests.append(tag + "\t" + rows[i][2])
        for _, _, name, *_ in rows[::step]:
            requests.append("P\t" + name)
        requests.append("P\tMissingProbe")
        r = scratch / "requests"
        r.write_text("\n".join(requests) + "\n")
        out = run([reach, str(r)], rows, scratch, "graph")
        n = check_graph(rows, requests, out)
        G, *_ = parse(out)
        assert G["declarations"] == len(rows)
    return {"sha256": sha, "constants": len(rows), "shortest_paths": n, "total": G}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", type=Path)
    parser.add_argument("reach", type=Path)
    parser.add_argument("sample", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("assertions required")
    result = {
        k: check(args.terms.resolve(), args.reach.resolve(), p)
        for k, p in [("cyclic", None), ("local", args.sample)]
    }
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()

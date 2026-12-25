"""Read the same U33–35 algorithms at a fixed sibling revision, in scratch."""

import csv
import os
import subprocess as sp
import sys
import tempfile
from contextlib import contextmanager
from hashlib import sha256
from pathlib import Path
from time import perf_counter

PIN = "bb109b56fb7126b9d5843ad908562d48a402e06c"
CAT = "57b95f79f4d2fe119939dc93713c9ce10853d349088f63650eccec0f740ddc05"


def roots():
    hub = Path(__file__).resolve().parents[3]
    return (
        Path(os.getenv("PHYLO_SRC", hub / "ogi-phylo")),
        Path(os.getenv("PHYLO_RESULTS", hub / "ogi-phylo-results")),
    )


def stage(dest, paths=()):
    src, _ = roots()
    buf = sp.check_output(
        [
            "git",
            "-C",
            src,
            "archive",
            PIN,
            "tests/*/*.py",
            "tests/topology_family",
            "publication/A32-B32/s32-triples.tsv",
            *paths,
        ]
    )
    sp.run(["tar", "-C", dest, "-xf", "-"], input=buf, check=True)
    sys.path.insert(0, str(dest / "tests/topology_family"))


@contextmanager
def imports(paths=()):
    before = set(sys.modules)
    search = sys.path[:]
    with tempfile.TemporaryDirectory() as tmp:
        try:
            root = Path(tmp)
            stage(root, paths)
            yield root
        finally:
            sys.path[:] = search
            for key in set(sys.modules) - before:
                if str(getattr(sys.modules[key], "__file__", "")).startswith(tmp + "/"):
                    del sys.modules[key]


def build(root, times):
    from u35_core import build as core
    from u35_filter import build as partial

    src = root / "tests/topology_family"
    data = roots()[1] / "larch3-A35-B35.uaa3dHT0/unified"
    cat = data / "prices.bin"
    assert sha256(cat.read_bytes()).hexdigest() == CAT
    (root / "prices.bin").symlink_to(cat.resolve())
    start = perf_counter()
    core(root)
    sp.run(
        [
            "g++",
            "-std=c++20",
            "-O3",
            "-march=native",
            "-Wall",
            "-Wextra",
            "-Werror",
            "-I",
            root,
            "-I",
            src,
            src / "u35_native.cpp",
            "-o",
            root / "solver",
        ],
        check=True,
    )
    times["build_eight"] = perf_counter() - start
    start = perf_counter()
    partial(root)
    times["build_partial"] = perf_counter() - start
    return cat.stat().st_size


def heldout(cases):
    _, data = roots()
    seen = set()
    donors = set()
    files = {}
    for f in sorted(data.glob("larch3-A3[1-7]-B*/unified/*/inputs.tsv")):
        files[str(f.relative_to(data))] = sha256(f.read_bytes()).hexdigest()
        with f.open() as stream:
            for z in csv.DictReader(stream, delimiter="\t"):
                seen.add((*z["tips"].split(","), z["above"]))
                donors.add(z["source"])
    rows = [tuple(c["words"]) for c in cases]
    assert len(set(rows)) == len(rows)
    assert set(rows) & seen == {rows[1]} and len(files) == 24
    seeds = [5400000 + 100 * w + i for w in (6, 8, 10) for i in range(4)]
    assert not donors & {str(s) for s in seeds}
    return {"boundaries": len(seen), "sources": len(donors), "records": files}


def local(row):
    from u31_windows import Local, shuffle

    words, start = row["words"], row["start"]
    n = len(words) - 1
    r = Local(
        {
            "region": row["key"],
            "panel": "LIV",
            "n": n,
            "offset": 0,
            "width": len(words[0]),
            "above": words[-1],
            "tips": ",".join(words[:-1]),
            "start": start,
        }
    )
    if "-" in r.name:
        w, j = map(int, r.name.split("-"))
        assert r.start == shuffle(n, f"LIV/{5400000 + 100 * w + j}")
    return r

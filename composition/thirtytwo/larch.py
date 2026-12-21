"""Larch3 reference readers. Import only from the read-only checkout."""

import csv
import os
import sys
from pathlib import Path
from subprocess import check_output

P = Path(os.environ.get("OGI_PHYLO", Path.home() / "github/ogi-phylo"))
R = Path(os.environ.get("PHYLO_RESULTS", P.parent / "ogi-phylo-results"))
A = R / "larch3-A14-B14.nva7PCJK/replay"
B = R / "larch3-A15-B15.PsYgo0iE"
pin = "360f9a98cb1b62ea9716de5ceb2a6390d524c96a"


def load():
    assert check_output(["git", "-C", P, "rev-parse", "HEAD"], text=True).strip() == pin
    sys.dont_write_bytecode = True
    sys.path.insert(0, str(P / "tests/topology_family"))


def read(path):
    with open(path) as f:
        yield from csv.DictReader(f, delimiter="\t")

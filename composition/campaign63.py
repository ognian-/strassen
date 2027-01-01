"""List, verify or reproduce selected Campaign LXIII tables, one process at a time."""

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "composition" / "sixtythree"
ARCHIVE = ROOT / "artifacts" / "campaign63"
RECEIPT = ARCHIVE.with_name("campaign63_verification") / "inventory.json"
INPUTS = set()


def inventory():
    return json.loads(RECEIPT.read_bytes())


def tables():
    return sorted(set(inventory()["sha256"]) - INPUTS)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify():
    receipt = inventory()
    names = sorted(receipt["sha256"])
    if sorted(p.stem for p in ARCHIVE.glob("*.json")) != names:
        raise ValueError("archive and receipt list different tables")
    if set(receipt["inputs"]) != INPUTS:
        raise ValueError("witness and output classifications differ")
    for run in ("a", "b"):
        if receipt[run] != tables():
            raise ValueError(f"{run} does not cover every retained output")
    for name in names:
        path = ARCHIVE / f"{name}.json"
        if digest(path) != receipt["sha256"][name]:
            raise ValueError(f"changed table {name}")
        json.loads(path.read_bytes())
    return len(names) - len(INPUTS)


def invocation(name, folder):
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name in INPUTS:
        raise ValueError(f"invalid experiment {name}")
    if not (PACKAGE / f"{name}.py").is_file():
        raise ValueError(f"no driver for {name}")
    return [
        sys.executable,
        "-B",
        "-m",
        f"composition.sixtythree.{name}",
        "--out",
        str(folder / f"{name}.json"),
    ]


def reproduce(names, folder, *, compare=False, show=False):
    if not names or len(set(names)) != len(names) or not set(names) <= set(tables()):
        raise ValueError("choose distinct listed tables")
    env = dict(os.environ)
    env.pop("PYTHONOPTIMIZE", None)
    env.update(
        PYTHONDONTWRITEBYTECODE="1",
        PYTHONHASHSEED="0",
        OPENBLAS_NUM_THREADS="1",
        OMP_NUM_THREADS="1",
        MKL_NUM_THREADS="1",
        RAYON_NUM_THREADS="1",
    )
    if not show:
        folder.mkdir(parents=True, exist_ok=True)
        for name in names:
            path = folder / f"{name}.json"
            if path.exists() or path.is_symlink():
                raise FileExistsError(path)
    for name in names:
        cmd = invocation(name, folder)
        if show:
            print(shlex.join(cmd))
            continue
        subprocess.run(cmd, check=True, env=env, cwd=ROOT)
        path = folder / f"{name}.json"
        json.loads(path.read_bytes())
        if compare and digest(path) != inventory()["sha256"][name]:
            raise ValueError(f"replay differs for {name}")
        print(f"{name} {'matched' if compare else 'written'}", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--list", action="store_true", help="list retained output names")
    mode.add_argument(
        "--check", action="store_true", help="check hashes and coverage only"
    )
    mode.add_argument(
        "--show", action="store_true", help="print commands for selected outputs"
    )
    parser.add_argument(
        "--compare", action="store_true", help="require byte equality to the receipt"
    )
    parser.add_argument(
        "--out-dir", type=Path, help="write outputs to unused names in this directory"
    )
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    if args.check or args.list:
        if args.names or args.compare or args.out_dir:
            parser.error("list and check take no output arguments")
        if args.check:
            print(f"Verified {verify()} output tables")
        else:
            print(*tables(), sep="\n")
        return
    if not args.names or not args.out_dir:
        parser.error("choose --list, --check or experiments with --out-dir")
    try:
        reproduce(
            args.names,
            args.out_dir.resolve(),
            compare=args.compare,
            show=args.show,
        )
    except (ValueError, FileExistsError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()

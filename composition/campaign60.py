"""List, verify or reproduce selected Campaign LX tables, one process at a time."""

import argparse
import hashlib
import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PACKAGE = ROOT / "composition" / "sixty"
ARCHIVE = ROOT / "artifacts" / "campaign60"
RECEIPT = ARCHIVE.with_name("campaign60_verification") / "inventory.json"
INPUTS = {"cuts_witness"}
NATIVE = {"movement_pascal", "movement_gauge", "movement_display", "movement_cohort"}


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


def invocation(name, folder, build, source):
    """Build argv lists. The archive controls selection, never a shell command."""
    if not re.fullmatch(r"[a-z][a-z0-9_]*", name) or name in INPUTS:
        raise ValueError(f"invalid experiment {name}")
    module = name
    options = []
    if name.startswith("observations_"):
        module = "observations"
        if not (PACKAGE / f"{name}.py").is_file():
            raise ValueError(f"no panel for {name}")
    elif name.startswith("horizons_"):
        module = "horizons"
        options = ["--parts", name.removeprefix("horizons_")]
    elif name == "movement_physical":
        module = "movement_trials"
        options = ["--physical"]
    elif match := re.fullmatch(r"movement_double_(games|prices|policies)", name):
        module = "movement_double"
        options = ["--stage", match[1]]
    elif match := re.fullmatch(r"movement_seventeen_(pool|last)", name):
        module = "movement_seventeen"
        options = ["--stage", match[1]]
    elif match := re.fullmatch(
        r"(movement_(?:bids|cohort|display|forest|gauge))([0-9])", name
    ):
        module = match[1]
        options = ["--index", match[2]]
    elif name == "clients":
        if source is None:
            raise ValueError("clients needs --source with the LVII name tables")
        options = ["--source", str(source)]
    commands = []
    if module in NATIVE or name == "movement_double_games":
        binary = build / module
        flags = ["-ffp-contract=off"] if module == "movement_pascal" else []
        commands.append(
            [
                "g++",
                "-std=c++20",
                "-O2",
                *flags,
                str(PACKAGE / f"{module}.cpp"),
                "-o",
                str(binary),
            ]
        )
        options += ["--bin", str(binary)]
    if not (PACKAGE / f"{module}.py").is_file():
        raise ValueError(f"no driver for {name}")
    commands.append(
        [
            sys.executable,
            "-B",
            "-m",
            f"composition.sixty.{module}",
            *options,
            "--out",
            str(folder / f"{name}.json"),
        ]
    )
    return commands


def reproduce(names, folder, source=None, *, compare=False, show=False):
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
    with tempfile.TemporaryDirectory() as tmp:
        jobs = {
            n: invocation(n, folder, folder if show else Path(tmp), source)
            for n in names
        }
        built = set()
        for name, commands in jobs.items():
            for cmd in commands:
                if cmd[0] == "g++":
                    if cmd[-1] in built:
                        continue
                    built.add(cmd[-1])
                if show:
                    print(shlex.join(cmd))
                else:
                    subprocess.run(cmd, check=True, env=env, cwd=ROOT)
            if show:
                continue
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
    parser.add_argument("--source", type=Path, help="LVII source directory for clients")
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    if args.check or args.list:
        if args.names or args.compare or args.out_dir:
            parser.error("list and check take no output arguments")
        if args.check:
            print(f"Verified {verify()} output tables and {len(INPUTS)} witness input")
        else:
            print(*tables(), sep="\n")
        return
    if not args.names or not args.out_dir:
        parser.error("choose --list, --check or experiments with --out-dir")
    try:
        reproduce(
            args.names,
            args.out_dir.resolve(),
            args.source.resolve() if args.source else None,
            compare=args.compare,
            show=args.show,
        )
    except (ValueError, FileExistsError) as err:
        parser.error(str(err))


if __name__ == "__main__":
    main()

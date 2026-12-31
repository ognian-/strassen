"""Erased early bits. The odd matching, the shared physical label and the even load."""

import argparse
import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftynine.shiftcaps import checked
from ..fiftyseven.rightsets import read
from . import fourteen_bounds as bounds
from . import fourteen_faces as labels


def physical():
    old = read("crossing", 57)
    q, z, h = old["Q"], old["Z"][0], old["protected"]
    alt = q[:28] + read("highroute", 56)["prefix"][-1][-1]
    check = [checked(q, 13), checked(z, 13), checked(h, 13, True)]
    assert check == read("shiftcaps", 59)["controls"][0]
    assert checked(alt, 13) == check[1]
    assert z == h[:33] and q[:4] == h[:4] and q[4] != h[4]
    return {
        "start": q[:4],
        "directions": [q[4], h[4]],
        "alt": alt[28:],
        "recovery": check,
    }


def native(cases):
    with TemporaryDirectory() as root:
        src = Path(__file__).with_name("fourteen_seats.cpp")
        exe = Path(root) / "seats"
        subprocess.run(
            ["c++", "-O2", "-std=c++17", str(src), "-o", str(exe)], check=True
        )
        s = []
        for k, faces in cases:
            s.append(f"{len(faces)} {k}")
            s.extend(f"{m} {t}" for m, t in faces)
        lines = subprocess.run(
            [str(exe)],
            input="\n".join(s) + "\n",
            text=True,
            stdout=subprocess.PIPE,
            check=True,
        )
    return [json.loads(v) for v in lines.stdout.splitlines()]


def layouts():
    cases = []
    out = []
    for mode in labels.MODES:
        p, q = labels.design(mode)
        table = labels.install(p, q)
        overlap, hist, all_faces = labels.census(q, table)
        paid = p | q
        assert all(all_faces[y] == face for y, face in paid.items())
        cases.extend(
            [(len(p), list(paid.values())), (len(p), list((paid | all_faces).values()))]
        )
        out.append({"mode": mode, "cross": overlap, "hulls": hist})
    bills = iter(native(cases))
    for row in out:
        row["installed"] = next(bills)
        row["all"] = next(bills)
        assert row["installed"]["matched"] <= row["all"]["matched"] <= 588665
        row["clients"] = (1 << 22) + row["all"]["matched"]
    assert not list(bills)
    return out


def run():
    return {"geometry": bounds.run(), "physical": physical(), "layouts": layouts()}


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    path = cmd.parse_args().out
    path.write_text(json.dumps(run(), indent=2, sort_keys=True) + "\n")

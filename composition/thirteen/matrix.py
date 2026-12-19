"""Binary tests at a budget of thirteen on fourteen-slot windows."""

import json
from concurrent.futures import ThreadPoolExecutor
from math import comb
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter
from ..campaign12 import ARCHIVE
from ..twelve.matrix import encode, variants, compile_cpp


def survey(name, jobs, times, workers, directory=Path(__file__).parent):
    with TemporaryDirectory() as d:
        exe = compile_cpp(d, name, directory)
        hosts = {k: encode(h) for k, h in variants()}

        def task(item):
            k, masks = item
            start = perf_counter()
            lines = check_output(
                [exe], input=hosts[k] + " ".join(map(str, masks)) + "\n", text=True
            )
            return k, lines.splitlines(), perf_counter() - start

        out = {k: [] for k in hosts}
        with ThreadPoolExecutor(workers) as pool:
            for k, lines, t in pool.map(task, jobs):
                times[k] = times.get(k, 0) + t
                out[k].extend(lines)
        return out


def planes(times, inputs):
    panel = json.loads((ARCHIVE / "sample.json").read_text())
    refs = {k: {v[0]: v for v in rows["8"] if v[1] == 0} for k, rows in panel.items()}
    jobs = [(k, list(v)[i : i + 6]) for k, v in refs.items() for i in range(0, len(v), 6)]
    result = survey("planes", jobs, times, 5)
    for k, lines in result.items():
        rows = result[k] = [list(map(int, line.split())) for line in lines]
        if [r[0] for r in rows] != list(refs[k]):
            raise ArithmeticError("sample")
        for r in rows:
            a = refs[k][r[0]]
            if r[1:6] != [a[2], *a[4:8]] or a[4] != a[8]:
                raise ArithmeticError((k, r, a))
    return result


def summarize(lines_by_host):
    old = json.loads((ARCHIVE / "matrix.json").read_text())
    out = {}
    for k, lines in lines_by_host.items():
        head, *vals = lines[-1].split()
        skip, empty, cheap, forced, remain, calls, tests, hard, probes, planes = map(int, vals)
        bins = old[k]["bins"]
        if (
            head != "stats"
            or skip != sum(v[0] for v in bins["8"].values())
            or empty != bins["9"]["0"][0]
            or cheap != bins["9"]["-1"][0]
            or skip + empty + cheap + forced + remain != comb(23, 14)
        ):
            raise ArithmeticError(k)
        residual = [[], []]
        for line in lines[:-1]:
            typ, m = map(int, line.split())
            residual[{0: 0, 3: 1}[typ]].append(m)
        if list(map(len, residual)) != [empty, remain]:
            raise ArithmeticError("size")
        out[k] = dict(
            rank8=skip,
            cheap=cheap,
            forced=forced,
            no_inside=residual[0],
            with_inside=residual[1],
            calls=calls,
            tests=tests,
            hard=hard,
            probes=probes,
            planes=planes,
        )
    return out


def sweep(times, inputs):
    return summarize(survey("sweep", [(k, ()) for k, h in variants()], times, 10))


def refine(panel, results):
    out = {}
    for k, lines in results.items():
        out[k] = {}
        for tag in ("no_inside", "with_inside"):
            i = next(i for i, row in enumerate(lines) if row.startswith("stats"))
            masks = list(map(int, lines[:i]))
            left, a, b, c, tests, families, wide = map(int, lines[i].split()[1:])
            lines = lines[i + 1 :]
            source = panel[k][tag]
            if (
                left != len(masks)
                or left + a + b + c != len(source)
                or not set(masks) <= set(source)
            ):
                raise ArithmeticError("second pass")
            out[k][tag] = dict(
                open=masks, excluded=[a, b, c], tests=tests, families=families, wide=wide
            )
        if lines:
            raise ArithmeticError("extra runs")
    return out


def run(times, inputs):
    panel = json.loads((inputs / "sweep.json").read_text())
    jobs = [(k, v[tag]) for k, v in panel.items() for tag in ("no_inside", "with_inside")]
    return refine(panel, survey("matrix", jobs, times, 7))


def coverage(times, inputs):
    """Deduplicate by host and slot mask before combining with XII."""
    old = json.loads((ARCHIVE / "matrix.json").read_text())
    samples = json.loads((ARCHIVE / "sample.json").read_text())
    p = json.loads((inputs / "sweep.json").read_text())
    q = json.loads((inputs / "matrix.json").read_text())
    out = {}
    for k, v in p.items():
        rows = q[k]
        retained = set(rows["no_inside"]["open"]) | set(rows["with_inside"]["open"])
        sample = {
            r: {m for m, inside, reason, *_ in group if reason} for r, group in samples[k].items()
        }
        extra8 = sum(old[k]["picks"][str(m)] != -1 for m in sample["8"])
        extra9 = len(retained & sample["9"])
        cheap8 = old[k]["bins"]["8"].get("-1", [0])[0]
        open8 = v["rank8"] - cheap8 - extra8
        open9 = len(retained) - extra9
        out[k] = dict(
            cheap8=cheap8,
            sample8=extra8,
            sample9=extra9,
            open8=open8,
            open9=open9,
            excluded=comb(23, 14) - open8 - open9,
        )
    return dict(
        hosts=out, totals={j: sum(r[j] for r in out.values()) for j in next(iter(out.values()))}
    )

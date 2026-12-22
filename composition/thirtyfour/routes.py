from ..thirtythree.routes import p, earlier, e
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from .common import get


def channel(side):
    frames = p.old.catalog()[side, 2]
    root = frames[0]["root"]
    out = []
    for a, v in frames[0]["charges"]:
        if a != root:
            continue
        fee = p.old.plus(p.UNIT, p.meter(frames, (a, v)))

        def value(g, cost):
            return max(p.continuation(side, n, g, v, cost)[1][0] for n in p.HORIZONS)

        for perm in [tuple(range(6)), tuple(earlier("paths")["mirror"])]:
            for cut, (_, label) in p.readings(side, (a, v), perm).items():
                no = [value(g, fee) for g in cut]
                if max(no) < 10**9:
                    out.append([max(no), 0, v, perm, label, cut, no, []])
                for mask in range(1, 63, 2):
                    parts = []
                    for g, x in zip(cut, no):
                        choices = [[x, 0]]
                        if g.bit_count() > 1:
                            choices.append(
                                [
                                    max(
                                        value(g & h, p.old.plus(fee, p.UNIT))
                                        for h in (mask, 63 ^ mask)
                                        if g & h
                                    ),
                                    1,
                                ]
                            )
                        parts.append(min(choices))
                    out.append(
                        [max(q[0] for q in parts), mask, v, perm, label, cut, no, parts]
                    )
    return min(out)


def run(times, inputs):
    panel = earlier("exchange")["rows"]
    logs = []
    with TemporaryDirectory() as d:
        exe = e.build(d, "journey", Path(__file__).parent)
        for tag, metric, _, best in get("routes")["exchange"]:
            table = e.blocks(tag)[0]
            text = []
            items = []
            for row in panel:
                case = tuple(row["case"])
                floor = row["targets"][tag][metric][0][0]
                baseline = row["base"][metric]
                if floor - baseline > best[0]:
                    continue
                g = e.graph(case)
                # Full first move, fee ceiling of the old feasible pair.
                text.append(
                    [
                        len(table),
                        g["root"],
                        case[3],
                        len(g["charges"]),
                        best[2] - 2,
                        baseline + best[0],
                        floor,
                    ]
                )
                text.extend(table)
                text.extend(
                    [
                        i,
                        j,
                        t[metric],
                        e.old.old.ALPHABET.index(g["labels"][i, j][case[2]]),
                    ]
                    for i, j, t in e.edges(case)
                )
                items.append([case, baseline])
            raw = check_output(
                [exe], text=True, input="\n".join(" ".join(map(str, v)) for v in text)
            )
            trials = []
            opts = []
            for (case, base), line in zip(items, raw.splitlines(), strict=True):
                it = iter(map(int, line.split()))
                n = next(it)
                layers = []
                for a in it:
                    j, count, fee = next(it), next(it), next(it)
                    layers.append([a, j, count])
                    if fee >= 0:
                        path = [e.graph(case)["root"]] + [next(it) for _ in range(j)]
                        assert e.travel(case, path)[metric] == fee and case[3] in path
                        assert e.old.selections(
                            e.old.reading(
                                tag, e.old.spelling(e.graph(case), path, case[2])
                            )
                        )[0]
                        opts.append([fee - base, j, case, path])
                trials.append([case, n, layers])
            pairs = []
            for cut in range(1, 64, 2):
                if not all((cut & h).bit_count() == 1 for h in (12, 18, 33)):
                    continue
                for u in opts:
                    for v in opts:
                        if (
                            cut >> u[2][1] & 1
                            and not cut >> v[2][1] & 1
                            and u[-1][:2] == v[-1][:2]
                            and u[1] + v[1] <= best[2]
                        ):
                            pairs.append(
                                [max(u[0], v[0]), u[0] + v[0], u[1] + v[1], cut, u, v]
                            )
            assert pairs and min(pairs)[:3] <= best[:3]
            logs.append([tag, metric, best[:3], min(pairs), opts, trials])
    return dict(exchange=logs, paths=[channel(i) for i in [0, 1]])

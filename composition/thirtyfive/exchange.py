from ..thirtythree.routes import earlier, e
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from .common import get


def run(times, inputs):
    panel = earlier("exchange")["rows"]
    logs = []
    with TemporaryDirectory() as d:
        exe = e.build(d, "journey", Path(__file__).parent)
        for tag, metric, _, best, _, _ in get("routes")["exchange"]:
            minimum = min(row["targets"][tag][1][0][0] for row in panel)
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
                # Every mate must pay its minimum number of moves.
                text.append(
                    [
                        len(table),
                        g["root"],
                        case[3],
                        len(g["charges"]),
                        best[2] - minimum,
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
                    second, j, count, fee = (next(it) for _ in range(4))
                    layers.append([a, second, j, count])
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
                            and u[-1][:3] == v[-1][:3]
                            and u[1] + v[1] <= best[2]
                        ):
                            pairs.append(
                                [max(u[0], v[0]), u[0] + v[0], u[1] + v[1], cut, u, v]
                            )

            def capped(b):
                return min((v for v in pairs if v[2] <= b), default=None)

            logs.append(
                [
                    tag,
                    metric,
                    best[:3],
                    capped(best[2]),
                    capped(best[2] - 1),
                    opts,
                    trials,
                    minimum,
                ]
            )
    return logs

from ..thirtythree.routes import earlier, e
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output
from ..thirtysix.common import get
from ..thirtyseven.common import get as control


def run(times, inputs):
    panel = earlier("exchange")["rows"]
    logs = []
    baseline = {tuple(row["case"]): row["base"] for row in panel}
    from functools import cache

    @cache
    def arcs(case):
        return list(e.edges(case))

    def whole(tag, k, b, opts):
        for z, n, c, path in opts:
            for a, t, w, Q in opts:
                if (
                    [max(a, z), a + z, n + t] != b
                    or path[0] != Q[0]
                    or n != t
                    or w[3] not in path
                ):
                    continue
                if not any(
                    (cut >> c[1] & 1) != (cut >> w[1] & 1)
                    and all((cut & h).bit_count() == 1 for h in (12, 18, 33))
                    for cut in range(1, 64, 2)
                ):
                    continue
                if e.travel(tuple(w), path)[k] - baseline[tuple(w)][k] != a:
                    continue
                if e.old.selections(
                    e.old.reading(tag, e.old.spelling(e.graph(tuple(w)), path, w[2]))
                )[0]:
                    return [[z, n, c, path], [a, t, w, path]]

    def winning(opts, b, L):
        from collections import defaultdict

        groups = defaultdict(list)
        for t in opts:
            groups[tuple(t[-1][: L + 1])].append(t)
        for G in groups.values():
            for u in G:
                for v in G:
                    if (
                        max(u[0], v[0]) > b[0]
                        or u[0] + v[0] > b[1]
                        or u[1] + v[1] > b[2]
                    ):
                        continue
                    if any(
                        cut >> u[2][1] & 1
                        and not cut >> v[2][1] & 1
                        and all((cut & h).bit_count() == 1 for h in (12, 18, 33))
                        for cut in range(1, 64, 2)
                    ):
                        yield [u, v]

    with TemporaryDirectory() as d:
        exe = e.build(d, "extend", Path(__file__).parents[1] / "thirtysix")
        for tag, k, b, z, short, opts, _, minimum in get("exchange"):
            if k == 1:
                continue
            last = next(
                g[-1] for a, i, _, g in control("exchange") if a == tag and i == k
            )
            b = [
                b[0] + (40 if tag == "late2" else 8),
                2 * (b[0] + (40 if tag == "late2" else 8)),
                10000000,
            ]
            table = e.blocks(tag)[0]
            options = opts
            stage = []
            length = 0
            if k == 1 and (v := whole(tag, k, b, opts)):
                logs.append([tag, k, b, [[v[0][1], 0, 0, v]]])
                continue
            extra = 0
            while True:
                if not extra:
                    prior = options
                requests = {}
                for u, v in winning(prior, b, length):
                    for t in (u, v):
                        requests.setdefault(tuple(t[2]), set()).add(
                            tuple(t[-1][: length + 1])
                        )
                if not length:
                    requests = {
                        tuple(r["case"]): {(e.graph(tuple(r["case"]))["root"],)}
                        for r in panel
                        if r["targets"][tag][k][0][0] - r["base"][k] <= b[0]
                    }
                if not requests:
                    break
                if length * 2 == b[2]:
                    break
                tasks = []
                batch = []
                count = 0
                for case, prefixes in sorted(requests.items()):
                    g = e.graph(case)
                    lines = []
                    for seq in sorted(prefixes):
                        for i, j, _ in arcs(case):
                            if i == seq[-1]:
                                lines.append([*seq[1:], j])
                    assert min(t[k] for i, j, t in arcs(case)) > 0
                    count += len(lines)
                    pre = baseline[case][k]
                    tasks.append(
                        [
                            len(table),
                            g["root"],
                            case[3],
                            len(g["charges"]),
                            (pre + b[0]) // min(t[k] for i, j, t in arcs(case)),
                            pre + b[0] + extra,
                            length + 1,
                        ]
                    )
                    tasks.extend(table)
                    tasks.extend(
                        [
                            i,
                            j,
                            t[k],
                            e.old.old.ALPHABET.index(g["labels"][i, j][case[2]]),
                        ]
                        for i, j, t in arcs(case)
                    )
                    tasks.extend([[len(lines)], *lines])
                    batch.append((case, pre, lines))
                if count > 500000:
                    stage.append([length + 1, count, "prefix limit"])
                    break
                raw = check_output(
                    [exe],
                    input="\n".join(" ".join(map(str, row)) for row in tasks),
                    text=True,
                )
                options = []
                for (case, base, paths), line in zip(
                    batch, raw.splitlines(), strict=True
                ):
                    it = iter(map(int, line.split()))
                    for a in it:
                        n, price = next(it), next(it)
                        path = [
                            e.graph(case)["root"],
                            *paths[a],
                            *[next(it) for _ in range(n - length - 1)],
                        ]
                        assert case[3] in path and e.travel(case, path)[k] == price
                        assert e.old.selections(
                            e.old.reading(
                                tag, e.old.spelling(e.graph(case), path, case[2])
                            )
                        )[0]
                        options.append([price - base, n, case, path])
                length += 1

                def bill(pair):
                    a, c = pair
                    return [max(a[0], c[0]), a[0] + c[0], a[1] + c[1], a, c]

                # One cheapest suffix per case suffices for prefix reachability.
                records = options
                temp = {}
                for u in options:
                    addr = (u[2], tuple(u[-1][: length + 1]))
                    if addr not in temp or u < temp[addr]:
                        temp[addr] = u
                options = list(temp.values())
                win = min(map(bill, winning(options, b, length)), default=None)
                values = {}
                if length >= last[0]:
                    for pair in winning(records, b, length):
                        z = bill(pair)
                        if z[1] not in values or z[2] < values[z[1]][2]:
                            values[z[1]] = z
                    best_length = b[2] + 1
                    for cost in sorted(values):
                        if values[cost][2] >= best_length:
                            del values[cost]
                        else:
                            best_length = values[cost][2]
                if length == last[0] + 1:
                    bycap = []
                    for cap in range(b[0] - (40 if tag == "late2" else 8), b[0] + 1):
                        z = min(
                            (
                                bill(pair)
                                for pair in winning(
                                    records, [cap, 2 * cap, b[2]], length
                                )
                            ),
                            key=lambda t: t[1:],
                            default=None,
                        )
                        bycap.append([cap, z])
                else:
                    bycap = []
                if length == 4 and tag == "late2":
                    for size in range(5):
                        cand = [bill(pair) for pair in winning(records, b, size)]
                        bycap.append(
                            [
                                "prefix",
                                size,
                                len(cand),
                                min(cand, key=lambda x: x[1:], default=None),
                            ]
                        )
                stage.append(
                    [length, count, len(options), win, sorted(values.values()), bycap]
                )
                if length == last[0] + 1 or not win:
                    break
            logs.append([tag, k, b, stage])
    return logs

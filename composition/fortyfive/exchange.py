from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortytwo.common import get as control
from ..thirtysix.common import get
from ..thirtythree.routes import e, earlier


def run(
    times,
    inputs,
    margin=40,
    directory="fortyfour",
    tight=False,
    fifth=None,
    *,
    depth=5,
    counters=3,
    prefix_limit=500000,
):
    """The optional prefix log uses the trailing counters of the selected C++ reader."""
    panel = earlier("exchange")["rows"]
    logs = []
    baseline = {tuple(row["case"]): row["base"] for row in panel}
    from functools import cache

    @cache
    def arcs(case):
        return list(e.edges(case))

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
        exe = e.build(d, "extend", Path(__file__).parents[1] / directory)
        for tag, k, b, z, short, opts, _, minimum in get("exchange"):
            if k == 1 and not tight or tag != "late1":
                continue
            if fifth is not None and k != 1:
                continue
            if tight and k == 0:
                continue
            last = (
                []
                if tight
                else next(
                    g[-1] for a, i, _, g in control("exchange") if a == tag and i == k
                )
            )
            target = 18 if k == 0 else 22
            b = [
                b[0] + margin,
                2 * (b[0] + margin),
                10000000,
            ]
            if k == 2:
                b = [296, 592, 10000000]
            if tight:
                b = [292, 584, 10000000] if k == 2 else [b[0], 2 * b[0], 10000000]
                target = 22 if k == 2 else 4
            table = e.blocks(tag)[0]
            options = opts
            stage = []
            length = 0
            if fifth is not None:
                target = depth
            while True:
                requests = {}
                for u, v in winning(options, b, length):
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
                if fifth is not None:
                    # Exhaust all nonbacktracking prefixes directly.
                    from collections import defaultdict

                    length = depth - 1
                    for case in requests:
                        succ = defaultdict(list)
                        for i, j, _ in arcs(case):
                            succ[i].append(j)
                        for _ in range(length):
                            requests[case] = {
                                (*s, j)
                                for s in requests[case]
                                for j in succ[s[-1]]
                                if len(s) < 2 or j != s[-2]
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
                    if fifth is not None:
                        adj = defaultdict(list)
                        for i, j, _ in arcs(case):
                            adj[i].append(j)
                    for seq in sorted(prefixes):
                        if fifth is not None:
                            lines.extend(
                                [*seq[1:], j] for j in adj[seq[-1]] if j != seq[-2]
                            )
                            continue
                        for i, j, _ in arcs(case):
                            if i == seq[-1] and (len(seq) < 2 or j != seq[-2]):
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
                            pre + b[0],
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
                if prefix_limit is not None and count > prefix_limit:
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
                    parts = list(map(int, line.split()))
                    it = iter(parts if fifth is None else parts[:-counters])
                    if fifth is not None:
                        fifth.append([case, len(paths), *parts[-counters:]])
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
                if length >= (1 if tight else 9 if margin > 8 else last[0]):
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
                if length >= 18:
                    bycap = []
                    for cap in range(b[0] - margin, b[0] + 1):
                        z = min(
                            (
                                bill(pair)
                                for pair in winning(
                                    records, [cap, 2 * cap, b[2]], length
                                )
                            ),
                            key=lambda t: (t[2], t[1]),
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
                inventory = []
                if length == target:
                    from collections import Counter

                    inventory = sorted(
                        Counter(
                            (max(a[0], z[0]), a[0] + z[0])
                            for a, z in winning(records, b, length)
                        ).items()
                    )
                stage.append(
                    [
                        length,
                        count,
                        len(options),
                        win,
                        sorted(values.values()),
                        bycap,
                        inventory,
                    ]
                )
                if length == target or not win:
                    break
            logs.append([tag, k, b, stage])
    return logs

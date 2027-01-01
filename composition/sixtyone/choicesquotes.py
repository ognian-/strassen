"""One physical square as ordered quotes before and after the board opening."""

from functools import cache
from itertools import combinations

from ..fortyseven.common import past
from ..sixty.choicesbase import emit
from ..sixty.choicescompiler import addresses


def batches(answers, paths, cell, labels, proof, when):
    # LX retains a matching together with a common opening on each pair.
    J = [i for i in range(8) if cell >> i & 1]
    priorities = {tuple(a[i] for i in J) for a in answers}
    pairs = proof[-1]
    late = []
    for a, b, q in pairs:
        choices = [a] + ([b] if a != b else [])
        assert q.bit_count() == 1
        late.append([(tuple(t), labels[q.bit_length() - 1]) for t in choices])
    single = [(a, b) for row in late for a, b in row]
    assert len(single) == len(priorities) and {a for a, _ in single} == priorities

    def code(rows, width):
        return [rows[k : k + width] for k in range(0, len(rows), width)]

    if when == "none":
        plan = [[(0, t)] for t in single]
    elif when == "early":
        plan = [list(zip((0, 3), r)) for r in code(single, 2)]
    elif when == "late":
        plan = [list(zip((0, 3), r)) for r in late]
    elif when == "both":
        plan = [list(enumerate(r)) for r in code(single, 4)]
    else:
        assert when == "staged"
        plan = [
            [(2 * i + j, t) for i, r in enumerate(block) for j, t in enumerate(r)]
            for block in code(late, 2)
        ]
    checked = []
    for slot in plan:
        bundles = []
        for corner, (a, batch) in slot:
            rows = [
                next(
                    word for word, value in paths[j] if word[0] == batch and value == v
                )
                for j, v in zip(J, a, strict=True)
            ]
            bundles.append([corner, a, batch, rows])
        for (u, _, b, _), (v, _, d, _) in combinations(bundles, 2):
            assert u != v
            if when == "late" or (when == "staged" and u // 2 == v // 2):
                assert b == d
        checked.append(bundles)
    return checked


def prices(answers, paths, report):
    labels = report["labels"]
    cert = dict(report["valid"])
    menus = []
    for when in ["none", "early", "late", "both", "staged"]:

        @cache
        def cover(rest, when=when):
            if not rest:
                return {0: (0, ())}
            z = {}
            for c, (_, m, _, _, pairs, _) in cert.items():
                if not c & rest & -rest or rest & c != c:
                    continue
                q = {
                    "none": m,
                    "early": (m + 1) // 2,
                    "late": pairs,
                    "both": (m + 3) // 4,
                    "staged": (pairs + 1) // 2,
                }[when]
                for n, (cost, shape) in cover(rest ^ c).items():
                    score = (m + cost, (c, *shape))
                    if q + n not in z or z[q + n] > score:
                        z[q + n] = score
            return z

        p = cover(255)
        cover.cache_clear()
        size = min(p)
        bill, shape = p[size]
        plan = [[c, batches(answers, paths, c, labels, cert[c], when)] for c in shape]
        assert sum(len(a) for c, a in plan) == size
        assert (
            sum(int(t[0] != 0) for c, a in plan for row in a for t in row)
            == bill - size
        )
        menus.append(
            [
                when,
                size,
                bill - size,
                shape,
                plan,
                sorted([n, k] for n, (k, _) in p.items()),
            ]
        )
    assert [r[1] for r in menus[:3]] == [
        report["plans"][1][1][0],
        report["plans"][1][2][0],
        report["late"][0],
    ]
    return menus


def reverse():
    # A full read at any one of these times is enough for the final repair.
    anchors = past(60, "choicesstops")["anchors"]
    rec = []
    for slot, _, R in anchors:
        safe = [i for i, r in enumerate(R["price"]) if r[2][2] == 1]
        assert safe == [3, 4, 6, 7]
        rec.append(
            [
                slot,
                safe,
                [(i, R["price"][i][-1]) for i in safe],
                list(combinations(safe, 2)),
            ]
        )
    return rec


def run():
    old = past(60, "choicescompiler")
    rows = addresses()
    actions = []
    for pos, (s, oldprice, w, x, y, allprices, blur) in enumerate(rows):
        prices4 = [r[0] for r in allprices]
        assert prices4 == [r[0] for r in old["scripts"][pos][5]]
        assert (x, y) == (56, 84)
        actions.append(
            [
                s,
                prices4,
                [[w[x + 1 - a], w[y + 1 - b]] for a in range(2) for b in range(2)],
                blur,
            ]
        )
    data = old["questions"]
    out = []
    paid = {}
    for ids, n, groups, allrows in data["groups"]:
        cases = []
        for i, report in enumerate(groups, 1):
            answers = [x for j, x, *_ in allrows if j <= i]
            paths = data["physical"][str(ids[0])][1]
            fits = prices(answers, paths, report)
            for k, _, _, shape, cert, _ in fits:
                # Replay on every labelled board, not only the common support.
                for j in ids:
                    other = data["physical"][str(j)][1]
                    for cell, plan in cert:
                        for slot in plan:
                            for q, a, b, rr in slot:
                                for t, v, h in zip(
                                    [d for d in range(8) if cell >> d & 1],
                                    a,
                                    rr,
                                    strict=True,
                                ):
                                    assert [h, v] in other[t] and h[0] == b
            cases.append(fits)
            for case, lo, hi, *_ in fits:
                paid[case, lo, hi] = [row[1][0] * (lo + hi) + hi for row in actions]
        out.append([ids, cases])
    return {
        "actions": actions,
        "panels": out,
        "totals": sorted(paid.items()),
        "backup": reverse(),
    }


if __name__ == "__main__":
    emit(run)

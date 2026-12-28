"""Immediate loss, advance warning and robustness on the 33-move frontier."""

from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory
from time import perf_counter

from sympy import Matrix, eye
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftysix import highroute as hr
from ..fiftysix._signed import setup
from ..fortyseven.common import past
from .allreturns import board, text
from .closing import compile_solver
from .redate import pivots


def at_wall(z, w):
    cut = (z & -z).bit_length() - 1
    assert cut >= 0 and cut not in w
    return tuple((x - 1 - cut) % 16 for x in w)


def unit(H):
    pick = pivots(H)
    if len(pick) != 30:
        return None
    if abs(Matrix([H[j] for j in pick]).det(method="domain-ge")) == 1:
        return pick
    if hermite_normal_form(Matrix(H).T) == eye(30):
        return list(range(len(H)))
    return None


def certify(rows, poss, lost=None):
    for w in poss:
        a = hr.trail(w, rows, 13)
        if a is None:
            continue
        take = [j for j in range(len(w)) if j != lost]
        success = unit([a[0][j] for j in take])
        if success is not None:
            return [w, [take[j] for j in success]]
    return None


def repeatable(rows, w, keep):
    z = (1 << 16) - 1
    for i in w:
        z &= ~(1 << i)
    w = at_wall(z, w)
    H = hr.trail(w, rows, 13)[0]
    take = [k for k in range(len(w)) if keep >> k & 1]
    if unit([H[j] for j in take]) is None:
        return None
    repeat = []
    for i in take:
        if unit([H[j] for j in take if i != j]) is None:
            repeat.append(i)
    return [w, take, repeat, len(take) + len(repeat)]


def interpret(lines, rows):
    doubles = []
    losses = defaultdict(list)
    branching = [defaultdict(list) for _ in range(2)]
    base = [[], []]
    audit = [{}, {}]
    which = 0
    for line in lines:
        tag, *values = line.split()
        a = list(map(int, values))
        if tag == "totals":
            count, mandatory, options, possible, price, hits = a
        elif tag == "pairs":
            checked, eligible = a
        elif tag == "two":
            doubles.append(at_wall(a[0], a[1:]))
        elif tag == "delay":
            delayed = a[0]
        elif tag == "hist":
            stats = a
        elif tag == "purchase":
            bill = repeatable(rows, a[1:], a[0])
        elif tag == "loss":
            lost, mask, *w = a
            losses[lost].append(at_wall(mask, w))
        elif tag == "limit":
            which, seam, *w = a
            audit[which]["seams"] = seam
            audit[which]["prefix"] = at_wall(seam, w)
        elif tag == "layers":
            audit[which]["states"] = a
        elif tag == "fork":
            policy, j, *w = a
            assert which == policy
            branching[policy][j].append(at_wall(seam, w))
        elif tag == "normal":
            policy, *w = a
            base[policy].append(at_wall(seam, w))
        elif tag == "extra":
            pass
        else:
            raise ValueError(tag)
    certified = [certify(rows, losses[j], j) for j in range(32)]
    anchor = certified[-1][0]
    # The first reading is zero. Test the final date first on this same
    # history. An independent legal crossing before the last move always
    # gives an alternative with the 32-move prefix.
    after = certify(rows, [(*anchor, j) for j in range(15)], 32)
    if after is None:
        after = certify(rows, [(*anchor[:-1], j, anchor[-1]) for j in range(15)], 32)
    for i, item in enumerate(audit):
        u = item["prefix"]
        result = []
        for j in range(len(u)):
            entry = certify(rows, branching[i][j], j)
            if entry is not None:
                scan = j + 1 - i
                assert entry[0][:scan] == u[:scan]
            result.append(entry)
        item["lost"] = result
        item["whole"] = certify(rows, base[i])
    return {
        "representatives": count,
        "mandatory": mandatory,
        "hist": stats,
        "extensions": options,
        "delay_binary": delayed,
        "pairs": [checked, eligible],
        "candidates": doubles,
        "protected": possible,
        "read_floor": price,
        "minimum_hits": hits,
        "purchases": bill,
        "known": certified,
        "last": after,
        "notification": audit,
    }


def robust(rows, candidates):
    for w in candidates:
        a = hr.trail(w, rows, 13)
        assert a
        H = a[0]
        if all(
            hermite_normal_form(Matrix(H[:j] + H[j + 1 :]).T) == eye(30)
            for j in range(len(w))
        ):
            return w
    return None


def native(folder, raw):
    f = Path(folder)
    exe = compile_solver(folder, "_calendar")
    source = f / "schedules.in"
    result = f / "leaves.txt"
    source.write_text(text(board(8)) + raw)
    reports = []
    for flag in ([], ["third"]):
        with source.open() as a, result.open("w") as b:
            check_call([exe, *flag], stdin=a, stdout=b)
        reports.append(result.read_text().splitlines())
    return reports


def run(times, inputs):
    rows = setup(8)[3]
    with TemporaryDirectory() as folder:
        root = Path(folder)
        exe = compile_solver(folder, "_highroute", Path(hr.__file__).parent)
        q = (13, 14, 33, 200_000_000)
        (root / "obs").write_text(text(board(8)) + text([q]))
        start = perf_counter()
        with (root / "obs").open() as a, (root / "all").open("w") as b:
            check_call([exe], stdin=a, stdout=b)
        times["all"] = perf_counter() - start
        raw = (root / "all").read_text()
        assert raw.splitlines()[-1] == "13 14 33 136906319 complete"
        first, second = native(folder, raw)
    return close(raw, first, second, rows)


def close(raw, first, second, rows):
    assert raw.splitlines()[-1] == "13 14 33 136906319 complete"
    data = interpret(second, rows)
    binary = interpret(first, rows)
    data["robust"] = robust(rows, data.pop("candidates"))
    binary.pop("candidates")
    data["binary"] = binary
    data["ordinary"] = certify(rows, [data["robust"][:33]])
    assert data["ordinary"] and data["delay_binary"] < 33
    data["census"] = sha256(raw.encode()).hexdigest()
    data["controls"] = []
    for k in (12, 14):
        W = past(56, "highroute")["integral"][str(k)]["word"]
        H = hr.trail(W, rows, k)[0]
        dates = unit(H)
        assert len(dates) == 30
        data["controls"].append([k, W, dates])
    assert all(data["known"]) and data["last"] and data["robust"]
    assert binary["protected"] == 0 and data["purchases"][-1] == data["read_floor"]
    assert all(all(case["lost"]) and case["whole"] for case in data["notification"])
    return data

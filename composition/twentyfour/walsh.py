"""An updated mixed parent and two possible mixed partners."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..twentythree import walsh as prev

x = prev.x


def circuits():
    lib = x.library()
    records = {}
    for mode in ("partner", "parent", "attain"):
        q = x.Program(16)
        if mode != "attain":
            dx = q.add(-1, 2)
            dy = q.add(-9, 10)
        r = q.add(1, 9)
        s = q.add(1, 10 if mode == "partner" else -9)
        u = q.add(r, -2 if mode == "attain" else dx)
        if mode == "partner":
            w = q.add(u, -s)
            plus = {0: r, 1: q.add(u, dy)}
            minus = {8: w}
            arms = (241, 241)
        elif mode == "attain":
            w = q.add(u, -10)
            plus = {0: r, 8: -w}
            minus = {0: s}
            arms = (241, 241)
        else:
            w = q.add(u, r)
            plus = {0: r, 8: q.add(w, dy)}
            minus = {0: s}
            arms = (161, 241)
        out = []
        for sign, env, j in ((1, plus, arms[0]), (-1, minus, arms[1])):
            arm = lib[j]
            mask = (1 << len(arm.p.ops)) - 1
            if 8 in env:
                mask ^= 1
            need = {
                abs(t) - 1
                for k, row in enumerate(arm.p.ops)
                if mask >> k & 1
                for t in row[:2]
                if t and abs(t) <= 8
            }
            for h in sorted(need):
                if h not in env:
                    env[h] = q.add(h + 1, sign * (h + 9))
            x.emit(q, arm, env, mask)
            out.extend(env[abs(k) - 1] * (1 if k > 0 else -1) for k in arm.p.outputs)
        q.outputs = [q.scale(t, 1) for t in out]
        q.check()
        records[mode] = dict(
            core=len(q.ops) - 16,
            ops=q.ops,
            outputs=q.outputs,
            ledger=q.ledger(),
            arms=arms,
        )
    return records


# A,h,B on the first arm, v,w on the second and k on the indicated arm.
# A string records only local term count and which components repeat.
TEMPLATES = [
    ("same chain", "A B Ah Ahk", "v w v v"),
    ("same fork", "A B Ah Ak", "v w v v"),
    ("same pair", "A B Ah Bk", "v w v w"),
    ("opposite pair", "A B Ah B", "v w v wk"),
    ("opposite fork", "A B Ah A", "v w v vk"),
    ("alternating", "A B Ah Ah", "v w v vk"),
    ("updated plus partner", "A B Ah AhB", "v w v vw"),
    ("updated plus parent", "A B Ah AAh", "v w v vv"),
    ("four roots", "A B C D", "v w u q"),
    ("one update", "A B Ah C", "v w v u"),
    ("one sum", "A B C AB", "v w u vw"),
]


def capacity(x, y, m):
    slots = {}
    seen = set()
    for j, v in enumerate(y):
        if v in seen:
            continue
        seen.add(v)
        active = [i for i in range(4) if y[i] == v]
        credits = [i for i in active if m >> i & 1]
        if not credits:
            slots["o" + v] = max(len(x[i]) + 1 for i in active)
        else:
            if min(len(x[i]) for i in credits) == 1:
                continue
            slots["l" + x[credits[0]]] = len(x[credits[0]])
    for i, v in enumerate(x):
        if len(v) > 1 and not m >> i & 1:
            slots["l" + v] = len(v)
    return int("".join(map(str, sorted(slots.values()))) or "0")


def projected_floor(cap):
    # Certified after scanning ALL scores through 29. Used provisionally
    # only to omit joins with unaffordable opposite arms.
    digits = list(map(int, str(cap))) if cap else []
    if len(digits) < 2:
        return 28 - len(digits)
    if len(digits) == 5 and max(digits) == 2:
        return 25
    return 28 - len(digits) - int(digits[-2] >= 3)


def specifications():
    for t, (_, a, b) in enumerate(TEMPLATES):
        for m in range(16):
            u, v = a.split(), b.split()
            yield [t, m, 51 + m.bit_count(), capacity(u, v, m), capacity(v, u, m)]


def scan(times):
    lib = x.library()
    names = sorted({w for b in lib for w in b.address})
    ids = {v: j for j, v in enumerate(names)}
    best = {}
    boundaries = 0
    start = perf_counter()
    for b in lib:
        for early, cross in x.boundaries(b.p):
            need = tuple(sorted(ids[w] for w in x.interface(b, cross)))
            best[need] = min(best.get(need, 99), x.tail(b, early, cross))
            boundaries += 1
    assert max(map(len, best)) <= 32
    times["suffixes"] = perf_counter() - start
    with TemporaryDirectory(prefix="xxiv-math-") as tmp:
        folder = Path(tmp)
        # Reuse the XIX producer parser and arm supplies. Enlarge the
        # coefficient range to include all signed consistency checks.
        prefix = (
            Path(prev.old.a.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("#ifdef XX_MIXED", 1)[0]
        )
        includes, setup = prefix.split("int main() {")
        (folder / "projection.h").write_text(includes.replace("17 * k", "41 * k"))
        (folder / "supply.h").write_text(setup)
        (folder / "walsh.cpp").write_text(
            Path(__file__).with_suffix(".cpp").read_text()
        )
        panel = folder / "inputs"
        with panel.open("w") as out:
            print(len(names), len(lib), len(best), file=out)
            for v in names:
                print(*v, file=out)
            for b in lib:
                print(len(b.deps), file=out)
                for w, deps in b.deps.items():
                    print(ids[w], deps, file=out)
            for row in specifications():
                print(*row, file=out)
            for req, t in sorted(best.items()):
                print(t, len(req), *req, file=out)
            for row in specifications():
                print(*(projected_floor(v) for v in row[3:]), file=out)
            # Known alternating witness at 56. This forces a positive
            # control inside both the projected and signed searches.
            for c in (509, 255):
                req = tuple(sorted(ids[w] for w in x.interface(lib[241], c)))
                print(len(req), *req, file=out)
        start = perf_counter()
        exe = prev.old.a.build(tmp, "walsh", folder)
        times["build"] = perf_counter() - start
        start = perf_counter()
        with panel.open() as inp:
            raw = check_output([exe], stdin=inp, text=True).splitlines()
        times["join"] = perf_counter() - start
    rows = [list(map(int, r.split())) for r in raw]
    library, minimum, *rest = rows
    counts = rest[-len(TEMPLATES) :]
    assert len(minimum) == 32 * len(TEMPLATES) and all(
        len(row) == 4 and row[-1] == 0 for row in counts
    )
    return dict(
        boundaries=boundaries,
        interfaces=len(best),
        producers=len(lib),
        labels=len(names),
        sets=library,
        models=TEMPLATES,
        caps=[
            [*r, *minimum[2 * i : 2 * i + 2]] for i, r in enumerate(specifications())
        ],
        projection=rest[: -len(TEMPLATES)],
        join=counts,
    )


def run(times, inputs):
    results = scan(times)
    results["examples"] = circuits()
    return results

"""Two exact shear parameters and a last-digit kernel in trial 186."""

from ..twentyfour.lifts import ARCHIVE, c, reduce_by
from .common import get


def family(row, pair, u, v, modulus):
    # Right-multiply the two A columns by [[1,u],[v,1]],
    # apply the inverse transpose to C, then normalize the A pivots.
    a, h, d = row[pair[0]]
    x, y, z = row[pair[1]]
    assert h == y
    inv = pow(1 - u * v, -1, modulus)
    ans = [tuple(tuple(t % modulus for t in z) for z in term) for term in row]
    for i, first, last in [
        (pair[0], [s + v * t for s, t in zip(a, x)], [s - u * t for s, t in zip(d, z)]),
        (pair[1], [u * s + t for s, t in zip(a, x)], [t - v * s for s, t in zip(d, z)]),
    ]:
        w = first[next(j for j, t in enumerate(row[i][0]) if t % 2)]
        ans[i] = (
            tuple(t * pow(w, -1, modulus) % modulus for t in first),
            h,
            tuple(t * w * inv % modulus for t in last),
        )
    return tuple(ans)


def pack(t):
    return sum(1 << j for j in t)


def first(recipe, target, fixed):
    t = c.representatives(c.SHAPE, recipe)
    system = c.digit(c.SHAPE, t, target, precision=1, fixed=fixed)
    assert system.verify(c.SHAPE, t, target)
    if system.dual is not None:
        return dict(dual=sorted(system.dual))
    return dict(kernel=c._normalize(system, recipe)[1])


def inspect(recipe, target, witness, control):
    exact = tuple(
        tuple(tuple(x - 64 if x == 63 else x for x in v) for v in g) for g in witness
    )
    assert tuple(c.replay(c.SHAPE, exact)) == tuple(target)
    pair = [i for i, g in enumerate(recipe) if g[1] == 1]
    assert len(pair) == 2
    dirs = control["kernel"]
    assert len(dirs) in (3, 4)
    tab = []
    for level in range(2, 7):
        mod = 1 << level
        bases = set()
        rows = set()
        live = check = 0
        # The obstruction of a last-bit deviation at level >=3 is
        # independent of the family point. Check it literally on each row.
        observed = set()
        for u in range(0, mod // 2, 2):
            for v in range(0, mod // 2, 2):
                t = family(exact, pair, u, v, mod)
                assert tuple(x % mod for x in c.replay(c.SHAPE, t)) == tuple(target)
                s = c.digit(c.SHAPE, t, target, precision=level - 1)
                origin, basis = c._normalize(s, recipe)
                assert not origin and set(c.span(basis)) == set(c.span(dirs))
                reduce = reduce_by(pack(v) for v in s.columns)
                passes = []
                for x in c.span(dirs):
                    y = s.change(t, dict.fromkeys(c.indices(x), 1))
                    y = tuple(tuple(tuple(a % mod for a in b) for b in g) for g in y)
                    assert y not in rows
                    rows.add(y)
                    delta = [a - b for a, b in zip(c.replay(c.SHAPE, y), target)]
                    assert all(a % mod == 0 for a in delta)
                    code = reduce(pack(i for i, d in enumerate(delta) if d // mod % 2))
                    if not code:
                        bases.add(y)
                        live += 1
                        passes.append(x)
                    check += 1
                observed.add(tuple(sorted(passes)))
        exact_fibre = {
            family(exact, pair, u, v, mod)
            for u in range(0, mod, 2)
            for v in range(0, mod, 2)
        }
        assert len(exact_fibre) == (mod // 2) ** 2 and bases == exact_fibre
        assert check == len(rows) == len(exact_fibre) * 2 ** (len(dirs) - 2)
        assert len(observed) == 1
        tab.append([level, check, live, next(iter(observed))])
    assert len({tuple(t[-1]) for t in tab}) == 1
    return dict(pair=pair, exact=exact, levels=tab)


def run(times, inputs):
    panel = get("lifts", ARCHIVE)
    old = get("lifts")["products"]
    out = {}
    for name in ("no_second", "presentation"):
        t = panel["products"]["cases"][name]
        target = c.bits(c.SHAPE, t["tensor"])
        tag = str(t["trial"])
        records = []
        for i, r in enumerate(t["recipes"]):
            recipe = tuple(map(tuple, r))
            a, d = [first(recipe, target, f) for f in (True, False)]
            if tag == "61" and "kernel" in d:
                row = c.representatives(c.SHAPE, recipe)
                s = c.digit(c.SHAPE, row, target)
                u, kernel = c._normalize(s, recipe)
                d["duals"] = []
                for x in c.span(kernel):
                    z = s.change(row, dict.fromkeys(c.indices(u ^ x), 1))
                    a2 = c.digit(c.SHAPE, z, target, precision=2)
                    assert a2.verify(c.SHAPE, z, target) and a2.dual
                    d["duals"].append(sorted(a2.dual))
            elif "kernel" in d:
                assert a["kernel"] == []
                m = inspect(recipe, target, old[tag][1][i]["witness"], d)
                assert [1] + [z[1] for z in m["levels"]] == old[tag][1][i]["counts"]
                d.update(m)
            else:
                assert "dual" in a
            records.append([a, d])
        out[tag] = records
    return out

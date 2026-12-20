"""Independent exact controls on Campaign XXV's six arithmetic panels."""

from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json
from math import comb, factorial, prod
from unittest import TestCase

from composition.campaign25 import ARCHIVE
from composition.twentyfive import fox, phase, recovery, walsh


def load(panel, archive=ARCHIVE):
    return json.loads((archive / (panel + ".json")).read_text())


def det(m):
    # Determinant by fraction-free condensation with explicit row signs.
    t = [list(r) for r in m]
    sign = last = 1
    for j in range(len(t) - 1):
        p = next((k for k in range(j, len(t)) if t[k][j]), None)
        if p is None:
            return 0
        if p != j:
            t[p], t[j] = t[j], t[p]
            sign = -sign
        row = t[j]
        for k, r in enumerate(t[j + 1 :], j + 1):
            t[k] = [(x * row[j] - r[j] * y) // last for x, y in zip(r, row)]
        last = row[j]
    return sign * t[-1][-1]


class Arithmetic(TestCase):
    def test_six_free(self):
        p = load("wires")
        t = p["search"]
        self.assertEqual(len(t["hits"]), 2020)
        self.assertEqual(
            sum(r[1] for r in t["records"]), sum(comb(32 + j, 32) for j in range(12))
        )
        self.assertEqual([r[-1] for r in t["records"]], [0] * 11 + [2020])
        self.assertEqual(len(p["union"]["checks"]), 521)
        self.assertEqual(p["union"]["ideals"], 7580)
        self.assertEqual(
            p["replay"]["checks"][0], [31214006798874, -307137285552300, 0]
        )
        for item in p["replay"]["detailed"]:
            line = t["hits"][item["index"]]
            c = line[1:7]
            terms = [[1, b - 1, a - b] for a, b in (t["types"][k] for k in line[7:])]
            rows = []
            for j in range(64):
                data = [1]
                for r in terms + [
                    [0, k, 0] if j >> i & 1 else [1, 16, 1] for i, k in enumerate(c)
                ]:
                    a = [0] * (len(data) + 2)
                    for k, v in enumerate(data):
                        for i, q in enumerate(r):
                            a[i + k] += v * q
                    data = a
                rows.append([sum(data), sum(data[:18])])
            self.assertEqual(rows, item["cells"])
            excess = [a - 2 * b for a, b in rows]
            self.assertEqual(
                [i for i, d in enumerate(excess) if d > 0], [1, 2, 4, 8, 16, 32]
            )
            self.assertEqual(item["flow"]["price"], 3)
            self.assertEqual(item["flow"]["box"], 2)
            self.assertLessEqual(max(item["allbounds"]), 0)
            self.assertEqual(item["union"], [[0, -5]] + [[1 << i, 1] for i in range(6)])

    def test_seven_mixed(self):
        q = load("wires")["seven"]
        self.assertEqual(q["failures"], 0)
        self.assertEqual(len(q["rows"]), 31657)
        self.assertEqual(
            [sum(r[j] for r in q["rows"]) for j in (7, 8)], [1557897, 210000]
        )
        # Include the single-coefficient edge and a strictly log-concave
        # background. The two extreme tests may succeed on different cuts.
        for g in q["rows"][::1178]:
            v = [q["types"][i] for i in g[:7]]
            for base in [[1], [comb(8, j) * 2**j for j in range(9)]]:
                mass = []
                for axis, others in [(0, v[1:]), (6, v[:-1])]:
                    table = []
                    for s in range(64):
                        p = list(base)
                        for i, (d, u, k) in enumerate(others):
                            r = [0, k, 0] if s >> i & 1 else [1, u, d]
                            p = [
                                sum(
                                    p[j - t] * x
                                    for t, x in enumerate(r)
                                    if 0 <= j - t < len(p)
                                )
                                for j in range(len(p) + 2)
                            ]
                        table.append(
                            [x - v[axis][0] * y for x, y in zip(p + [0], [0] + p)]
                        )
                    mass.append(list(zip(*table)))
                for a, b in zip(*mass):
                    self.assertTrue(
                        min(a[1:]) >= 0 or b[0] + sum(max(0, z) for z in b[1:-1]) <= 0
                    )

    def test_all_charts(self):
        p = load("recovery")
        self.assertEqual(len(p["compatible"]), 63)
        for m, g in enumerate(p["compatible"], 1):
            dirs = set()
            for j, chart in enumerate(p["charts"]):
                if m >> j & 1:
                    dirs.update(
                        product(*[[tuple(t) for t in axis[0]] for axis in chart[-1]])
                    )
            self.assertEqual(len(dirs), 6 * sum(g["shape"]))
            self.assertEqual(max(v.bit_count() for v, n in g["addresses"]), len(dirs))
            self.assertEqual(g["records"], 36**3 * m.bit_count())
        self.assertEqual(
            [z["prices"][0] for z in p["blocks"]],
            [[30, 4, 2, 1], [60, 6, 2, 1], [36, 4, 2, 1], [66, 6, 2, 1], [72, 7, 2, 1]],
        )
        for z in p["blocks"]:
            local = [[recovery.ROWS[j][k] for j, k in enumerate(q)] for q in z["words"]]
            table = [
                [
                    prod(comb(b, a) for u, v in zip(row, col) for a, b in zip(u, v))
                    for col in local
                ]
                for row in local
            ]
            for b, job in [(i, r[2]) for i, r in enumerate(z["separate"])] + [
                (1, z["fused"])
            ]:
                for labels, active, rows in job["programs"]:
                    for i, row in zip(labels, rows):
                        for j in labels:
                            self.assertEqual(
                                sum(t * table[k][j] for k, t in row), int(i == j)
                            )
                used = set()
                output = Counter()
                for state, h, y, code in job["ops"]:
                    names, active, _ = job["programs"][code]
                    for s in range(216) if job["alllevels"] else [h]:
                        dest = s if job["alllevels"] else y
                        self.assertNotIn((state, s), used)
                        used.add((state, s))
                        output.update((j, dest) for j in names)
                        threshold = b + sum(bool(j) for j in recovery.H[dest])
                        for r in active:
                            self.assertLessEqual(
                                sum(
                                    (5 + sum(w) + j) // 6
                                    for w, j in zip(local[r], recovery.H[s])
                                ),
                                threshold,
                            )
                self.assertEqual(len(used), job["slots"])
                self.assertEqual(set(output.values()), {1})
                self.assertEqual(len(output), 216 * len(local))

    def test_marked_clock(self):
        q = load("clocks")
        self.assertEqual([v["ranks"] for v in q["rank"]], [[3, 4, 6, 7], [4, 5, 7, 8]])
        self.assertEqual(q["first"]["map/sep/1"], [None, [[0, 0], [5, 10]]])
        self.assertEqual(len(q["compressed"]["five"]), 21)
        self.assertTrue(all(v[-1][0] > 0 for v in q["compressed"]["five"]))
        self.assertEqual(len(q["compressed"]["six"]), 7)
        for t, table in enumerate(q["rank"]):
            # Replace the analytic kernel with independent nonzero rationals
            # respecting only the duplicated columns and the physical bit.
            test = [
                [Fraction(19 + 5 * j + i, 37 + i) for j in (0, 1, 0, 1, 4, 5)]
                for i in range(7)
            ]
            if t:
                test.append([Fraction(1 + b) for b in q["bits"]])
            for job, mat in zip(
                table["maps"],
                [test, [[r[i] * r[j] for i, j in table["words"]] for r in test]],
            ):

                def expand(rows):
                    return {
                        (i, j): (
                            Fraction(1, 2)
                            if a == "half"
                            else 1
                            if a is None
                            else 1 / mat[a[0]][a[1]]
                        )
                        for i, j, a in rows
                    }

                L, M = map(expand, (job["L"], job["M"]))
                for i, row in enumerate(mat):
                    for j, v in enumerate(row):
                        self.assertEqual(
                            v
                            * sum(
                                L.get((i, k), 0) * M.get((j, k), 0)
                                for k in range(job["wire"])
                            ),
                            1,
                        )
            for _, _, d in table["minors"]:
                self.assertGreater(d[0] * d[1], 0)

    def test_fox_real(self):
        p = load("fox")
        self.assertEqual(p["tube"], load("fox", fox.f.ARCHIVE)["tube"])
        old = load("fox", phase.ARCHIVE)
        self.assertEqual(p["planes"], old["planes"])
        self.assertEqual(p["seven"], old["seven"])
        h = [v["plane"] for v in p["planes"]]
        for i, j, c in p["real"]:
            free = c["free"]
            a, b = c["centre"], c["r"]
            self.assertEqual(b, 2)
            v = fox.mv(a, h[i])
            w = fox.mv(a[9:], h[j])
            t = c["shift"]
            r = [fox.A * y + t * z for y, z in zip(a[3:9], w)]
            s = [fox.A * y + t * z for y, z in zip(a[12:], v)]
            diff = fox.x.forms(v + r + w + s, fox.x.panel()[0])[0]
            self.assertGreaterEqual(abs(diff[c["index"]]), c["gap"])
            self.assertGreater(c["gap"] * 10, c["scale"] ** 2)
            if j == 1:
                self.assertEqual(t, 5)
                self.assertGreater(min(v + r + w + s) * 100, c["scale"])
            else:
                self.assertLess(min(v + w), 0)
            F, J = fox.value(fox.system(h[i], h[j]), a)
            self.assertEqual(
                [fox.x.dot(row, diff) for row in fox.x.panel()[1]],
                [fox.A * y for y in F],
            )
            self.assertEqual(abs(det([[q[k] for k in free] for q in J])), c["den"])
            self.assertLess(c["beta"] + b * b * c["quadratic"], b * c["den"])
            self.assertLess(2 * b * c["quadratic"], c["den"])

    def test_fox_cones(self):
        p = load("fox")["cones"]
        self.assertEqual([len(a) for a in p["cycles"]], [6, 5, 3])
        self.assertEqual(len(p["faces"]), 7)
        for i, ids, c, low, hi in p["faces"]:
            self.assertGreater(low, 0)
            u = fox.mv((1, 2, 1), [p["rays"][i][j] for j in ids])
            w = fox.mv((3, 1, 1), p["rays"][2])
            M = fox.f.image(u) + fox.f.image(w)
            coords = fox.minors(u, w)
            self.assertGreater(fox.x.dot(c, coords), 0)
            # Omit an unrelated nonzero row and calculate each eleventh
            # minor separately, checking all Pluecker signs and normalizations.
            for k, (a, b) in enumerate(combinations(range(13), 2)):
                m = [
                    [z for j, z in enumerate(row) if j not in (a, b)] for row in M[:-1]
                ]
                self.assertEqual(det(m), (-1) ** (5 + a + b) * u[5] * coords[k])

    def test_fox_modular(self):
        report = load("fox")
        planes = [q["plane"] for q in report["planes"]]
        genuine = trivial = 0
        for row in report["modular"]:
            p = row["p"]
            i, j = row["pair"]
            for a, b, r, d, solution in row["drops"]:
                u = fox.mv(fox.points(p)[a], planes[i])
                w = fox.mv(fox.points(p)[b], planes[j])
                if not solution:
                    trivial += 1
                    self.assertEqual(d, r)
                    self.assertEqual(fox.f.rank([u, w], p), 1)
                    continue
                genuine += 1
                diff = fox.x.forms(
                    u + solution[:6] + w + solution[6:], fox.x.panel()[0]
                )[0]
                self.assertTrue(any(x % p for x in diff))
                self.assertEqual(
                    [fox.x.dot(a, diff) % p for a in fox.x.panel()[1]], [0] * 13
                )
        self.assertEqual((genuine, trivial), (407, 1))

    def test_jones(self):
        panel = load("phase")
        a = panel["jones"]
        self.assertEqual(
            [z["conflicts"]["number"] for z in a["solutions"]],
            [315, 331, 282, 287, 187, 5097, 7740],
        )
        self.assertEqual(a["solutions"][-1]["prefix"], [0, 3, 7, 10, 4])
        self.assertEqual(
            a["solutions"][-1]["regret"]["interval"], [57321 * panel["scale"]] * 2
        )
        q, v = phase.c.population(23023, 16)
        calibration = phase.c.batch(q + v)
        original = load("phase", phase.ARCHIVE)["jones"]
        for z in a["solutions"]:
            self.assertEqual(z["count"], factorial(9))
            lo, hi = z["window"]
            signs = panel["signs"]
            for k in range(lo, hi):
                step, i, j = a["pairs"][k // 28]
                t, s = divmod(k % 28, 4)
                p = original[str(step)]
                tab = p["tests"][f"{i}/{j}"]
                tie = tab["faces"][tab["samples"][t]][1][s + 1]
                ref = p["orders"][p["ties"][tie][1]]
                if not k % 28 or k == lo:
                    batch = phase.c.intervene(calibration, 3, step)
                w = phase.prev.weight(i, j, *signs[s])

                def value(order):
                    flags, work, records = batch
                    return phase.c.direct(
                        (
                            flags,
                            work,
                            [[x * w[u % 16] for x in r] for u, r in enumerate(records)],
                        ),
                        order,
                    )

                self.assertEqual(
                    value(z["order"]) - value(ref), sum(z["loss"][k - lo][1:])
                )

    def test_walsh_schedules(self):
        a = load("phase")["walsh"]
        for name, c, n in [("legacy", 536576, 6), ("extended", 815872, 12)]:
            p = a[name]["pooled"]
            self.assertEqual(c, p["conflicts"]["number"])
            self.assertEqual(c, sum(x & y == 0 for x, y in combinations(p["masks"], 2)))
            self.assertEqual(len(p["worst"]), n)
        self.assertEqual(a["extended"]["pooled"]["regret"]["ties"], [10])
        self.assertEqual(
            a["extended"]["pooled"]["regret"]["polynomial"], [6, 9, -8, -6]
        )
        for k, r in a["deterministic"].items():
            for _, ties, common, _, _ in r["faces"]:
                u = -1
                for m in ties:
                    u &= m
                self.assertEqual(bool(u), bool(common))

    def test_walsh_live(self):
        data = load("walsh")
        old = load("walsh", phase.ARCHIVE)
        self.assertEqual(
            data["predecessor"], {k: v for k, v in old.items() if k != "examples"}
        )
        self.assertEqual(data["sets"], [348332, 1571382553, 612072, 198552])
        self.assertEqual(data["join"][-2], sum(r[1] for r in data["signed"]))
        self.assertTrue(all(not r[-1] for r in data["signed"]))
        self.assertEqual(len(data["charges"]["attain"]), 2)
        ops = set()
        for name, p in data["examples"].items():
            code = walsh.literal(p)
            ops.add(code)
            self.assertTrue(all(k == 1 and not b for a, b, k in code[0][-16:]))
            rows = [[2 * int(i == j) for j in range(16)] for i in range(-1, 16)]

            def read(i):
                return [q if i > 0 else -q for q in rows[abs(i)]]

            for a, b, k in code[0]:
                if k < 0:
                    self.assertTrue(all(q % 2 == 0 for q in read(a)))
                rows.append(
                    [
                        ((x + y) << max(k, 0)) >> max(-k, 0)
                        for x, y in zip(read(a), read(b))
                    ]
                )
            for i, h in enumerate(code[1]):
                self.assertEqual(
                    read(h), [2 * (-1) ** (i & j).bit_count() for j in range(16)]
                )
        self.assertEqual(len(ops), 7)

    def test_regions(self):
        p = load("wires")["replay"]
        hist = Counter()
        for (mu, bound, k), (counts, low, top) in zip(
            p["checks"], p["families"], strict=True
        ):
            hist.update(dict(enumerate(counts, 7)))
            self.assertEqual(counts[0], 1)
            self.assertEqual(k, counts[1] if len(counts) > 1 else 0)
            self.assertTrue(0 < low <= mu)
            self.assertLessEqual(bound, 0)
            self.assertEqual(
                len({j for j in range(64) if any(i & j == j for i in top)}),
                6 + len(counts),
            )
        self.assertEqual(sum(hist.values()), 81769)
        self.assertEqual(hist[18], 1)

    def test_isolated_credited_sum(self):
        # A credited sum supplies a missing name even when the local
        # omission graph has no edges. The last raw sum is also needed by
        # the negative tail, so its producers are live despite the credit.
        x = walsh.x
        lib = x.library()
        raw = lib[114]
        live = {name for name, dep in raw.deps.items() if not dep & ~7}
        right = set(x.interface(raw, 1535))
        left = set(x.interface(lib[122], 2047))
        self.assertEqual(right - live, set())
        self.assertEqual(left - live, {(0, 0, 0, 0, 0, 2, 2, 0)})
        q = x.Program(16)
        m = [{i: i + 1 + 8 * side for i in range(8)} for side in range(2)]
        for row in m:
            x.emit(q, raw, row, 7)
        a, b, c = [q.add(i, i + 8) for i in (6, 7, 8)]
        s = q.add(a, b)
        t = q.add(s, c)
        plus = {5: a, 6: b, 7: c, 9: s, 10: t}
        self.assertEqual(len(plus), 5)
        out = []
        for k, r, env, sg in [(122, 2047, plus, 1), (114, 1535, {}, -1)]:
            arm = lib[k]
            for i in range(11):
                if r >> i & 1 and i not in env:
                    env[i] = q.add(m[0][i], sg * m[1][i])
            x.emit(q, arm, env, ((1 << len(arm.p.ops)) - 1) ^ 7)
            out.extend(env[abs(j) - 1] * (1 if j > 0 else -1) for j in arm.p.outputs)
        q.outputs = [q.scale(t, 1) for t in out]
        q.check()
        self.assertEqual(q.ledger()["charged"], 67 + 16)
        walsh.literal(dict(ops=q.ops, outputs=q.outputs))

    def test_jones_three_scenario_certificate(self):
        # Independent exact lower bound using time zero only. The first
        # run uses no rounded moments, no C++ and no archived optima.
        q, v = phase.c.population(23023, 16)
        flags, work, z = phase.c.intervene(phase.c.batch(q + v), 3, 0)
        final = 0
        for f in flags:
            final |= f

        def data(i, j, u, v):
            w = phase.prev.weight(i, j, u, v)
            batch = (
                flags,
                work,
                [[q * w[k % 16] for q in row] for k, row in enumerate(z)],
            )
            return batch, phase.prev.p.prices_from_groups(batch)

        _, edges = data(2, 8, -1, 1)
        full = (1 << 14) - 1
        tail = [0] * (full + 1)
        for s in reversed(range(full)):
            tail[s] = min(
                tail[s | 1 << j] + edges[j][s] for j in phase.c.j.indices(full ^ s)
            )

        def walk(s, dead, path, spent):
            if dead == final:
                yield path, spent - tail[0]
                return
            for j in phase.c.j.indices(full ^ s):
                t = s | 1 << j
                x = spent + edges[j][s]
                if x + tail[t] <= tail[0] + 57321:
                    yield from walk(t, dead | flags[j], path + [j], x)

        candidates = list(walk(0, 0, [], 0))
        self.assertEqual(len(candidates), 19)
        for rec in [(1, 9, 1, 1), (1, 1, -1, -1)]:
            batch, prices = data(*rec)
            bound = phase.prev.p.j.exact(14, prices)[0] + 57321
            candidates = [
                (p, x)
                for p, x in candidates
                if phase.c.direct(batch, p + sorted(set(range(14)) - set(p))) <= bound
            ]
        self.assertEqual(candidates, [([0, 3, 7, 10, 4], 57321)])

    def test_walsh_two_scenario_certificate(self):
        panel = load("phase")["walsh"]
        clocks = load("clocks")
        threshold = panel["extended"]["pooled"]["regret"]
        masks = []
        for t, sg in [(6, (1, 1)), (0, (1, -1))]:
            w = phase.prev.weight(1, 9, *sg)
            scores = [phase.old.plane(w, x) for name, sw, x in panel["bank"]]
            ref = min(
                scores, key=lambda r: phase.bounds(phase.reduced(r, t), clocks)[1]
            )
            loss = [phase.reduced(phase.old.sub(v, ref), t) for v in scores]
            if t == 6:
                self.assertEqual(list(loss[10]), threshold["polynomial"])
            masks.append(
                sum(
                    1 << j
                    for j, y in enumerate(loss)
                    if phase.bounds(y, clocks)[0] > threshold["interval"][1]
                )
            )
        self.assertEqual(masks, [3039, 1007])
        self.assertEqual(masks[0] | masks[1], 4095 - 1024)

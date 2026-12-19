"""Campaign XI. Challenge the exclusions with known covers and replay the certificates."""

import json
from collections import Counter
from fractions import Fraction as Q
from itertools import product
from math import comb, factorial
from random import Random
from string import ascii_lowercase
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest import TestCase

from composition.campaign10 import ARCHIVE as TEN
from composition.campaign11 import ARCHIVE
from composition.eleven import compiler, digits, execution, fox, matrix, transport, walsh
from composition.geometry import basis, outer
from composition.rdic_fox_pilot import observations, select
from test_composition8 import check
from test_composition10 import cpp


def saved(k, folder=ARCHIVE):
    return json.loads((folder / (k + ".json")).read_text())


class MatrixTests(TestCase):
    def test_known_covers(self):
        driver = r"""
#define XI_PROJECT_LIBRARY
#include "../eleven/project.cpp"
#define FAST_LIBRARY
#include "../eleven/fast.cpp"
int main(){
  int n;
  Results run;
  run.host=0;
  Survey s;
  while(std::cin>>n){
    Tensor t(n);
    for(int i=0;i<n;++i)for(int j=0;j<3;j++)
      std::cin>>s.a[i][j],t[i][j]=s.a[i][j];
    for(int i=0;i<3;i++){
      Cut &c=s.c[i];
      c.cache.assign(1<<n,0);
      for(U &v:c.slot)v=0;
      for(int k=0;k<n;k++){
        c.companion[k]=outer(t[k][(i+1)%3],t[k][(i+2)%3]);
        for(int j=0;j<9;j++)c.slot[j]|=((t[k][i]>>j)&1)<<k;
      }
    }
    U mask=(1u<<n)-1;
    Probe p(s.c[0],s.c[0].basis(mask));
    auto before=planes;
    int a=reason(p);
    int b=n==12?s.process(mask,9):0;
    bool projected=run.screen(project(t,1,t[0][1]),n-1);
    std::cout<<a<<" "<<b<<" "<<projected<<" "<<(planes-before)<<"\n";
  }
}
"""
        rng = Random(1111)
        data = []
        for n in (10, 11, 12):
            while sum(v[0] == n for v in data) < 30:
                terms = [tuple(rng.randrange(1, 1 << (n - 3)) for _ in range(3)) for _ in range(n)]
                if len(basis(x[0] for x in terms)) != n - 3:
                    continue
                if any(len(basis(outer(x[i], x[i - 1], 9) for x in terms)) != n for i in range(3)):
                    continue
                data.append([n, *sum(terms, ())])
        probes = 0
        for line in cpp(driver, data):
            a, b, c, count = map(int, line.split())
            self.assertEqual((a, b, c), (0, 0, 1))
            probes += bool(count)
        self.assertGreater(probes, 60)

    def test_projection_replay(self):
        hosts = [(k, matrix.encode(h)) for k, h in matrix.variants()]
        data = {k: {} for k, h in hosts}
        for j in (3, 4):
            data[hosts[j][0]] = {"7": [3763405]}
        text, index = matrix.batch(hosts, data, 3763405 % 13)
        with TemporaryDirectory() as d:
            exe = matrix.build(d, "project")
            rows = check_output([exe], input=text, text=True).splitlines()
        result, work = matrix.summarize(rows, index)
        self.assertTrue(work["cross_host"])
        for counts, missing, examples in result.values():
            self.assertFalse(missing)
            self.assertEqual((counts["empty"], counts[5]), (1, 1))
            self.assertGreater(examples[5][-1], 127)

    def test_coverage(self):
        strata, sample, full, proj = map(saved, ("strata", "sample", "matrix", "projection"))
        total = Counter()
        self.assertEqual(len(full), 13)
        for k, r in strata.items():
            n = Counter()
            for code, v in r["ranks"].items():
                n[code[-1]] += v
            self.assertEqual(sum(n.values()), comb(23, 13))
            total.update(n)
            p = sample[k]
            self.assertEqual(p["span"] + p["lines"] + len(p["pending"]), 256)
            for rank, group in full[k].items():
                pending = group["pending"]
                self.assertEqual(len(set(pending)), len(pending))
                self.assertTrue(all(m.bit_count() == 13 and 0 < m < 1 << 23 for m in pending))
                self.assertEqual(
                    sum(group[j] for j in ("span", "lines", "internal", "pairs")) + len(pending),
                    n[rank],
                )
                if pending:
                    panel = proj["nine" if rank == "9" else "lower"]["hosts"][k][rank]
                    self.assertEqual(sum(panel["reasons"]), len(pending))
                    self.assertFalse(panel["open"])
            self.assertEqual(sum(proj["control"]["hosts"][k]["9"]["reasons"]), 256)
        self.assertEqual(total, {"7": 5, "8": 166999, "9": 14705854})


class CircuitTests(TestCase):
    def test_compiler(self):
        table = saved("compiler")
        for name, h in matrix.variants():
            row = table[name]
            self.assertEqual(compiler.f.verify(row["stages"]), row["price"])
            self.assertLessEqual(row["price"], min(row["signed"], row["previous"]))
            for (pair, v), (slots, terms, cost), control in zip(
                compiler.flips(h), row["edits"], row["edit_signed"], strict=True
            ):
                self.assertEqual(slots, list(pair))
                self.assertEqual(terms, json.loads(json.dumps([v[i] for i in pair])))
                self.assertLessEqual(cost, control)
            best = row["best_edit"]
            if best:
                self.assertEqual(best["price"], min(x[-1] for x in row["edits"]))
                self.assertEqual(compiler.f.verify(best["stages"]), best["price"])
            for s in row["stages"]:
                self.assertTrue(all(gap >= 0 for v, gap in s["forbid"]))
        self.assertEqual(table["smirnov-2"]["best_edit"]["price"], 70)
        self.assertEqual(sum(len(r["edits"]) for r in table.values()), 124)

    def test_walsh(self):
        n = 0
        with TemporaryDirectory() as d:
            cuts = walsh.x.build(d, "cuts")
            for (cfg, size), row in zip(walsh.configurations(), saved("walsh"), strict=True):
                tree, roots, setup, moves = cfg
                self.assertEqual(
                    len(set(walsh.w.p.clades(tree)) - set(walsh.w.p.clades(walsh.w.T))), 2
                )
                self.assertEqual(row["orbit"], size)
                self.assertEqual(sum(row["lower"].values()), 2048)
                self.assertEqual(row["audited"], len(row["cuts"]))
                self.assertFalse(row["open"])
                check(self, row["best_live"])
                keys = row["pending"]
                self.assertEqual(len(keys), sum(v for k, v in row["lower"].items() if int(k) <= 55))
                query = [(roots[-1], len(moves), len(keys), 56 - setup, 0), *moves]
                for z in keys:
                    v, key = row["cuts"][str(z)]
                    self.assertGreaterEqual(v + setup, 56)
                    query.append([z ^ j for j in walsh.w.CODE] + [key])
                output = check_output(
                    [cuts], input="".join(" ".join(map(str, v)) + "\n" for v in query), text=True
                )
                self.assertEqual(
                    [list(map(int, s.split())) for s in output.splitlines()],
                    [row["cuts"][str(z)] for z in keys],
                )
                n += size * 2048
        self.assertEqual(n, 589824)

    def test_sharing(self):
        rows = saved("sharing")
        self.assertEqual(sum(sum(r["counts"].values()) for r in rows), 350457)
        for r in rows:
            self.assertEqual(min(map(int, r["counts"])), 8)
            self.assertGreaterEqual(r["best"], 56)
            if r["circuit"]:
                check(self, dict(r["circuit"], order=list(range(16))))
        self.assertEqual(min(r["best"] for r in rows), 56)


class TransportTests(TestCase):
    def test_sections(self):
        points = [
            transport.t.atom_mask(transport.t.SHAPE, z) for z in product(range(1, 16), repeat=3)
        ]
        data = saved("transport")
        for key, row in saved("transport", TEN).items():
            cols, spaces, edges = transport.data(row)
            result = data[key]
            if not row["flat"]:
                self.assertEqual(sum(map(len, result["lost"])), 4)
                for c, frame, loss in zip(cols, result["frames"], result["lost"]):
                    self.assertTrue(all(not transport.dot(v, c) for v in frame + loss))
                    self.assertEqual(
                        [transport.dot(v, result["projection"]) for v in frame + loss],
                        [1 << i for i in range(17)] + [0] * len(loss),
                    )
                continue
            opts = [
                {
                    x
                    for x in points
                    if transport.t.pair(row["reading"], x) and not transport.dot(x, c)
                }
                for c in cols
            ]
            self.assertEqual(list(map(len, opts)), result["choices"])
            pair = result["minimal"]
            self.assertEqual(len(pair), 2)

            def fits(e, v):
                i, j = e
                return v[i] == v[j] or (v[i] not in opts[j] and v[j] not in opts[i])

            def feasible(es):
                ids = sorted({i for e in es for i in e})
                return any(
                    all(fits(e, dict(zip(ids, v))) for e in es)
                    for v in product(*(opts[i] for i in ids))
                )

            self.assertTrue(all(feasible([e]) for e in edges))
            self.assertFalse(feasible(pair))
            example = result["example"]
            self.assertGreater(example["dimension"], result["ambient"])
            frames = example["frames"]
            for i, j in example["edges"]:
                f = transport.t.mapper(frames[i], frames[j])
                self.assertTrue(all(f(x) == x for x in edges[i, j]))
                self.assertEqual(f(example["section"][i]), example["section"][j])


class ExecutionTests(TestCase):
    def test_heldout(self):
        x = execution.x
        graph, roots, _ = x.graph()
        seen = set()
        for row in saved("execution"):
            rng = Random(row["seed"])
            trial = [execution.population(rng, row["group"], row["width"]) for _ in range(80)]
            self.assertFalse(seen.intersection(trial))
            seen.update(trial)
            self.assertEqual(tuple(row["orders"]["frozen"]), x.FROZEN)
            truth = [not any(x.constraints(v)) for v in trial[16:]]
            self.assertEqual(sum(truth), row["hits"])
            for name, order in row["orders"].items():
                envs = (dict(zip(ascii_lowercase, v)) for v in trial[16:])
                checks = [x.replay(graph, roots, e, order) for e in envs]
                self.assertEqual([v for v, n in checks], truth)
                self.assertEqual(sum(n for v, n in checks), row["costs"][name]["nodes"])
        self.assertEqual(len(seen), 24 * 80)

    def test_forward(self):
        hits = Counter()
        for r in saved("primes"):
            self.assertIn(r["start"], (400, 432))
            for key, s in r["selected"].items():
                self.assertEqual(len(set(s["constants"])), 16)
                self.assertLessEqual(s["hits"], r["oracle"])
                hits[key] += s["hits"]
        self.assertEqual(hits, dict(frozen=388, single=378, pair=368, union=378, spectral=125))


class IncidenceTests(TestCase):
    def test_filtration_and_words(self):
        cases = {str(r["centre"]): r for r in saved("digits", TEN)["complexes"]}
        for k, r in saved("digits").items():
            original = cases[k]
            cols = list(zip(*select(observations(original["loops"]), digits.BASES)))
            for threshold, faces, rank, kernel, survivors in r["filtration"]:
                self.assertEqual(rank + faces, r["unfilled"])
                self.assertEqual(rank - kernel, r["full"][3])
                self.assertEqual(survivors, len(cols))
            self.assertEqual(sum(v["count"] for v in r["deleted"]), r["full"][0])
            self.assertEqual([v["result"] for v in r["deleted"]], [r["full"][2:]])
            for m in r["markings"]:
                self.assertEqual(
                    [j for j, i in enumerate(m["marks"], 1) if any(cols[i - 1])], m["nonzero"]
                )
                self.assertTrue(m["nonzero"])
                self.assertEqual(len(m["control"]), 14)
                for w in m["control"]:
                    for v in zip(*cols):
                        self.assertEqual(sum(v[abs(i) - 1] * (1 if i > 0 else -1) for i in w), 0)
                self.assertTrue(set(m["marks"]).isdisjoint(map(abs, m["word"])))
        self.assertEqual(saved("digits")["3085553"]["drop_source"]["10"][-1], [4])

    def test_lifts(self):
        cases = {str(r["centre"]): r for r in saved("digits", TEN)["complexes"]}
        total = 0
        for k, rec in saved("rdic").items():
            charts = observations(cases[k]["loops"])
            self.assertEqual(len(rec["flags"]), 63)
            states = {}
            for v in rec["flags"]:
                s = tuple(v["bases"])
                rows = select(charts, s)
                constraints = []
                for i, group in enumerate(v["extend"], 1):
                    constraints.extend(group)
                    self.assertEqual(len(constraints), len(basis(constraints)))
                    states[s, i] = list(constraints)
                for w in v["witnesses"]:
                    d = 2 ** (w["k"] - 1)
                    dual = [
                        sum(a * b for a, b in zip(w["dual"], c, strict=True)) for c in zip(*rows)
                    ]
                    self.assertTrue(all(x % d == 0 for x in dual))
                    self.assertEqual(digits.parity([x // d for x in dual]), w["functional"])
                    self.assertEqual((w["direction"] & w["functional"]).bit_count() % 2, 1)
            for bad in rec["failures"]:
                total += 1
                s, b = tuple(bad["before"]), (bad["extra"],)
                full = tuple(sorted(s + b))
                self.assertEqual(bad["gap"], [0, 0, 1])
                self.assertEqual(len(states[full, 3]), len(basis(states[s, 3] + states[b, 3])) + 1)
                for bases, x in ((s, bad["first_mod8"]), (b, bad["second_mod8"])):
                    self.assertEqual([a % 4 for a in x], bad["joint_mod4"])
                    for row in select(charts, bases):
                        self.assertFalse(sum(a * c for a, c in zip(x, row)) % 8)
                h = digits.parity(bad["joint_mod4"])
                self.assertTrue(any((h & u).bit_count() % 2 for u in states[full, 3]))
        self.assertEqual(total, 32)


class FoxTests(TestCase):
    def test_poles(self):
        a = saved("fox")
        for row in a["transfer"].values():
            for n, (direct, continued) in enumerate(row["rows"], 1):
                expected = Q(3, 16) ** n * sum(e**n for e in row["positive"])
                self.assertEqual(expected, Q(continued))
                self.assertEqual(expected, (-1) ** n * factorial(n) * Q(direct))
        self.assertEqual(a["clocks"][0]["half_shared"][0], "-5")
        self.assertEqual(a["clocks"][0]["half_independent"][0], "-7")
        self.assertEqual(len(a["products"]), 28)
        self.assertEqual(sum(bool(r["half_gap"]) for r in a["products"].values()), 21)
        tiny = a["products"]["walsh2*walsh2"]["half_gap"]
        self.assertEqual([tiny[str(i)][0] for i in (1, 2)], ["2", "-1"])
        cases = a["jets"]["cases"]
        self.assertEqual(cases[6]["residue"], {"L": "1"})
        self.assertEqual(cases[7]["residue"], {"1": "-1"})
        self.assertEqual(cases[8]["residue"], {})
        self.assertEqual(cases[9]["coefficients"], cases[1]["coefficients"])
        self.assertEqual(fox.jets({})["work"], a["jets"]["work"])

    def test_bounded_inverse(self):
        for row in saved("fox")["pascal"]:
            n = row["row"]
            labels = [i.bit_count() + (n - i).bit_count() - n.bit_count() for i in range(n + 1)]
            self.assertEqual(labels, row["labels"])
            i, j = row["indistinguishable_swap"]
            self.assertNotEqual(labels[i], labels[j])
            for key, item in row["channels"].items():
                bound = row["bound"]
                self.assertEqual(item["unique"], [labels.count(i) for i in range(bound + 1)])
                h = item["alternative"]
                self.assertEqual(sum(h), n + 1)
                if key == "mass":
                    data = [sum(v * Q(x) ** j for j, v in enumerate(h)) for x in row["q"]]
                else:
                    rate = Q(3, 16) if key == "clock" else 1
                    data = [
                        sum(v * (rate * j) ** p for j, v in enumerate(h))
                        for p in range(1, bound + 1)
                    ]
                gap = max(abs(x - Q(y, item["scale"])) for x, y in zip(data, item["data"]))
                self.assertLess(Q(item["unique_radius"]), gap)
                self.assertEqual(gap, Q(item["tie_radius"]))
                self.assertGreater(Q(item["excluded_first"]) - gap, Q(item["upper_first"]))

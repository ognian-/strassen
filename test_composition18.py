"""Campaign XVIII controls, independent counts and original problem replays."""

import json
from collections import Counter, deque
from itertools import combinations, product
from math import comb, gcd
from random import Random
from unittest import TestCase
from shutil import which
from composition.campaign18 import ARCHIVE, PANELS
from composition.campaign17 import ARCHIVE as XVII
from composition.eighteen import (
    matrix,
    compiler,
    walsh,
    execution,
    rdic,
    union,
    fox,
    wires,
    trees,
    schedules,
    comparisons,
    profiles,
    variations,
    transport,
)
from composition.seventeen import digits
from test_composition10 import cpp


def read(name, where=ARCHIVE):
    return json.loads((where / (name + ".json")).read_text())


class Windows(TestCase):
    def test_population(self):
        q = read("population")
        self.assertEqual(matrix.population({}, ARCHIVE), q)
        stats = Counter()
        for k, r in read("matrix").items():
            for tag, rank in [("low", 8), ("high", 9)]:
                self.assertEqual([x[0] for x in r[tag]], q[k][tag])
                self.assertTrue(all(x[0].bit_count() == 14 and x[1] == rank for x in r[tag]))
                stats.update((rank, x[2]) for x in r[tag])
            self.assertFalse(set(q[k]["low"]) & set(q[k]["high"]))
        self.assertEqual(stats, {(8, 2): 20263, (8, 4): 2755, (9, 2): 1163, (9, 4): 1})
        self.assertEqual(13 * comb(23, 14), 10599288 + sum(stats.values()))

    def test_unindexed_replay(self):
        panel = read("matrix")
        jobs = []
        for k, d in panel.items():
            samples = [next(v[0] for v in d[t] if v[2] == 2) for t in ("low", "high") if d[t]]
            jobs.append((k, samples))
        ref = matrix.survey("project", jobs, {}, 4, matrix.HERE.parent / "twelve")
        for k, ids in jobs:
            self.assertEqual(
                [(int(v.split()[0]), int(v.split()[2])) for v in ref[k]], [(m, 2) for m in ids]
            )

    def test_projected_catalogue(self):
        # Directly rebuild W/<v> and exhaust each extension without rank filters.
        driver = r"""
#define XVIII_LIBRARY
#include "../eighteen/matrix.cpp"
int main(){
 U v;while(std::cin>>v){
  Space s({},0);unsigned long long x;
  for(int i=0;i<8;i++){std::cin>>x;
   Matrix t=reduce(x,s.piv);
   if(t){s.piv.push_back(t);std::sort(s.piv.rbegin(),s.piv.rend());}
  }
  if(s.rank()!=8)continue;
  Index q(s,false);Totals stats;
  bool got=q.allows(v,stats);
  std::vector<Matrix> p;
  for(auto a:s.piv){
   Matrix y=reduce(a^outer(v,(a>>(9*__builtin_ctz(v)))&511),p);
   if(y){p.push_back(y);std::sort(p.rbegin(),p.rend());}
  }
  Matrix w[256]={};Basis in;std::map<Matrix,Family> f;
  if(p.size()<8){assert(got);continue;}
  for(int i=0;i<8;i++)for(int j=0;j<1<<i;j++){
   int u=j+(1<<i);w[u]=w[j]^p[i];if(one(w[u]))in.add(u);
  }
  for(U i=1;i<256;i++)if(mrank(w[i])==2&&outside(in,i))catalogue(w[i],i,p,f,in);
  bool ok=in.rank>=4;
  for(auto &[key,a]:f)if(!ok){
   auto t=p;t.push_back(key);std::sort(t.rbegin(),t.rend());
   Counts c;ok=fits(t,c);
  }
  std::cout<<got<<" "<<ok<<"\n";
 }
}
"""
        rng = Random(1802)

        def point():
            a, b = rng.randrange(1, 64), rng.randrange(1, 64)
            return sum(b << (9 * i) for i in range(6) if a >> i & 1)

        cases = []
        for _ in range(130):
            extra = [point() for i in range(rng.randint(2, 6))]
            cases.append([rng.randrange(1, 64), *(point() ^ rng.choice(extra) for j in range(8))])
        out = Counter(cpp(driver, cases))
        self.assertEqual(set(out), {"0 0", "1 1"})

    def test_internal(self):
        data = read("internal")
        self.assertEqual(
            Counter(x[-1] for rows in data.values() for x in rows), {1: 198, 3: 93, 6: 468, 8: 135}
        )
        for k, v in data.items():
            self.assertTrue(all(r[4] >= 5 and (r[6] > 12 or r[-1] == 1) for r in v))


class Arithmetic(TestCase):
    def test_descent(self):
        r = read("fox")
        self.assertEqual(r["sizes"], [256, 32, 16, 8, 1])
        self.assertEqual(gcd(*[row[-1] for row in r["orders"]]), 1)
        if which("sage"):
            self.assertEqual(fox.run({}, ARCHIVE), r)

    def test_curve_remainder(self):
        from composition.seventeen.fox import block

        for a, c, t in product(range(-4, 5), repeat=3):
            b = 2 * t * t - (c + 7) * t + 6
            x, z, y = block(a, b, c, 1)
            self.assertEqual(
                x + 2 * t * z + y * t * t,
                4 * (4 * t**5 - 27 * t**4 + 84 * t**3 - 162 * t**2 + 156 * t - 27),
            )

    def test_boxes(self):
        for r in read("wires"):
            params = r["profiles"]
            self.assertEqual(
                [list(wires.w.profile(wires.partition(h))) for h in r["shapes"]], params
            )
            cells = wires.w.layer_data([(*q, 1) for q in params])
            self.assertEqual(len(cells), 4)
            for i, card in enumerate([1, 2, 2, 4, 3]):
                allowed = [
                    p
                    for k, p in cells.items()
                    if [sum(k) == 0, not k[-1], not k[-2], True, sum(k) < 2][i]
                ]
                self.assertEqual(len(allowed), card)
                n = sum(map(sum, allowed))
                k = sum(sum(p[: r["n"] + 1]) for p in allowed)
                self.assertEqual([n, k, n - 2 * k, (n + k - 1) // k], r["counts"][i])
                self.assertEqual((n + k - 1) // k, 2 + (i == 4))

    def test_triples(self):
        panel = read("digits")
        self.assertEqual(sum(r[2] for r in panel["transitions"]), comb(panel["limit"] - 1, 3))
        self.assertEqual(panel["strict"], 765741343)
        for loops, f in digits.controls():

            def arrival(extra):
                return digits.arrival(
                    [v for b in (*digits.u.BASES, *extra) for v in digits.u.observe(loops, b)], f
                )

            for i, j, n, *bs in panel["transitions"]:
                if i > j:
                    self.assertEqual((min(map(arrival, combinations(bs, 2))), arrival(bs)), (i, j))

    def test_identities(self):
        source = {c["centre"]: c["loops"] for c in rdic.u.charts()}
        for r in read("rdic"):
            self.assertNotEqual(r["centre"], 3070663)
            counts = r["counts"]
            self.assertEqual(counts.get("outside", 0), len(r["proofs"]) + counts.get("reused", 0))
            loops = source[r["centre"]]
            for c in r["proofs"]:
                obs = {b: rdic.u.observe(loops, b) for b in {*rdic.u.BASES, c["base"]}}
                rdic.verify(c, obs)
                level = r["level"]
                chosen = [rdic.u.BASES[j] for j in rdic.indices(c["mask"])] + [c["base"]]
                sep = rdic.basis(
                    w for b in chosen for w in rdic.u.flags(rdic.u.reduce_flags(obs[b]))[level - 1]
                )
                self.assertTrue(rdic.prev.outside(rdic.basis(sep + r["fitted"]), c["functional"]))

    def test_demand(self):
        masks = [0, 5, 1, 7, 9, 7, 255]
        old = read("union", union.ARCHIVE)
        source = {c["centre"]: c["loops"] for c in union.u.charts()}
        for p in old["panels"][::36]:
            loops = source[p["centre"]]
            obs = [union.u.observe(loops, b) for b in (*union.u.BASES, *p["extra"])]
            for j, (value, n) in enumerate(union.stream(obs, p["level"], len(loops), masks)):
                m = masks[j]
                self.assertEqual(
                    n, sum(any(k & t == k for t in masks[: j + 1]) for k in range(1, 256))
                )
                self.assertEqual(
                    value, 0 if m & p["neutral"] else sum(x for k, x in p["terms"] if k & m == k)
                )


class Programs(TestCase):
    def test_curves(self):
        r = read("compiler")
        self.assertEqual(r["curves"], read("compiler", XVII)["curves"])
        self.assertFalse(r["core"]["gains"])
        self.assertEqual(len(compiler.alphabet(9)), 2 * comb(9, 2) + 4 * comb(9, 3))
        rng = Random(1801)
        for q in r["programs"] + [r["example"]]:
            x, y = ([rng.randrange(-12, 13) for i in range(9)] for _ in range(2))
            self.assertEqual(
                compiler.prev.execute(q, x, y),
                [
                    sum(x[i // 3 * 3 + k] * y[3 * k + i % 3] for k in range(3))
                    for i in range(9)
                    if q["mask"] >> i & 1
                ],
            )
            self.assertEqual(q["products"] + q["adds"], len(q["ops"]))

    def test_walsh(self):
        r = read("walsh")
        self.assertEqual((r["best"], r["strong"]), (27, 30))
        for kind, n in [("ordinary", 56), ("chain", 59)]:
            p = walsh.x.Program(16)
            p.ops = r[kind]["ops"]
            p.outputs = r[kind]["outputs"]
            p.check()
            self.assertEqual(len(p.ops), n + 16)

    def test_tree_median(self):
        p = read("trees")
        self.assertEqual(p["intrinsic"][-1], [5, 15, 180, 0, 0])
        self.assertEqual(sum(sum(row["common"]) for row in p["groups"]), 0)
        r = p["groups"][256]
        masks = next(m for h, x, m in trees.cases() if (h, x) == (r["shape"], r["first"]))

        def distances(v):
            d = {v: 0}
            todo = deque([v])
            while todo:
                a = todo.popleft()
                for m in masks:
                    if a & m in (0, m):
                        b = min(a ^ m, 65535 ^ a ^ m)
                        if b not in d:
                            d[b] = d[a] + 1
                            todo.append(b)
            return d

        a, b = distances(0), distances(r["first"])
        self.assertEqual(len(a), 32768)
        for q, c in zip(r["targets"], r["prices"]):
            d = distances(q)
            self.assertEqual((q ^ r["first"]).bit_count(), 8)
            self.assertEqual(c, min(a[x] + b[x] + d[x] for x in a))
            self.assertEqual(r["distance"], d[0])

    def test_policy(self):
        p = read("execution")
        logs = sum(
            [read("execution", ARCHIVE.parent / f"campaign{n}")["streams"] for n in range(14, 18)],
            [],
        )
        self.assertEqual(p["frozen"], execution.train(logs))
        for r in p["streams"]:
            self.assertEqual(len(logs), r["prior"])
            self.assertEqual(r["rule"], execution.train(logs))
            self.assertEqual(execution.evaluate(r, r["rule"]), (r["prices"]["online"], r["probes"]))
            logs.append(r)
        self.assertEqual(p["totals"]["fixed"], 439590)

    def test_primes(self):
        frozen = {
            r["degree"]: r["selected"]["union"]["constants"]
            for r in read("primes", XVII)
            if r["start"] == 816
        }
        for r in read("primes"):
            self.assertIn(r["start"], (848, 880))
            self.assertEqual(frozen[r["degree"]], r["selected"]["frozen"]["constants"])
            self.assertEqual(
                r["selected"]["single"]["hits"], max(v["hits"] for v in r["selected"].values())
            )
            self.assertTrue(all(v["hits"] <= r["oracle"] for v in r["selected"].values()))

    def test_charges(self):
        # Independent dynamic program over survivor counts in the original residual order.
        r = read("schedules")
        j = schedules.j
        g, roots, _ = j.p.graph()
        _, work, _ = j.t.compile_batch(g, roots, [j.p.point(1, 1, 5)])
        used = j.unions(work)
        h = []
        for mult in r["multiplicities"]:
            counts = [0] * 16384
            for n, m in zip(mult, r["reference"]["masks"], strict=True):
                counts[m] += n
            h.append(j.e.zeta(counts)[::-1])
            self.assertEqual(sum(counts), 552339)
        for mode in ("nodes", "unit"):
            for counts, expected in zip(
                [*h, [a + b for a, b in zip(*h)]], r["orders"][mode]["plans"], strict=True
            ):
                dp = [0] * 16384
                for s in reversed(range(16383)):
                    dp[s] = min(
                        dp[s | 1 << i]
                        + counts[s] * (1 if mode == "unit" else (work[i] & ~used[s]).bit_count())
                        for i in j.indices(16383 ^ s)
                    )
                self.assertEqual(dp[0], expected["cost"])

    def test_first_owner(self):
        # Compare actual first use against the centred winner expansion on four labels.
        from itertools import permutations

        for f in range(1, 16):
            costs = {u: 1 + (u * f) % 7 for u in range(1, 16)}
            row = profiles.vector(f, costs)
            differences = set()
            for order in permutations(range(4)):
                price = sum(
                    c
                    for u, c in costs.items()
                    if u >> next(i for i in order if (f | u) >> i & 1) & 1
                )
                result = sum(
                    v
                    for k, v in row.items()
                    if next(i for i in order if (k // 16) >> i & 1) == k % 16
                )
                differences.add(price - result)
            self.assertEqual(len(differences), 1)
        r = read("profiles")
        self.assertEqual(r["count"], len(profiles.rows()))
        self.assertEqual(set(r["ranks"].values()), {14336})

    def test_private_charges(self):
        r = read("variations")
        g, roots, _ = schedules.j.p.graph()
        for bit, name in r["letters"].items():
            k = g.nodes.index(("load", name))
            self.assertEqual(
                int(bit), sum(1 << j for j, t in enumerate(roots) if g.support[t] >> k & 1)
            )
        rng = Random(1805)
        for _ in range(80):
            f = rng.randrange(1, 1 << 14)
            bit = 1 << rng.choice(list(schedules.j.indices(f)))
            prices = {bit: rng.randrange(1, 3000)}
            row = profiles.vector(f, prices)
            self.assertEqual(variations.quotient(row, {f: bit}), {})
        from tempfile import TemporaryDirectory

        with TemporaryDirectory() as d:
            exe = variations.build(d, "rank", matrix.HERE)
            for _ in range(10):
                data = {
                    i: {k: (rng.randrange(-5, 6)) for k in rng.sample(range(48), 8)}
                    for i in range(55)
                }
                data = {i: {k: v for k, v in row.items() if v} for i, row in data.items()}
                self.assertEqual(variations.elimination(exe, data)[0], profiles.certify(data))
        self.assertEqual(r["results"]["width"]["lower"], 89088)
        for result in r["results"].values():
            self.assertEqual(result["lower"], result["private"] + result["residual"])
            self.assertLessEqual(result["lower"], 89088)
            self.assertGreater(result["lower"], 79000)

    def test_codec(self):
        for v in [[], [0] * 80, [1, -3, 0, 0, 0, 12, 0], [-45, 11]]:
            self.assertEqual(list(comparisons.unpack(comparisons.sparse(v))), v)
        a = read("comparisons")
        self.assertEqual(sum(r["sparse"] < r["dense"] for r in a), 4)
        self.assertEqual(
            [r["extra"] for r in a if r["mode"] == "calibrated" and r["extra"]], [3976]
        )


class Overlap(TestCase):
    def test_complete(self):
        for k in PANELS:
            self.assertTrue(read(k))
            self.assertGreater(read(k + "-seconds")["total"], 0)

    def test_frames(self):
        panel = read("transport")
        saved = read("transport", transport.b.ARCHIVE)
        for k, source in read("transport", transport.b.TEN).items():
            data = panel[k]
            _, spaces, h = transport.b.data(source)
            self.assertEqual(sum(len(rows) for v, m, rows in data["graphs"]), data["sections"])
            if k not in ("107", "364"):
                self.assertFalse(data["graphs"])
                continue
            self.assertEqual(len(data["graphs"]), 11922)
            for ids, m, rows in data["graphs"][::401]:
                edges = {
                    (ids.index(i), ids.index(j)): h[i, j]
                    for e, (i, j) in enumerate(h)
                    if m >> e & 1
                }
                for s, *indices in rows:
                    self.assertGreaterEqual(s, 0)
                    section = [saved[k]["options"][i][j] for i, j in zip(ids, indices)]
                    result = transport.b.glue(
                        [spaces[i] for i in ids], edges, source["reading"], section, s or 1
                    )
                    self.assertEqual(bool(result), s > 0)

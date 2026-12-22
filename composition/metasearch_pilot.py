"""A17 metasearch assessment. Project external witnesses, then test the fixed registers."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
from itertools import combinations, permutations, product
import json
import os
from pathlib import Path
from random import Random
import sys

ARCHIVE = (
    Path(__file__).resolve().parents[1] / "artifacts/campaign34/metasearch_pilot.json"
)
MARK = 0x80400000000
WORDS = dict(enumerate(permutations(range(5, -1, -1)), 1))
RANK = {w: i for i, w in WORDS.items()}
PINS = {
    # Separating rows, named children and archived probe trees.
    "palette": (
        "497dcccb907889862052f0f6755cf00829ad817a8563172ddfe2692fd4081b39",
        "3526568cf6c216cf483453df25049964baf473e1c1e66b0918197bcf96c8eab3",
        "671fa27db5367f9865f2b1fe5795bec5257cb201d794b9d4d3678c6c62a0d6af",
    ),
    "reroot": (
        "5babdd9b4765340da56bcdb9b593911a92c1174323a00da7de5cd0e7c336c1a3",
        "46afc200f6b8098e0ff38a374a998351077066fcee0d26c3e7ae2c64f7988a4e",
        "eb71e2bcff2c69ed85572059c6a203d85ae598e18f9a80f86fbfcc781be107d9",
    ),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def win(row, i):
    return (row >> (i - 1)) & 1


def marked(digits):
    # No success bit, price, box ID or winning order as input.
    if digits[0] == MARK:
        return 9
    if digits[3] == MARK:
        return 10
    return None


def join(a, b):
    return tuple((x & y) or (x | y) for x, y in zip(a, b, strict=True))


def enumerate_bank(prefix, digits, states, bans, prices, classes):
    # Traverse the attachment trie, pruning a prefix only at a physical ban.
    result = 0
    legal = 0

    def visit(m, x, word, left):
        nonlocal result, legal
        if not left:
            legal += 1
            q = {
                v + sum(not (a & b) for a, b in zip(x, label, strict=True))
                for v, label in prices
            }
            if len(q) == classes:
                assert x[0] == 8
                result |= 1 << (RANK[word] - 1)
            return
        for k in left:
            h = digits[k]
            if (m | h) not in bans:
                visit(m | h, join(x, states[h]), word + (k,), left - {k})

    visit(prefix, states[prefix], (), set(range(6)))
    return result, legal


def controls(box, children, states, bans):
    # Same secondary child selections and seeded ordering as the A17 audit.
    rarity = Counter()
    for col in range(len(states[children[0]])):
        freq = Counter(states[k][col] for k in children)
        for k in children:
            rarity[k] += 1024 // freq[states[k][col]]
    for arm in ("shuffle", "rarity", "carriers", "combined"):
        rng = Random(1700 + box)
        for _ in range(16):
            sample = sorted(children)
            rng.shuffle(sample)
            tail = []
            for j in range(6):

                def score(k):
                    v = states[k][0]
                    target = 10 if not j else 8 if j <= 2 else 0
                    lead = (
                        (v == target, bool(v & 8))
                        if arm in ("carriers", "combined")
                        else ()
                    )
                    return lead, rarity[k] if arm in ("rarity", "combined") else 0

                k = max(sample, key=score)
                sample.remove(k)
                tail.append(k)
            m = sample.pop()
            x = states[m]
            for k in reversed(sample):
                m |= k
                if m in bans:
                    break
                x = join(x, states[k])
            else:
                yield arm, m, x, tail
                break
        else:
            raise AssertionError((box, arm, "no legal prefix"))


def project(visit=None, held=None):
    sibling = (
        Path(os.environ.get("OGI_PHYLO", Path.home() / "github/ogi-phylo"))
        / "tests/topology_family"
    )
    source = Path(
        os.environ.get("PHYLO_RESULTS", Path.home() / "github/ogi-phylo-results")
    )
    root = source / "larch3-A17-B17.qrfvZtIE/stems"
    sys.path.insert(0, str(sibling))
    assert (
        digest(sibling / "a17_stems.py")
        == "a1bf424a861ebfb9ccfd90a08ece868428e21c296a2228aa77d45ccbe9f8763e"
    )
    import a17_stems as s

    csv.field_size_limit(1 << 28)
    n, cols, boxes, _, cut = s.panel(
        source / "larch3-r21.e5SIe8JE", source / "larch3-A13-B13.Qmik1IPg/run/all"
    )
    full = (1 << n) - 1
    patterns = {}
    rows = []
    other = {}
    audit = {}
    for mode, pins in PINS.items():
        path = root / mode
        files = [
            root / (mode + "-stem-orders.tsv"),
            path / "stem-conditions.tsv",
            path / "stem-probes.tsv",
        ]
        assert tuple(map(digest, files)) == pins
        assert (
            digest(path / "pool.tsv")
            == "1129689c75087fbe7cfaca0e3c992150bf00f3dd5c357685f511df83b42adf3f"
        )
        s.audited(path, mode)
        accepted = s.representatives(path, n)
        masks = {int(v["box"]): int(v["separating"], 16) for v in s.records(files[0])}
        keys = {
            int(v["class"]): (
                int(v["price"]),
                tuple(int(y, 16) for y in v["joint_masks"]),
            )
            for v in s.records(path / "pool.tsv")
            if int(v["class"])
        }
        fees = Counter()
        for row, probe in zip(s.records(files[1]), s.records(files[2]), strict=True):
            box = int(row["box"])
            assert int(probe["box"]) == box
            if row["order"] == "-":
                assert box not in masks
                continue
            need, ban = map(set, s.constraints(boxes[box], n))
            kids = s.hierarchy(n, sorted(need | {full}))[cut]
            named = {int(x, 16) for x in probe["clades"].split(",")}
            assert (
                len(named) == 94
                and all(h & cut == h for h in named)
                and not named & ban
            )
            required = {h for h in need if h & cut == h}
            assert required <= named
            for w in s.select(cut, required):
                assert (
                    frozenset(h for h in named if h & w == h)
                    in accepted[frozenset(need), frozenset(ban), w]
                )
            tree = s.hierarchy(n, sorted(named | {full}))
            ids = [int(x) for x in probe["ids"].split(",")]
            classes = int(probe["functions"])
            active = [
                j for j in range(len(cols)) if len({keys[i][1][j] for i in ids}) > 1
            ]
            used = [j for j in range(len(cols)) if any(keys[i][1][j] for i in ids)]
            assert active[0] == 165 and set(active) <= set(used)
            states = {
                h: tuple(cols[j][h.bit_length()] for j in used) for h in s.bits(cut)
            }
            for h, ch in tree.items():
                if h != full:
                    a, b = ch
                    states[h] = join(states[a], states[b])

            def prices(x):
                return [
                    keys[i][0]
                    + sum(
                        bool(keys[i][1][j]) and not (v & keys[i][1][j])
                        for j, v in zip(used, x, strict=True)
                    )
                    for i in ids
                ]

            assert prices(states[cut]) == list(map(int, probe["prices"].split(",")))
            suffix = [int(k, 16) for k in row["suffix"].split(",")]
            assert len(set(suffix)) == 6 and set(suffix) <= set(kids)
            pos = list(map(int, row["order"]))
            digits = [suffix[pos.index(k)] for k in range(6)]
            prefix = cut ^ sum(suffix)
            h = prefix
            for k in suffix:
                assert set(tree[h | k]) == {h, k}
                h |= k
            first = marked(digits)
            assert first
            x = states[prefix]
            m = prefix
            clades = []
            for k in WORDS[first]:
                m |= digits[k]
                assert m not in ban
                clades.append(m)
                x = join(x, states[digits[k]])
            assert m == cut and len(set(prices(x))) == classes
            fees["same_named_tree"] += int(set(clades) <= named)
            if set(clades) <= named:
                assert WORDS[first] == tuple(pos)
            elif "different_tree" not in fees:
                fees["different_tree"] = box
            if prices(x) != prices(states[cut]) and "different_vector" not in fees:
                fees["different_vector"] = box
            fees["same_price_vector"] += int(prices(x) == prices(states[cut]))
            fees["checked"] += 1
            ix = [used.index(j) for j in active]
            compact = {h: tuple(v[i] for i in ix) for h, v in states.items()}
            labels = [(keys[i][0], tuple(keys[i][1][j] for j in active)) for i in ids]
            if visit:
                visit(
                    "native",
                    mode,
                    box,
                    digits,
                    prefix,
                    states,
                    ban,
                    [(keys[i][0], tuple(keys[i][1][j] for j in used)) for i in ids],
                    classes,
                    used.index(165),
                    masks[box],
                )
            mask, legal = enumerate_bank(prefix, digits, compact, ban, labels, classes)
            assert legal == int(row["legal"]) and mask == masks.pop(box)
            forbid = [
                u
                for u in range(64)
                if (cut ^ sum(k for j, k in enumerate(digits) if u >> j & 1)) in ban
            ]
            rows.append(
                [
                    mode,
                    box,
                    patterns.setdefault(mask, len(patterns)),
                    digits.index(MARK),
                    forbid,
                ]
            )
            if held is not None:
                held(mode, box, kids, compact, ban, labels, classes)
            for arm, h, x, tail in controls(box, kids, compact, ban):
                res, count = enumerate_bank(
                    h, tail, {**compact, h: x}, ban, labels, classes
                )
                if visit:
                    visit(
                        arm,
                        mode,
                        box,
                        tail,
                        h,
                        {**compact, h: x},
                        ban,
                        labels,
                        classes,
                        0,
                        res,
                    )
                digit = tail.index(MARK) if MARK in tail else -1
                other.setdefault(arm, []).append(
                    [mode, box, patterns.setdefault(res, len(patterns)), digit, count]
                )
        assert not masks
        audit[mode] = fees
    for r in s.records(root / "d6-stem-controls.tsv"):
        if r["scope"] == "all" and r["arm"] in other:
            group = [q for q in other[r["arm"]] if q[0] == r["mode"]]
            decoded = list(patterns)
            wins = [decoded[q[2]].bit_count() for q in group]
            assert [
                len(group),
                sum(map(bool, wins)),
                sum(q[4] for q in group),
                sum(wins),
            ] == [int(r[k]) for k in ["boxes", "hits", "legal", "separating"]]
    return dict(
        masks=[hex(m) for m in patterns], rows=rows, audit=audit, controls=other
    )


def retag(i, digit):
    return RANK[tuple(digit if j == 0 else 0 if j == digit else j for j in WORDS[i])]


def transfer(entries, masks):
    stats = {}
    common = set(WORDS)
    for mode, box, k, digit, _ in entries:
        res = masks[k]
        pred = {0: 9, 3: 10}.get(digit)
        c = stats.setdefault(mode, Counter())
        c.update(
            solvable=bool(res),
            applicable=bool(pred),
            predicted=win(res, pred) if pred else 0,
            nine=win(res, 9),
            pair=win(res, 9) | win(res, 10),
        )
        if pred and not win(res, pred) and "first_miss" not in c:
            c["first_miss"] = box
            c["miss_rank"] = pred
            c["first_available"] = (res & -res).bit_length()
            c["other_works"] = win(res, 19 - pred)
        if digit >= 0:
            c.update(
                present=1,
                swap_any=win(res, retag(9, digit)),
                swap_first=win(res, retag(1, digit)),
            )
            # The alternative leaves the other five relative positions unchanged.
            stable = tuple(j for j in WORDS[9] if j != digit) + (digit,)
            c["stable"] += win(res, RANK[stable])
            common = {i for i in common if win(res, retag(i, digit))}
        else:
            common.clear()
    return dict(tallies=stats, universal=sorted(common))


def swap(i, j):
    w = WORDS[i]
    return RANK[w[:j] + (w[j + 1], w[j]) + w[j + 2 :]]


def neighbors(p):
    a, b = p
    yield b, a
    for j in range(5):
        yield swap(a, j), b
        yield a, swap(b, j)


def filtration(cost, low):
    """Induced graph after admitting a complete cost bucket at once."""
    out = []
    prev = 0
    for level in sorted(set(cost.values())):
        todo = {p for p, v in cost.items() if v <= level}
        groups = []
        while todo:
            x = todo.pop()
            q = [x]
            for p in q:
                for v in neighbors(p):
                    if v in todo:
                        todo.remove(v)
                        q.append(v)
            members = sorted(a for a, b in q if (a, b) in low)
            assert members
            groups.append(members)
        if len(groups) != prev:
            out.append([level, sorted(groups)])
            prev = len(groups)
    return out


def complex_of(good):
    edges = {
        tuple(sorted([a, swap(a, j)]))
        for a in good
        for j in range(5)
        if swap(a, j) in good
    }
    incidence = Counter()
    faces = []
    for i, j in combinations(range(3), 2):
        n = 6 if j == i + 1 else 4
        for a in sorted(good):
            path = [a]
            for k in range(n):
                path.append(swap(path[-1], (i, j)[k % 2]))
            assert path[0] == path[-1] and len(set(path)) == n
            if min(path) == a and set(path) <= good:
                faces.append(path)
                incidence.update(tuple(sorted(e)) for e in zip(path, path[1:]))
    assert set(incidence) == edges and set(incidence.values()) == {1, 2}
    assert set(sum(faces, [])) == good
    return dict(edges=sorted(edges), faces=faces)


def orbit_complex(vertices):
    """Keep complete adjacent-transposition orbits in the permutohedron."""
    cells = [[(i,) for i in sorted(vertices)]]
    for k in range(1, 6):
        group = []
        for generators in combinations(range(5), k):
            todo = set(vertices)
            while todo:
                a = min(todo)
                orbit = [a]
                for i in orbit:
                    for j in generators:
                        y = swap(i, j)
                        if y not in orbit:
                            orbit.append(y)
                todo.difference_update(orbit)
                if vertices.issuperset(orbit):
                    group.append(tuple(sorted(orbit)))
        if not group:
            break
        assert len(set(group)) == len(group)
        cells.append(sorted(group))

    def dimension(cols):
        piv = {}
        for v in cols:
            while v:
                j = v.bit_length()
                if j not in piv:
                    piv[j] = v
                    break
                v ^= piv[j]
        return len(piv)

    boundaries = [[0 for _ in vertices]]
    for layer, lower in zip(cells[1:], cells):
        cols = []
        for v in layer:
            bits = check = 0
            for i, f in enumerate(lower):
                if set(f) <= set(v):
                    bits |= 1 << i
                    check ^= boundaries[-1][i]
            assert not check
            cols.append(bits)
        boundaries.append(cols)
    sizes = list(map(len, cells))
    ranks = list(map(dimension, boundaries))

    def betti(depth):
        return [
            sizes[j] - ranks[j] - (ranks[j + 1] if j < depth else 0)
            for j in range(depth + 1)
        ]

    return dict(
        vertices=sorted(vertices),
        counts=sizes,
        ranks=ranks,
        betti=[betti(k) for k in range(1, len(cells))],
        volumes=cells[3:],
    )


def recovery_wall(panel):
    # A declared loss, one weight per failed first probe. A universal
    # fallback on the marked subpanel is checked before computing losses.
    masks = [int(m, 16) for m in panel["masks"]]
    blocks = [
        panel["rows"],
        panel["controls"]["combined"],
        panel["controls"]["carriers"],
    ]
    columns = []
    for group in blocks:
        pairs = [(masks[k], d) for mode, box, k, d, _ in group if d >= 0]
        assert all(win(m, retag(9, d)) or win(m, retag(1, d)) for m, d in pairs)
        columns.append([sum(1 - win(m, retag(i, d)) for m, d in pairs) for i in WORDS])
    histogram = Counter(zip(*columns))
    front = sorted(
        u
        for u in histogram
        if not any(all(a <= b for a, b in zip(v, u)) for v in histogram if u != v)
    )
    assert front == [(0, 0, 2), (10, 3, 0)]
    left, right = ({i for i, v in enumerate(zip(*columns), 1) if v == f} for f in front)
    switches = [
        [i, j, swap(i, j)]
        for i in sorted(left)
        for j in range(5)
        if swap(i, j) in right
    ]
    return dict(
        losses=sorted(histogram.items()),
        front=front,
        switches=switches,
        low=orbit_complex(left),
        high=orbit_complex(right),
        tie=orbit_complex(left | right),
    )


def closure_control():
    """When is the second bound provably unable to affect an A* priority?"""
    from . import planar_pilot as trees

    def splits(t, left=0):
        if not t:
            return set(), left + 1
        a, mid = splits(t[0], left)
        b, end = splits(t[1], mid)
        return a | b | {(left, end)}, end

    rows = trees.loop_rows(6)
    clades = [splits(t)[0] for t in trees.trees(6)]
    assert len(rows) == len(clades) == 132 and all(
        len(g) == 6 and (0, 7) in g for g in clades
    )
    out = {}
    for name, pairs in trees.edges(6).items():
        bounds = [max(abs(c[i] - c[j]) for i, j in pairs) for c in zip(*rows)]
        step = max(len(clades[i] - clades[j]) for i, j in pairs)
        cap = (5 + step - 1) // step
        skipped = 0
        for i, j in product(range(len(rows)), repeat=2):
            h = max(
                (abs(x - y) + d - 1) // d if d else 0
                for x, y, d in zip(rows[i], rows[j], bounds)
            )
            extra = (len(clades[i] - clades[j]) + step - 1) // step
            if h >= cap or i == j:
                assert h == max(h, extra)
                skipped += 1
        out[name] = [step, cap, skipped, len(rows) ** 2]
    return out


def analyze(panel):
    keys = panel["rows"]
    masks = [int(m, 16) for m in panel["masks"]]
    rows = [masks[k] for mode, box, k, d, ban in keys]
    assert len(set((mode, box) for mode, box, *_ in keys)) == len(rows) == 308
    by_box = {box: r for (mode, box, *_), r in zip(keys, rows) if mode == "palette"}

    def passing(r):
        return {i for i in WORDS if win(r, i)}

    B = passing(by_box[15])
    rest = [passing(by_box[i]) for i in [12, 14, 162, 201]]
    A = set.intersection(*rest)
    assert all(B.isdisjoint(g) for g in rest)
    good = set(product(A, B)) | set(product(B, A))
    hit = {i: sum(win(r, i) << j for j, r in enumerate(rows)) for i in WORDS}
    full = (1 << len(rows)) - 1
    assert good == {
        (i, j) for i, j in product(WORDS, repeat=2) if hit[i] | hit[j] == full
    }
    failed = []
    for a, b in [(62, 373), (10, 181), (3, 10), (1, 10), (155, 181)]:
        miss = full ^ (hit[a] | hit[b])
        assert miss and all(miss & k == 0 for k in failed)
        failed.append(miss)
    # This identity is an empirical property of the frozen child choices.
    assert {d for mode, box, k, d, ban in keys} == {0, 3}
    zero = sum(1 << j for j, (_, _, _, d, _) in enumerate(keys) if d == 0)
    assert {hit[i] for i in A} == {zero}
    assert all(hit[b] | zero == full for b in B)

    def exchange(i):
        return retag(i, 3)

    normalized = {
        i for i in WORDS if (hit[i] & zero) | (hit[exchange(i)] & ~zero) == full
    }
    assert normalized == A
    # Number of joins actually completed before the first forbidden clade.
    losses = {}
    for i in A | B:
        counts = Counter()
        for t, (_, _, _, _, ban) in enumerate(keys):
            m = 63
            for j, k in enumerate(WORDS[i]):
                m ^= 1 << k
                if m in ban:
                    assert not win(rows[t], i)
                    counts[j] += 1
                    break
            else:
                counts[6] += 1
        losses[i] = counts

    def prices(p):
        a, b = p
        shared = next(j for j, (x, y) in enumerate(zip(WORDS[a], WORDS[b])) if x != y)
        hits = hit[a].bit_count()
        retries = len(rows) - hits
        nominal = 6 * len(rows) + (6 - shared) * retries
        # The second attempt succeeds on every retry, so its prefix
        # was legal even on a premature failure of the first attempt.
        assert min(losses[a]) >= shared
        lost = sum((6 - j) * v for j, v in losses[a].items())
        return len(rows) + retries, nominal, nominal - lost, losses[a][6] + retries

    costs = {p: prices(p) for p in good}
    opt = {(a, exchange(a)) for a in A}
    data = {}
    for j, tag in enumerate(["attempts", "nominal", "joins", "vectors"]):
        price = {p: q[j] for p, q in costs.items()}
        low = min(price.values())
        best = {p for p, v in price.items() if v == low}
        data[tag] = [low, len(best)]
        if tag in ("nominal", "joins"):
            assert best == opt
            data[tag].append(filtration(price, best))
    return dict(
        closure=closure_control(),
        wall=recovery_wall(panel),
        transfer={
            name: transfer(items, masks) for name, items in panel["controls"].items()
        },
        feasible=len(good),
        families=[sorted(A), sorted(B)],
        disjoint_failures=[m.bit_count() for m in failed],
        normalized=sorted(normalized),
        costs=data,
        references=[
            [a, b, *costs[a, b]] for a, b in [(9, 10), (9, 62), (10, 9), (62, 9)]
        ],
        shared=complex_of(normalized),
        outcomes=sorted(
            Counter(
                (a, b)
                for a, b in zip((win(r, 9) for r in rows), (win(r, 10) for r in rows))
            ).items()
        ),
        completed=[sorted(losses[i].items()) for i in (9, 10)],
        distinct_responses=len({(hit[a], hit[b]) for a, b in opt}),
    )


def main():
    from .campaign6 import report_json

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument(
        "--rebuild",
        action="store_true",
        help="read the A17 named banks and recompute every suffix",
    )
    opt = p.parse_args()
    panel = project() if opt.rebuild else json.loads(ARCHIVE.read_text())["projection"]
    print(report_json(dict(projection=panel, result=analyze(panel))))


if __name__ == "__main__":
    main()

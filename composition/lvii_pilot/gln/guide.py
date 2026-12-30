"""Assemble the offline reading guide from the review, coverage and verified panels."""

import argparse
import html
import json
import re
from collections import Counter
from urllib.parse import urlsplit

from .explorer import HERE, grades, read

DOC = HERE.parents[1] / "campaign57_gln.md"
PAGE = HERE / "guide.html"
START = '<script type="application/json" id="records">'
END = "</script>"


def study(key, name, topic, question, answer, scope, links, lines, claims, path=None):
    return {
        "id": key,
        "title": name,
        "group": topic,
        "question": question,
        "answer": answer,
        "scope": scope,
        "links": links,
        "lines": lines.split(),
        "claims": claims,
        "path": path,
    }


def studies():
    return [
        study(
            "twists",
            "One summand from many",
            "Number fields",
            "What does the next step of the tensor product proof actually need?",
            "A single global decomposition must survive every comparison. The tensor argument then consumes one pair of conjugates. At a good split place it is enough to mark the same conjugate on both axes with one character, using powers zero, one and two. The ordered-pair labels need not all be reconstructed.",
            "The three readings are local, after the common decomposition. The proofs still use global character prescriptions, the transfer hypotheses and the availability of fresh split places.",
            [
                ("Lean clients", "client/README.md"),
                ("Changed lemma", "separation.md"),
                ("Diagonal proof", "diagonal.md"),
                ("One variable", "one_variable.md"),
            ],
            "harmonics phase comparisons search wire-recovery rigidity variations steering",
            [5, 8, 9, 10, 12],
            (9, "pair_order"),
        ),
        study(
            "rounding",
            "Integer tables and genuine lists",
            "Number fields",
            "Does a signed integer solution suffice if all observed multiplicities are positive or zero?",
            "Even a second solution with nonnegative rational entries can leave a gap. For three marks on six positions the first example needs exactly a doubling. Over one common period, this obstruction with fixed ranks can occur precisely when two distinct prime divisors of the period are at most the number of marks.",
            "The first test concerns freely grouped histograms. Requiring all groups to come from the same product is a further restriction. We also have a finite sample with genuine global character sums on every proper subpanel.",
            [
                ("Signed inversion", "newton.md"),
                ("Rounding", "nested.md"),
                ("Common products", "boundary.md"),
                ("Finite samples", "global_sample.md"),
            ],
            "faces union incidence wires rdic stock angles first-returns",
            [5, 9, 11],
            (9, "separation"),
        ),
        study(
            "curve",
            "What spherical data miss",
            "Function fields",
            "How many global parameters can look the same at every single place?",
            "On a genus-five curve in characteristic 17 there are 24 everywhere unramified parameters of split Spin₈ over nine systems of spherical observations. In the largest fibre, four different labels survive every separate place test. A single jointly marked tuple of four places distinguishes all 24.",
            "The parameter and orbit calculations are unconditional. Identifying the corresponding spectral lines uses additional published and preprint results. This is a separate function-field test from the number-field GLₙ formalization.",
            [
                ("The example", "unramified.md"),
                ("Fibre calculation", "fibres.md"),
                ("Spectral assumptions", "realization.md"),
                ("Whittaker normalization", "whittaker.md"),
            ],
            "marks lifts witness search comparisons rigidity jets",
            [],
            None,
        ),
        study(
            "integral",
            "Two ranks on a lattice",
            "Function fields",
            "Would knowing the integer cost of each of the 24 point projectors determine all integral actions?",
            "The point costs can all remain 64 as the multiplier ring grows by index 2²⁸ over the 2-adic integers. On a stable lattice, triality and a symmetry of the curve reduce the equality test to ranks five and eight on two lists of matrices modulo the uniformizer.",
            "These are possible lattices of the conditional spectral model. Identifying the one on actual cusp functions requires joint values of those functions. A necessary test first uses two products of spherical operators.",
            [
                ("Integral test", "operators.md"),
                ("Observation costs", "operator_search.md"),
                ("Full value ring", "marked_order.md"),
                ("Arithmetic prices", "acquisition.md"),
            ],
            "walsh fold search wire-recovery dispatch execution marks",
            [],
            None,
        ),
        study(
            "cube",
            "Permutations at a collision",
            "Function fields",
            "Can the first equivariant trace certify that the right projector was applied?",
            "In the binary model on all 24 roots of D₄, replacing individual complements by complements of cycle products admits 117,649 dimensions in place of one. The first two triality traces agree with the intended answer. The third detects the error.",
            "This model uses all roots. The cofiber in the Whittaker construction uses orbits of simple roots. One must first prove that the permutation acts on the construction. Ordered collision charts can fail this at two equal sites.",
            [
                (
                    "Four handoff tests",
                    "langlands.md#the-function-field-argument-and-the-four-handoff-tests",
                ),
                ("Collision", "collision.md"),
                ("Cycles", "cycles.md"),
                ("Chambers", "sp4.md"),
            ],
            "chiral rotations compiler walsh union fold temporal-actions phylo-invariants display",
            [],
            None,
        ),
        study(
            "local",
            "Frobenius and monodromy",
            "Local data",
            "Which operations recover a nilpotent hidden by the eigenvalues?",
            "In a family of Weil–Deligne inputs, all standard symmetric-power factors over all unramified extensions can miss a change detected by the exterior square. With the semisimple part given, suitable tensor probes recover the nilpotent up to the stated equivalence.",
            "Keep the determinant, kernel and Frobenius convention fixed. Inverting the historical Frobenius also inverts its scale on the nilpotent. Matching a finite version of this relation does not construct local Langlands.",
            [
                ("Normalization", "normalization.md"),
                ("Tensor probes", "monodromy.md"),
                ("Dictionary", "langlands.md#4-local-normalization-including-infinity"),
                ("Historical Hecke action", "satake.md"),
            ],
            "representations transport operation-links jets lifts exchange",
            [1, 3, 7, 8, 9, 13, 14, 15, 28, 29],
            (14, "wd_relation"),
        ),
        study(
            "braids",
            "A common frame for loops",
            "Local data",
            "Can compatible Frobenius matrices for every pair fail on three loops?",
            "Yes. At q = 3 the three marked Legendre legs have an invertible witness modulo eight for every pair, with no common witness for all three. Ordered lifts turn this into a concrete test for arithmetic compatibility.",
            "These calculations use the historical integral matrices. The curvature control checks an actual hypothesis. The example alone says nothing about extending a local system to a section of a curve.",
            [
                ("Three punctures", "punctures.md"),
                ("Compatibility", "network.md"),
                ("Local system", "legendre.md"),
                ("Differential order", "clock.md"),
            ],
            "knots exchange transport lifts fox smooth continuation",
            [14, 18, 19],
            (19, "curvature"),
        ),
        study(
            "cost",
            "Cost in the proof graph",
            "Proof methods",
            "When does the solution really use our kind of operation?",
            "Read proof values as well as imports. Of the 24 primary declarations, 21 have a route through the planar crossing theorem, 20 through the Lucas calculation and 18 through a finite-cover entropy inequality. Removing just one specific declaration blocks every measured route to Lucas.",
            "A value may contain nested types. Shared paths establish syntactic use in this export. They give no estimate of mathematical necessity or prior authorship.",
            [
                ("Study design", "design.md"),
                ("Proof paths", "paths.md"),
                ("Crossings", "crossings.md"),
                ("Flag tests", "flags.md"),
                ("Translation", "translation.md"),
            ],
            "metasearch paths packing target-code matrix rank-nine boxes eml dispatch execution continuation stock",
            [2, 8, 9, 25, 26],
            (9, "seed"),
        ),
        study(
            "digits",
            "Pascal and first returns",
            "Proof methods",
            "How can modular arithmetic expose a missing address?",
            "The truncated Lucas matrix supplies nested witnesses for local minors. In a separate transfer, the least rotation order after observing an unmarked list is governed by a cover of return polygons. For length 216, the worst minima with one, two and three marked slots are 27, 31 and 35.",
            "The adaptive counts are for free lists. The product structure in the Langlands comparison can reduce their range. Keep the unaggregated layer before applying any logarithmic weight.",
            [
                ("Lucas minors", "pascal.md"),
                ("Polygon data", "polygon.md"),
                ("Order choices", "adaptive.md"),
                ("Delay equation", "buchstab.md"),
            ],
            "digits pascal pascal-metric primes first-returns angles primegame collatz collatz-rival",
            [6, 9, 19, 26],
            (9, "pascal"),
        ),
        study(
            "wave",
            "What an exact wave identifies",
            "Proof methods",
            "How does the weight on each zero affect recovery?",
            "For a finite spectrum of at most r positive ordinates with weights given by integer multiplicity divided by ¼ plus the squared ordinate, the 2r samples at multiples of 2π starting with zero plus a single reading at time 1 determine the spectrum. Free weights can be ambiguous even with three clocks.",
            "This exact finite result uses a specific amplitude law. It provides no general prediction accuracy for spiral data or individual integers.",
            [
                ("Lean consequence", "wave.md"),
                ("Aliasing", "alias.md"),
                ("Resolution", "resolution.md"),
                ("Spirals", "square.md"),
            ],
            "clocks harmonics variations angles steering geometric-compression faces primes fox temporal-actions",
            [4, 6, 11, 25],
            (4, "classical"),
        ),
        study(
            "k3",
            "One count and a retained rotation",
            "Local data",
            "How much can one point count establish in a controlled family?",
            "For the three historical K3 models at a common admissible parameter over finite fields of characteristic greater than three, equality of a single count characterizes isomorphism. A retained order-three action can still distinguish the marked lattices.",
            "The result is specific to these models. Retain the field and the marking. A projector on a cohomology space needs its own integral and geometric comparisons.",
            [
                ("Explicit graph", "k3graph.md"),
                ("Recognition", "recognition.md"),
                ("Integral test", "k3lattice.md"),
                ("Projection", "Third.lean"),
            ],
            "hodge singular-descent jets smooth comparisons operation-links",
            [10, 12, 16, 17, 27],
            (17, "motive_law"),
        ),
        study(
            "crystal",
            "A filtration on twenty eigenlines",
            "Local representations",
            "What can Frobenius and every Hodge number miss together?",
            "The two populations on the twenty triples give, after multiplication by five, the Newton slopes of two absolutely irreducible crystalline representations. Their unfiltered Weil–Deligne parameters and Hodge numbers agree. The filtration meets the Frobenius eigenlines differently.",
            "This is a new local construction. It uses the converse theorem of Colmez and Fontaine for existence. The Lean result starts with a representation. The count below concerns labelled eigenline sets for this pair alone.",
            [
                ("Construction", "crystal.md"),
                ("Sharp ranks", "crystal_arity.md"),
                ("Slope tests", "slopes.md"),
                ("Collatz offsets", "slope_offsets.md"),
                ("One more label", "primitive.md"),
                ("Period comparison", "lattice/PeriodUse.lean"),
            ],
            "hodge digits collatz search incidence union knots lifts representations",
            [1, 27],
        ),
        study(
            "polytopes",
            "A toric intersection reads a union",
            "Geometry",
            "Which part of an exponent table can a support function recover?",
            "The actual proof paths use a mixed intersection. A choice of hull before multiplication lets it count a labelled union. At a finer resolution a local Hessian detects a coefficient that all the support readings miss.",
            "The earlier projective-line calculation supplies the box algebra. Passing to arbitrary virtual polytopes and matching the normalization require more steps. The Hessian experiment uses positive coefficients.",
            [
                ("Chapter six", "monomials.md"),
                ("Proof paths", "two_routes.md"),
                ("Union", "incidence.md"),
                ("Signs", "place_sign.md"),
                ("Integral cost", "cubic.md"),
                ("Local readings", "fisher.md"),
            ],
            "pascal pascal-metric incidence union hodge harmonics search",
            [2, 4],
        ),
        study(
            "jacobian",
            "Two marks for a genus-two Jacobian",
            "Number fields",
            "Does the smooth Kummer count recover the exterior square?",
            "Even counts over all residue extensions can hide the difference. A single bit at each place resolves the exceptional component ambiguity in the density-one comparison. Rational two-torsion improves the recognition thresholds.",
            "The count identities are separate from the conditional application of functoriality. Density controls isogeny, potential isogeny and quadratic twists at different thresholds.",
            [
                ("Six labels", "segre.md"),
                ("Ordered pairs", "polar.md"),
                ("Exterior square", "jacobian.md"),
                ("Resolution", "nodes.md"),
                ("Thresholds", "density.md"),
                ("Rational two-torsion", "level_two.md"),
            ],
            "hodge transport lifts first-returns representations",
            [1, 9, 16, 17],
        ),
        study(
            "integral-filtration",
            "Integral recovery on twenty coordinates",
            "Local representations",
            "Which changes of lattice make the filtration integral at least cost?",
            "The total length, simultaneous denominator and individual projector costs answer different questions. At 2, one lattice chosen before a coordinate question costs six extra powers in the worst case. Two retained choices suffice.",
            "The baseline is the least price per coordinate among length minimizers for the positive sign. With arbitrary reference lattices six is too small. The prices concern the filtered module.",
            [
                ("Local example", "crystal.md"),
                ("Two lifts", "groups.md"),
                ("Free units", "strong.md"),
                ("Fixed products", "unit_torus.md"),
                ("Fixed units", "stable.md"),
            ],
            "hodge digits lifts wire-recovery rdic search",
            [1, 27],
        ),
    ]


def valid(url):
    p = urlsplit(url)
    assert '"' not in url and p.scheme in ("", "https", "file"), url
    if not p.scheme:
        assert (
            not p.netloc and not p.path.startswith("/") and (HERE / p.path).is_file()
        ), url
    return url


def inline(txt):
    def plain(s):
        s = html.escape(s)
        s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
        s = re.sub(
            r"\$([^$]+)\$", lambda m: "<i>" + m[1].replace("^2", "²") + "</i>", s
        )
        return re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", s)

    items = []
    end = 0
    for m in re.finditer(r"\[([^\]]+)\]\(([^)]+)\)", txt):
        url = html.escape(valid(m[2].removeprefix("lvii_pilot/gln/")), quote=True)
        items.extend(
            (plain(txt[end : m.start()]), f'<a href="{url}">{plain(m[1])}</a>')
        )
        end = m.end()
    items.append(plain(txt[end:]))
    return "".join(items)


def links(a, params):
    fields = grades(a["public"])
    out = []
    for row in (HERE / "coverage.md").read_text().splitlines():
        if not re.match(r"^\| \d+ \|", row):
            continue
        n, t, g, *rest = row.strip("| ").split(" | ")
        root = a["public"][int(n) - 1]
        num, title, grade = fields[root]
        assert int(n) == num and g == grade
        alias = []
        if g == "Reuse":
            alias = list(map(int, rest[0].split(", ")))
            old = "This bundles or restates earlier declarations."
            gap = "See the underlying results for the historical comparison."
        else:
            old, gap = map(inline, rest)
        options = [
            (key, label)
            for key, label in (
                ("separation", "Twist separation"),
                ("seed", "Planar crossing"),
                ("pascal", "Lucas"),
                ("classical", "Ordinary zeta"),
                ("entropy", "Flag entropy"),
                ("points", "Points as zeros"),
                ("periods", "Period rings"),
                ("arthur", "Arthur"),
                ("generic_law", "Genericity"),
            )
            if root in a["clients"][key]["value"] and key != root
        ]
        if not options:
            options = [
                (key, "Direct path")
                for key, p in a["clients"].items()
                if root in p["value"] and key not in a["public"]
            ][:1]
        out.append(
            {
                "id": n,
                "symbol": root,
                "title": title,
                "group": g,
                "label": inline(t),
                "old": old,
                "gap": gap,
                "alias": alias,
                "routes": options,
                "studies": [p["id"] for p in params if int(n) in p["claims"]],
            }
        )
    assert len(out) == 29 and all(s["studies"] or s["alias"] for s in out)
    return out


def lines(params):
    out = []
    for row in DOC.read_text().splitlines():
        if not row.startswith("| `"):
            continue
        i, body, reading = row.strip("| ").split(" | ")
        i = i.strip("`")
        group, summary = (
            body.split("** ")[0].removeprefix("**"),
            body.split("** ", 1)[1],
        )
        ps = [p["id"] for p in params if i in p["lines"]]
        assert ps
        out.append(
            {
                "id": i,
                "title": i.replace("-", " ").capitalize(),
                "group": group,
                "summary": inline(summary),
                "reading": inline(reading),
                "studies": ps,
            }
        )
    assert Counter(d["group"] for d in out) == {"Test": 22, "Applied": 35}
    assert len({d["id"] for d in out}) == 57
    assert {d["id"] for d in out} == set().union(*(set(d["lines"]) for d in params))
    return out


def package():
    a = read("terms")
    ps = studies()
    claims = links(a, ps)
    for p in ps:
        if p["path"]:
            n, key = p["path"]
            assert (
                n in p["claims"]
                and claims[n - 1]["symbol"] in a["clients"][key]["value"]
            )
        for title, link in p["links"]:
            valid(link)
    return {
        "study": ps,
        "claim": claims,
        "line": lines(ps),
        "models": read("operators")["models"],
        "crystal": read("crystal")["six_labels"],
    }


def render(doc):
    head, tail = doc.split(START)
    _, foot = tail.split(END, 1)
    txt = json.dumps(package(), ensure_ascii=False, separators=(",", ":")).replace(
        "<", r"\u003c"
    )
    return head + START + txt + END + foot


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write", action="store_true")
    args = cli.parse_args()
    if not __debug__:
        cli.error("assertions required")
    old = PAGE.read_text()
    new = render(old)
    if args.write:
        PAGE.write_text(new)
    elif new != old:
        cli.error("guide is stale")
    print(f"{len(studies())} studies, 29 declarations, 57 recurring questions")

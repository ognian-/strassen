"""Locate source lines for the small annotated subset of the solution graph.

This is a navigation aid. A declaration's presence and its outgoing edges
come from the export. An inferred source location never creates a new edge.
"""

import argparse
import hashlib
import json
import re
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

from .source_scan import BASE, REVISION

ARCHIVE = BASE / "artifacts/campaign57_pilot"
OUT = ARCHIVE / "gln_anchors.json"


def targets():
    def read(name):
        return json.loads((ARCHIVE / f"gln_{name}.json").read_bytes())

    terms, paths, routes = read("terms"), read("paths"), read("routes")
    return (
        {n["declaration"] for n in terms["clients"].values()}
        | {n[1] for n in paths["terms"].values()}
        | set(routes["names"].values())
    )


def inputs(root):
    git = subprocess.check_output(
        ["git", "-C", str(root), "ls-tree", "-r", "-z", REVISION]
    )
    for record in git.split(b"\0")[:-1]:
        info, raw = record.split(b"\t", 1)
        path = raw.decode()
        if path == "Challenge.lean" or not path.endswith(".lean"):
            continue
        data = (root / path).read_bytes()
        digest = hashlib.sha1(
            b"blob " + str(len(data)).encode() + b"\0" + data, usedforsecurity=False
        )
        assert info.split()[-1].decode() == digest.hexdigest(), path
        yield path, data


COMMAND = re.compile(
    rb"^[ \t]*(?:@\[[^\]\n]*\][ \t]+)*"
    rb"(?:(?:noncomputable|protected|private|unsafe|local|public|scoped|partial)[ \t]+)*"
    rb"(namespace|section|end|theorem|lemma|abbrev|def|structure|inductive|"
    rb"class|instance|opaque|axiom)\b([^\n]*)",
    re.MULTILINE,
)
NAME = re.compile(r"[\w'₀-₉.?!]+")
PROOF = re.compile(r"\._proof_\d+$")


def qualify(namespace, decl):
    if decl.startswith("_root_."):
        return decl[7:]
    return ".".join(x for x in (namespace, decl) if x)


def matches(data, needles):
    # Follow the layout used at the pinned revision. This is intentionally
    # conservative about anonymous instances and automatically generated names.
    stack = []
    ns = ""
    for entry in COMMAND.finditer(data):
        kind = entry[1]
        rest = entry[2].lstrip().decode()
        match = NAME.match(rest)
        name = match[0] if match else ""
        if kind in (b"namespace", b"section"):
            old = ns
            if kind == b"namespace":
                ns = qualify(ns, name)
            stack.append((name, old))
        elif kind == b"end":
            if stack and (not name or name == stack[-1][0]):
                ns = stack.pop()[1]
        elif name:
            qualified = qualify(ns, name)
            if qualified in needles:
                yield qualified, data.count(b"\n", 0, entry.start()) + 1


# Exceptional projections and anonymous instances are pinned to source text.
# Each value gives a path, line and independently checked substring.
EXTRA = {
    "Automorphic.Adjoint.instHasCubicOfHasUnitarityOfHasSavingOfHasQuarticOfHasNoPoles": [
        "GaussianModel/RankTwo/Automorphic/AdjointSquare/Main.lean",
        48,
        "instance [HasUnitarity] [HasSaving] [HasQuartic] [HasNoPoles] : HasCubic where",
    ],
    "FiniteCoverTheory.Join.instHasInfinite": [
        "GaussianModel/FiniteCovers/Assembly/Purity/FiniteImage.lean",
        13,
        "instance : FiniteCoverConverse.HasInfinite",
    ],
    "FiniteCoverTheory.Join.instNoLegs": [
        "GaussianModel/FiniteCovers/Assembly/Purity/FiniteImage.lean",
        21,
        "instance : FiniteCoverConverse.NoLegs where",
    ],
    "FiniteCoverTheory.Join.instPureIntegers": [
        "GaussianModel/FiniteCovers/Assembly/Purity/WeilNumbers.lean",
        9,
        "instance : FiniteCoverConverse.PureIntegers where",
    ],
    "FiniteCoverTheory.Plane.instArithC": [
        "GaussianModel/FiniteCovers/Square/Defs.lean",
        30,
        "instance : Crossings.Arith P.c",
    ],
    "FiniteCoverTheory.Plane.instRiemann": [
        "GaussianModel/FiniteCovers/Square/Defs.lean",
        29,
        "instance : Zeros.Riemann",
    ],
    "FiniteCoverTheory.instConverseOfFiniteCovers": [
        "GaussianModel/FiniteCovers/Converse/Main.lean",
        7,
        "instance [FiniteCovers] : FiniteCoverConverse.Converse :=",
    ],
    "GaussianFoundations.Code.A": [
        "GaussianModel/Foundations/Defs/Code.lean",
        26,
        "A : Z → L.Sub Unit",
    ],
    "GaussianFoundations.Crossings.instLocalCrossings": [
        "GaussianModel/Foundations/Motives/Crossings/LocalBounds.lean",
        113,
        "instance : LocalCrossings c",
    ],
    "GaussianFoundations.Curve.Arithmetic.primeCrossings": [
        "GaussianModel/Foundations/Motives/Crossings/Main.lean",
        170,
        "theorem Curve.Arithmetic.primeCrossings {Z : Flow} {L : Lin} [World L] [Sheaves L] [Places L] {c : Curv",
    ],
    "GaussianFoundations.Curve.hasZeros": [
        "GaussianModel/Foundations/Zeros/Main.lean",
        126,
        "theorem Curve.hasZeros {L : Lin} [World L] [Sheaves L] [Places L] [RegularDivisors L] {Z : Flow} (c : C",
    ],
    "GaussianFoundations.Integers.instCoversAreCurvesOfLowTwistsOfTheoryOfThetaPeriodsOfCodeSymmetriesOfCodesHaveTestExtension": [
        "GaussianModel/Foundations/Integers/Curves.lean",
        51,
        "instance [LowTwists] [Theory] [ThetaPeriods] [CodeSymmetries] [CodesHaveTestExtension] : CoversAreCurve",
    ],
    "GaussianFoundations.Integers.instCurveTheory": [
        "GaussianModel/Foundations/Integers/Main.lean",
        32,
        "instance : CurveTheory :=",
    ],
    "GaussianFoundations.Integers.instPrimeNumbers": [
        "GaussianModel/Foundations/Integers/ThetaCodeExistence.lean",
        62,
        "instance : PrimeNumbers where",
    ],
    "GaussianFoundations.Integers.instThetaIsCurve": [
        "GaussianModel/Foundations/Integers/Curves.lean",
        44,
        "instance : ThetaIsCurve where",
    ],
    "GaussianFoundations.Motives.Conductors.instAllPrimesOfLocalCrossings": [
        "GaussianModel/Foundations/Motives/Conductors/Main.lean",
        58,
        "instance [LocalCrossings c] : AllPrimes c",
    ],
    "GaussianFoundations.Motives.instAllCrossings": [
        "GaussianModel/Foundations/Motives/Assembly/GaloisExtensions.lean",
        11,
        "instance : GaloisCurveConstruction.AllCrossings",
    ],
    "GaussianFoundations.Seed.surfaceClaim": [
        "GaussianModel/Foundations/PlanarCrossing/Surface/Main.lean",
        135,
        "theorem surfaceClaim : SurfaceClaim",
    ],
    "GaussianFoundations.SlidingFunctions.Consequences.instRiemann": [
        "GaussianModel/Foundations/SlidingFunctions/Consequences/ExplicitFormulas.lean",
        13,
        "instance : Riemann",
    ],
    "GaussianFoundations.SlidingFunctions.instCalculus": [
        "GaussianModel/Foundations/SlidingFunctions/Systems/Calculus.lean",
        6,
        "instance : Systems.Calculus",
    ],
    "GaussianFoundations.instFirstChargedBitModelsExist": [
        "GaussianModel/Foundations/Assembly/RiemannHypothesis.lean",
        14,
        "instance : FirstChargedBitModelsExist",
    ],
    "LanglandsGroupTheory.Countable.instCountablyMany": [
        "GaussianModel/LanglandsGroup/CountableCovers/Main.lean",
        163,
        "instance : CountablyMany",
    ],
    "LanglandsGroupTheory.Countable.instNonemptyCrossings": [
        "GaussianModel/LanglandsGroup/CountableCovers/PullbackEnergy.lean",
        27,
        "instance : Nonempty (Crossings M)",
    ],
    "LanglandsGroupTheory.Primes.instKeepsPrimes": [
        "GaussianModel/LanglandsGroup/PrimeDivisors/Main.lean",
        52,
        "instance : KeepsPrimes where",
    ],
    "LanglandsGroupTheory.Split.instHasSteadyGenerators": [
        "GaussianModel/LanglandsGroup/SplitPrimes/Main.lean",
        37,
        "instance : HasSteadyGenerators where",
    ],
    "LocalCorrespondence.WD.rel": [
        "Reciprocity/RegularWeight/PadicGroups/LocalLanglands/Statement.lean",
        45,
        "rel : ∀ w, ρ w * N = nrm 1 w • (N * ρ w)",
    ],
    "Maass.HardSubspace₂.MatrixWeightRulesCost.instHasCostBitMergeColengthBound": [
        "GaussianModel/MaassForms/HardSubspace/Cost/Main.lean",
        92,
        "instance : HasCostBitMergeColengthBound",
    ],
    "MainClauses.ArithmeticGeometry.Model.OneRepresentation.mk": [
        "Results/Clauses/AutomorphicForms/AbstractNumberField/Statement.lean",
        30,
        "structure OneRepresentation (h : 0 < n) (π : Cusp k (Fin n)) (ρ : Rep F n) : Prop where",
    ],
    "RamanujanBound.HardFields.not_crossingBuilt": [
        "GaussianModel/Ramanujan/HardFields/WireCrossingDiagonalArgument/Main.lean",
        79,
        "theorem not_crossingBuilt (p : ℕ) [Fact p.Prime] : ¬ CrossingBuilt p",
    ],
    "RankTwoForms.Square.instExactFieldField": [
        "GaussianModel/RankTwo/Square/Interpolation/HeightBoundsCost/TiltedHeights.lean",
        184,
        "instance : ExactField Θ.field",
    ],
}


def locate(root):
    wanted = targets()
    needles = {PROOF.sub("", n) for n in wanted}
    candidates = defaultdict(list)
    for path, data in inputs(root):
        for name, line in matches(data, needles):
            candidates[name].append((path, line))
    index, absent = {}, {}
    for name in sorted(wanted):
        key = PROOF.sub("", name)
        options = candidates[key]
        if name == "RiemannHypothesis":
            index[name] = [
                "Mathlib/NumberTheory/LSeries/RiemannZeta.lean",
                185,
                "mathlib",
            ]
        elif name in EXTRA:
            path, line, snippet = EXTRA[name]
            assert snippet in (root / path).read_text().splitlines()[line - 1], name
            index[name] = [path, line, "context"]
        elif len(options) == 1:
            path, line = options[0]
            index[name] = [path, line, "command" if key == name else "parent"]
        else:
            absent[name] = options
    assert set(EXTRA) <= wanted
    return {"revision": REVISION, "locations": index, "missing_or_ambiguous": absent}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gln", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    if not __debug__:
        parser.error("checks require assertions")
    data = locate(args.gln.resolve())
    if args.output:
        assert args.output.resolve() != OUT.resolve()
        args.output.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")
    else:
        assert data == json.loads(OUT.read_bytes())
    print(Counter(v[2] for v in data["locations"].values()))
    print("unresolved", len(data["missing_or_ambiguous"]))


if __name__ == "__main__":
    main()

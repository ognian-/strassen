"""Replay the same reduction for the other use of the paired characters."""

import argparse
from hashlib import sha256
from pathlib import Path
from textwrap import dedent, indent

from .prepare import prepare

SOURCE = "Functoriality/AdmissibleClasses/TensorProducts/SplitPlaces.lean"
HASH = "0dbf98e140694633546f5c9d19c20cd701b1be2cd03e0d4bacc7f2278c98df45"


def other(gln):
    raw = (gln / SOURCE).read_bytes()
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("This recipe requires SplitPlaces at 9924a35")
    lines = raw.decode().splitlines(keepends=True)

    def cut(a, b):
        return "".join(lines[a - 1 : b])

    head = prepare(gln).split("\nnamespace SolubleTowers\n")[0]
    head = head.replace("import Rebuilt", "import GRebuilt")
    head += """
namespace AdmissibleClasses.T
open AutomorphicRepresentationsGL
open WeilDeligneTheory CharactersWithLocalConditions AutomorphyLiftingStatement
open AutomorphicTensorProduct BaseChangeAndInduction
open SolubleTowers (Gd)
open SolubleTowers.S1

"""
    claim = cut(83, 83)
    goal = claim.replace("step1G_of ", "step1G_reduced ").replace(
        "(hS : SolubleTowers.AlgebraicTwistSeparation) ", ""
    )
    data = cut(84, 95)
    model = cut(96, 113).replace(
        "BaseChangeAndInduction.UnitarityOfLifts.glob_sph gl ρ",
        "@BaseChangeAndInduction.UnitarityOfLifts.glob_sph gl K _ ρ",
    )
    initial, rest = model.split(" (lam t) ", 1)
    args = initial.split(" := hS ")[1]
    model = (
        f"  let D : SolubleTowers.GroupRingCancellation.Readings {args} := .mk (lam t) "
        + rest
    )
    fresh = indent(dedent(cut(115, 119)), "    ").rstrip()
    new = Path(__file__).with_name("AtPlace.lean.in").read_text()
    # a already denotes the given field inclusion.
    new = (
        new.replace("intro a T", "intro a₀ T")
        .replace("))) a 1", "))) a₀ 1")
        .replace("(show cjP (t a) ψ", "(show cjP (t a₀) ψ")
    )
    assert new.count("@@FRESH@@") == 1
    use = new.replace("@@FRESH@@", fresh)
    final = cut(126, 130).replace("b2 (g₁, g₁) ", "b2 ")
    final = final.replace("[h1] at this", "[D, h1] at this").replace(
        "rw [b1]", "change π ∈ D.S 1\n    rw [b1]"
    )
    restore = claim.replace("step1G_of ", "step1G_replacement ").replace(
        "(hS ", "(_hS "
    )
    tail = """  exact step1G_reduced I hM

end AdmissibleClasses.T
#print axioms AdmissibleClasses.T.step1G_reduced
#print axioms AdmissibleClasses.T.step1G_replacement
"""
    return head + goal + data + model + use + final + "\n" + restore + tail


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gln", type=Path)
    print(other(p.parse_args().gln), end="")

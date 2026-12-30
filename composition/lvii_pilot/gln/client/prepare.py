"""Materialize the direct number-field proof, preserving the original data."""

import argparse
from hashlib import sha256
from pathlib import Path
from textwrap import dedent, indent

SOURCE = "Functoriality/SmallRank/AutomorphicForms/SolubleTransfers/HeckeCharacterAction.lean"
HASH = "2818e0f4c5b3d8ce51fc64588cb074831f1f8b47a403cb5d7196260f3538f367"


def prepare(gln):
    raw = (gln / SOURCE).read_bytes()
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("This recipe requires HeckeCharacterAction at 9924a35")
    lines = raw.decode().splitlines(keepends=True)

    def cut(a, b):
        return "".join(lines[a - 1 : b])

    head = """import Rebuilt

open NumberField Filter
open scoped Classical Pointwise
set_option backward.isDefEq.respectTransparency false
set_option autoImplicit false
set_option maxHeartbeats 0
set_option maxRecDepth 8192
set_option Elab.async false
noncomputable section

namespace AutomorphicRepresentationsGL
end AutomorphicRepresentationsGL
namespace WeilDeligneTheory
end WeilDeligneTheory
namespace CharactersWithLocalConditions
end CharactersWithLocalConditions
namespace AutomorphyLiftingStatement
end AutomorphyLiftingStatement
namespace AutomorphicTensorProduct
end AutomorphicTensorProduct
namespace BaseChangeAndInduction
end BaseChangeAndInduction
namespace SolubleTowers.S1
end SolubleTowers.S1
namespace UnitaryConverseTheorem.SolubleBaseChangeInduction
end UnitaryConverseTheorem.SolubleBaseChangeInduction
open UnitaryConverseTheorem.SolubleBaseChangeInduction
  (AllAutomorphicInduction AllUnitaryCuspFormsHaveBaseChange)
attribute [local instance_reducible, local instance] SolubleTowers.S1.act

"""
    before = cut(357, 359).replace(" hiding WBC", "")
    goal = """theorem step1_diagonal
    (gl : BaseChangeAndInduction.Glob)
    (hM : Mark) (hC : SplitC)
    (hA : ForallAdmissibleCyclicExtensions fun _ _ _ _ _ _ _ _ C =>
      @AllAutomorphicInduction _ _ _ _ C.le ∧ @AllUnitaryCuspFormsHaveBaseChange _ _ _ _ C.le)
    (hN : NonUnitaryIsobaricCyclicTransfer) : Step1 := by
"""
    data = cut(361, 361) + cut(363, 370).replace("ai, bc, -", "ai, bc")
    model = cut(371, 388).replace(
        "BaseChangeAndInduction.UnitarityOfLifts.glob_sph gl ρ",
        "@BaseChangeAndInduction.UnitarityOfLifts.glob_sph gl K _ ρ",
    )
    initial, rest = model.split(" (lam t) ", 1)
    args = initial.split(" := hS ")[1]
    model = f"  let D : GroupRingCancellation.Readings {args} := .mk (lam t) " + rest
    fresh = indent(dedent(cut(390, 394)), "    ").rstrip()
    new = Path(__file__).with_name("AtPlace.lean.in").read_text()
    assert new.count("@@FRESH@@") == 1
    use = new.replace("@@FRESH@@", fresh)
    final = cut(401, 405).replace("b2 (g₁, g₁) ", "b2 ")
    final = final.replace("[h1] at this", "[D, h1] at this").replace(
        "rw [b1]", "change π ∈ D.S 1\n    rw [b1]"
    )
    restore = (
        cut(360, 360)
        .replace("theorem step1 ", "theorem step1_replacement ")
        .replace("(hS ", "(_hS ")
    )
    reduced = restore.replace("step1_replacement ", "step1_reduced ").replace(
        "(_hS : AlgebraicTwistSeparation) ", ""
    )
    tail = """
  refine step1_diagonal I.glob hM hC ?_ hN
  intro k K _ _ d s σ η C hd adm
  obtain ⟨ai,bc,-⟩ := hA k K d s σ η C hd adm
  exact ⟨ai,bc⟩

"""
    end = """
  exact step1_reduced I hM hC hA hN

end SolubleTowers
#print axioms SolubleTowers.step1_diagonal
#print axioms SolubleTowers.step1_reduced
#print axioms SolubleTowers.step1_replacement
"""
    return (
        head
        + before
        + goal
        + data
        + model
        + use
        + final
        + "\n"
        + reduced
        + tail
        + restore
        + end
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gln", type=Path)
    text = prepare(p.parse_args().gln)
    print(text, end="")

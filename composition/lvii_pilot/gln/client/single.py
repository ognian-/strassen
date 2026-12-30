"""Reproduce the two-reading experiment on one-variable Galois twists."""

import argparse
from hashlib import sha256
from pathlib import Path
from textwrap import dedent, indent

SOURCE = "Functoriality/SmallRank/AutomorphicForms/SystemsOfForms/ConjugateSystems.lean"
HASH = "680e6f0373594022034d93abd127447af835a7e5b4bb01999e7a2c2ab00e2609"
REMOVE = "(hS : AlgebraicTwistSeparation) "


def single(gln):
    raw = (gln / SOURCE).read_bytes()
    if sha256(raw).hexdigest() != HASH:
        raise ValueError("This recipe requires ConjugateSystems at 9924a35")
    lines = raw.decode().splitlines(keepends=True)

    def cut(a, b):
        return "".join(lines[a - 1 : b])

    def fit(a, b, spaces=4):
        return indent(dedent(cut(a, b)), " " * spaces)

    namespaces = (
        "AutomorphicRepresentationsGL",
        "WeilDeligneTheory",
        "CharactersWithLocalConditions",
        "AutomorphyLiftingStatement",
        "AutomorphicTensorProduct",
        "BaseChangeAndInduction",
        "SolubleTowers.N",
        "LocalLanglandsCorrespondence",
        "LocalLanglandsCorrespondence.ga",
        "SolubleTowers.DeepCharacterCliffordTheory",
        "SolubleTowers.Qb",
    )
    head = """import QRebuilt

set_option allowUnsafeReducibility true
attribute [local reducible] CharactersWithLocalConditions.Zb
set_option maxHeartbeats 800000
set_option maxRecDepth 8192
set_option autoImplicit false
set_option Elab.async false
"""
    head += "".join(f"namespace {s}\nend {s}\n" for s in namespaces)
    head += cut(365, 378).replace(" hiding WBC", "")
    law = (
        cut(240, 240)
        .replace("exists_char_conj_ratio_orderOf_gt", "exists_char_single_order")
        .replace("{Q} (hQ : Q.IsMaximal) ", "")
    )
    law += """    ∃ ψ ∈ U s P, orderOf (vl (fr K hP) (lm s i₀ ψ)) = N + 1 ∧
      ∀ i, i ≠ i₀ → vl (fr K hP) (lm s i ψ) = 1 := by
"""
    law += cut(242, 248)
    law += """  have M0 : n.natAbs * (N + 1) ≠ 0 :=
    Nat.mul_ne_zero (Int.natAbs_pos.mpr n0).ne' (Nat.succ_ne_zero N)
"""
    law += cut(250, 252)
    law += cut(253, 253).split(" ∪ ")[0] + "\n"
    law += cut(254, 259)
    law += """  refine ⟨⟨χ, f⟩, mem_unramified_of_hasUnramifiedValuesOn s c hP m, ?_, ?_⟩
  · rw [conjChar_value_eq_zpow_neg_deg (ψ := ⟨χ, f⟩) s c hP (m i₀) _ fw,
        ite_eq_left rfl, ← hn]
    have bound (l : ℕ) : (ζ ^ n) ^ l = 1 ↔ N + 1 ∣ l := by
      rw [← zpow_natCast, ← zpow_mul, pr.zpow_eq_one_iff_dvd, Int.natCast_dvd,
          Int.natAbs_mul, Int.natAbs_natCast]
      exact Nat.mul_dvd_mul_iff_left (Int.natAbs_pos.mpr n0)
    exact Nat.dvd_antisymm (orderOf_dvd_iff_pow_eq_one.mpr ((bound _).mpr dvd_rfl))
      ((bound _).mp (pow_orderOf_eq_one _))
  · intro i ne
    rw [conjChar_value_eq_zpow_neg_deg (ψ := ⟨χ, f⟩) s c hP (m i) _ fw,
        ite_eq_right fun e => ne (pk_injective_of_dec_inf_le s hP sp e), one_zpow]
"""
    fresh = (
        cut(271, 274)
        .replace("exists_char_conj_ratio_prod_ramified", "exists_char_pair_ramified")
        .replace("Fintype.card (GaloisCosetSpace F K) + 1", "2")
    )
    fresh += """      ∀ i, i ≠ i₀ → lm s i ψ / lm s i₀ ψ ∉ UnramifiedFiniteLevelCharacters K P := by
"""
    fresh += (
        cut(276, 291)
        .replace("fun J ne n un", "fun i ne un")
        .replace("vl ⟨_, ur gi⟩ _ =", "vl ⟨_, ur gi⟩ (lm s i ⟨χ, f⟩ / lm s i₀ ⟨χ, f⟩) =")
    )
    fresh += """  rw [map_div, v0, conjChar_value_eq_zpow_neg_deg (ψ := ⟨χ, f⟩) s c hP
      (i := i) (Finset.mem_union_left _ (Finset.mem_image_of_mem _
      (Finset.mem_erase.2 ⟨ne, Finset.mem_univ _⟩))) _ (mem_weilGroup_of_mem_inertia hP gi),
      one_zpow, one_div, inv_eq_one] at e
  rw [e, orderOf_one] at o
  omega
"""
    theory = (
        cut(410, 420)
        .replace("theorem core ", "theorem core_single ")
        .replace(REMOVE, "")
    )
    model = cut(421, 448)
    data, rest = model.split(" (lm s) ", 1)
    args = data.split(" := hS ")[1]
    theory += (
        f"  let D : SolubleTowers.GroupRingCancellation.Readings {args} := .mk (lm s) "
        + rest
    )
    theory += """  have fresh : D.PairwiseFresh := by
    intro i₀ i ne T
"""
    theory += (
        fit(450, 457)
        .replace("(Fintype.card (GaloisCosetSpace F K) + 1)", "2")
        .replace("exists_char_conj_ratio_prod_ramified", "exists_char_pair_ramified")
    )
    theory += fit(458, 458).replace("a2⟩)", "a2 i ne⟩")
    theory += """  have high : D.SingleMark (i1 F K) := by
    intro w
    let j := i1 F K
    let N := max (D.Y j w).card (LVII.Twists.others (fun a => D.Y a w) j).card
    obtain ⟨ψ,hψ,ho,off⟩ := exists_char_single_order s hX (pm w.1) w.2.1 j N
    exact ⟨ψ,hψ,ho.symm ▸ Nat.lt_succ_self N,off⟩
  obtain ⟨B, b1, b2⟩ := D.single_target fresh (i1 F K) high
  change S 1 = ∑ j, B j at b1
"""
    # State the place explicitly. Inferring it from Gd in this reduced
    # environment forces a very large dependent unification problem.
    theory += cut(460, 460)
    theory += """  let wP : AutomorphicTensorProduct.Pl K := (PolarisedDeformation.pt K P hP).v
  obtain ⟨a, ha, ea⟩ := same (K := K) hP (pm (K := K) wP) (pv (K := K) wP).symm
"""
    theory += cut(462, 462).replace("(PolarisedDeformation.pt K P hP).v", "wP")
    theory += """  let vP : W := ⟨wP, g'⟩
  have c1 := (b2 vP).1
  have c2 := (b2 vP).2
  have u1 := isUnramifiedWithClasses_bind WS (pm vP.1) (B (i1 F K)) c1
  have u2 := uY vP (i1 F K)
"""
    theory += cut(466, 473).replace("(PolarisedDeformation.pt K P hP).v", "wP")
    tail = (
        cut(474, 526)
        .replace(" hiding WBC", "")
        .replace("theorem sep1 ", "theorem sep1_reduced ")
        .replace(REMOVE, "")
        .replace("core I Z WS hA SY hS hX", "core_single I Z WS hA SY hX")
    )
    tail += (
        cut(478, 479)
        .replace("theorem sep1 ", "theorem sep1_replacement ")
        .replace("(hS :", "(_hS :")
    )
    tail += """  exact sep1_reduced I Z WS SY hA hX TF hE hD
end SolubleTowers.N
#print axioms SolubleTowers.Qb.exists_char_single_order
#print axioms SolubleTowers.Qb.exists_char_pair_ramified
#print axioms SolubleTowers.Qb.core_single
#print axioms SolubleTowers.N.sep1_reduced
#print axioms SolubleTowers.N.sep1_replacement
"""
    return head + law + fresh + theory + tail


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("gln", type=Path)
    print(single(p.parse_args().gln), end="")

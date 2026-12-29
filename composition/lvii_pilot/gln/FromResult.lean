import ProjectorUse

/- Check the exact projection from the type of the public result.
   To use against Results.Main in a full build, change the Challenge
   import in ProjectorUse.lean to Results.Main. -/
set_option autoImplicit false
noncomputable section
namespace LVII.Third

open AlgebraicGeometry CategoryTheory
open ReciprocityAllWeights.EtaleCohomologyOfVarieties
open MainClauses.ArithmeticGeometry.Projector

theorem clause (hw : type_of% @Results.hasse_weil_smooth_proper) : Endomorphisms :=
  hw.2.1.2.2.2.2.1

variable {k : CharactersWithLocalConditions.Fld} [NumberField k]
         {X : Scheme.{0}} {f : X ⟶ Spec (.of k)}
         {d : ℕ} (hX : IsVariety d f)
         (t : End (Over.mk f))

include hX in
theorem from_result (ht : t ^ 3 = 1) (hw : type_of% @Results.hasse_weil_smooth_proper) :
    (∀ (ℓ : ℕ) [Fact ℓ.Prime] (j),
      IsIdempotentElem (combination (pullBack ℓ 2) (geometric t).coeff j)) ∧
    ∃ n P, IsAutomorphicMotive
      (fun ℓ _ => combination (pullBack ℓ 2) (geometric t).coeff) 0 n P :=
  package hX t ht (clause hw)

#print axioms clause
#print axioms from_result

end LVII.Third

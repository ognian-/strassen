import Third
import Challenge

/- A test against the gln statement environment. No claim of a geometric
   construction of X or t is made here. Endomorphisms is a hypothesis. -/

set_option autoImplicit false
noncomputable section

namespace LVII.Third

open AlgebraicGeometry CategoryTheory
open ReciprocityAllWeights.EtaleCohomologyOfVarieties
open MainClauses.ArithmeticGeometry.Projector

variable {k : CharactersWithLocalConditions.Fld} [NumberField k]
         {X : Scheme.{0}} {f : X ⟶ Spec (.of k)}
         {d : ℕ} (hX : IsVariety d f)
         (t : End (Over.mk f))

include hX in
theorem package (ht : t ^ 3 = 1) (law : Endomorphisms) :
    (∀ (ℓ : ℕ) [Fact ℓ.Prime] (j),
      IsIdempotentElem (combination (pullBack ℓ 2) (geometric t).coeff j)) ∧
    ∃ n P, IsAutomorphicMotive
      (fun ℓ _ => combination (pullBack ℓ 2) (geometric t).coeff) 0 n P :=
  law k X f d hX ℚ (geometric t) (geometric_idem ht) 2 0

#print axioms package
end LVII.Third

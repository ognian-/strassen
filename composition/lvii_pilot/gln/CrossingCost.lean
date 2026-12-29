import GaussianModel.Foundations.PlanarCrossing.Main
import GaussianModel.Foundations.CostComplexityMeasures.Main

/- Apply the actual obstruction instance at the interface where the
   complexity family is constructed. Keep its field assumptions visible. -/
namespace LVII

open GaussianFoundations

theorem crossingCost (K : Type) [Field K] [CharZero K] :
    Nonempty (Cost.ComplexityMeasureFamily K) :=
  Cost.nonempty_complexityMeasureFamily K Seed.claim

#print axioms GaussianFoundations.Seed.claim
#print axioms GaussianFoundations.Cost.nonempty_complexityMeasureFamily
#print axioms LVII.crossingCost

end LVII

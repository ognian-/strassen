import Wave
import GaussianModel.Foundations.RiemannHypothesisAndCodes

/- Apply the actual solution for the ordinary zeta function.
   In particular there is no import of Challenge or Results.Main. -/
set_option autoImplicit false
noncomputable section
namespace LVII.Wave

open ComplexConjugate

example : _root_.RiemannHypothesis := GaussianFoundations.Main.riemann

variable {ι κ : Type}

theorem spectral_test (J : Finset κ) (s : κ → ℂ)
    (z : ∀ k ∈ J, ZeroAt (s k)) (m : κ → ℝ) (pos : ∀ k ∈ J, 0 < m k)
    (I : Finset ι) (t : ι → ℝ) (a : ι → ℂ) :
    0 ≤ (∑ i ∈ I, ∑ j ∈ I, a i * conj (a j) * kernel J s m (t i - t j)).re ∧
    ((∑ i ∈ I, ∑ j ∈ I, a i * conj (a j) * kernel J s m (t i - t j)).re = 0 ↔
      ∀ k ∈ J, (∑ i ∈ I, a i * wave (s k) (t i)) = 0) := by
  refine ⟨?_, invisible GaussianFoundations.Main.riemann J s z m pos I t a⟩
  rw [energy GaussianFoundations.Main.riemann J s z]
  exact Finset.sum_nonneg fun k hk => mul_nonneg (pos k hk).le (sq_nonneg _)

#print axioms GaussianFoundations.Main.riemann
#print axioms spectral_test

end LVII.Wave

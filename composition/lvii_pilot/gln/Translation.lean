import GaussianModel.Foundations.CodesAndCurves.Translation
import GaussianModel.Foundations.Flow.LieNoSmallSubgroups

/- A witness for the noncommutative variant of the final step in Code.Faithful.injective.
   The result still assumes the full Code on the source.  It needs no assumption of
   commutativity on the source or on the quotient. -/
noncomputable section
namespace LVII.Translation
open GaussianFoundations Filter Topology
variable {Z Y : Flow} {L : Lin} [World L] {π : Primes Z} (c : Code L π)

def stabilizer (g : Z) : Subgroup Z where
  carrier := {u | c.A (g*u) = c.A g}
  one_mem' := by simp
  mul_mem' := by
    intro x y hx hy
    change c.A (g*x) = c.A g at hx
    change c.A (g*y) = c.A g at hy
    change c.A (g*(x*y)) = c.A g
    rw [← mul_assoc, c.eq_mul hx, hy]
  inv_mem' := by
    intro x hx
    change c.A (g*x) = c.A g at hx
    change c.A (g*x⁻¹) = c.A g
    simpa [mul_assoc] using (c.eq_mul hx x⁻¹).symm

theorem closed (g : Z) : IsClosed (stabilizer c g : Set Z) :=
  isClosed_eq (c.uniformContinuous.continuous.comp (continuous_const.mul continuous_id)) continuous_const

theorem finite_quotient (f : Flow.Hom Z Y) (lie : Y.Lie)
    (compatible : ∀ u, Z.pos u = 0 → (∀ g, c.A (g*u) = c.A g) → f u = 1) :
    ∃ T : Finset Z, ∀ x y : Z, (∀ g ∈ T, c.A (g*x) = c.A (g*y)) → f x = f y := by
  classical
  obtain ⟨S, h⟩ := lie.exists_finset f (stabilizer c) (closed c) compatible
  refine ⟨insert 1 S, ?_⟩
  intro x y eq
  have p := c.pos_eq (eq 1 (by simp))
  have hz : Z.pos (x/y) = 0 := by simpa [sub_eq_zero] using p
  apply div_eq_one.mp
  rw [← map_div]
  refine h _ hz ?_
  intro g hg
  change c.A (g*(x/y)) = c.A g
  simpa [div_eq_mul_inv, mul_assoc] using c.eq_mul (eq g (by simp [hg])) y⁻¹

theorem finite_injective (lie : Z.Lie) (faith : c.Faithful) :
    ∃ T : Finset Z, Function.Injective (fun x : Z => fun g : T => c.A (g.val*x)) := by
  obtain ⟨S,h⟩ := finite_quotient c (Flow.Hom.id Z) lie faith
  refine ⟨S, fun {x y} eq => h x y ?_⟩
  exact fun g hg => congrFun eq ⟨g,hg⟩

theorem one_iff (faith : c.Faithful) :
    Function.Injective c.A ↔ ∀ x y, c.A x = c.A y → ∀ g, c.A (g*x) = c.A (g*y) := by
  constructor
  · intro inj x y h g
    rw [inj h]
  · intro stable x y h
    apply div_eq_one.mp
    refine faith _ (by simp [c.pos_eq h]) ?_
    intro g
    simpa [div_eq_mul_inv, mul_assoc] using c.eq_mul (stable x y h g) y⁻¹

#print axioms finite_quotient
#print axioms finite_injective
#print axioms one_iff
end LVII.Translation

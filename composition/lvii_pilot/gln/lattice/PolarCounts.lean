import Mathlib

/- The counts precede any passage to a logarithm or an L-function.
   c is the quadratic sign on the rational nonbranch points.
   e is the norm sign on each unordered conjugate pair. -/
set_option autoImplicit false
set_option maxHeartbeats 1500000
noncomputable section

namespace LVII.Polar

variable {α β : Type} [Fintype α] [Fintype β] [DecidableEq α]

def marked (c : α → ℤ) (x : α) : ℤ :=
  ∑ y, if y = x then 0 else 1 + c x * c y

def ordered (c : α → ℤ) : ℤ := ∑ x, marked c x

def twiceUnordered (c : α → ℤ) (e : β → ℤ) : ℤ :=
  ordered c + 2 * ∑ y, (1 - e y)

theorem one_mark (c : α → ℤ) (hc : ∀ x, c x * c x = 1) (x : α) :
    marked c x = (Fintype.card α : ℤ) - 2 + c x * ∑ y, c y := by
  have H (y : α) :
      (if y = x then (0 : ℤ) else 1 + c x * c y) =
      1 + c x * c y - (if y = x then 2 else 0) := by
    by_cases h : y = x
    · simp [h, hc]
    · simp [h]
  unfold marked
  simp_rw [H]
  rw [Finset.sum_sub_distrib, Finset.sum_add_distrib, ← Finset.mul_sum]
  simp
  ring

theorem two_marks (c : α → ℤ) (hc : ∀ x, c x * c x = 1) :
    ordered c = (Fintype.card α : ℤ)^2 - 2 * Fintype.card α + (∑ x, c x)^2 := by
  unfold ordered
  simp_rw [one_mark c hc]
  rw [Finset.sum_add_distrib, ← Finset.sum_mul]
  simp
  ring

theorem quotient (c : α → ℤ) (e : β → ℤ) (hc : ∀ x, c x * c x = 1)
    (D₂ b : ℤ) (hD : D₂ = Fintype.card α + 2 * (Fintype.card β : ℤ))
    (hb : 2 * b = (∑ x, c x)^2 + (Fintype.card α : ℤ) + 2 * ∑ y, e y) :
    twiceUnordered c e =
      (Fintype.card α : ℤ)^2 - 2 * Fintype.card α + D₂ + 2 * (∑ x, c x)^2 - 2 * b := by
  unfold twiceUnordered
  rw [two_marks c hc, Finset.sum_sub_distrib, hD, hb]
  simp
  ring

section Algebra
variable {R : Type} [CommRing R]

theorem square_trace (x y q : R) :
    (x^2 - 2*q) * (y^2 - 2*q) + 2*q^2 =
    (x*y+2*q)^2 - 2*q*(x+y)^2 + 2*q^2 := by ring

theorem cross_factor (x u v q T : R) (h : u*v = q) :
    (1-x*u*T+q*u^2*T^2) * (1-x*v*T+q*v^2*T^2) =
    1 - x*(u+v)*T + q*((x+u+v)^2-2*(x*(u+v)+2*q)+2*q)*T^2 -
      q^2*x*(u+v)*T^3 + q^4*T^4 := by
  subst q
  ring

theorem exterior_factor (r s u v q T : R) (h : r*s = q) (k : u*v = q) :
    (1-r*s*T)*(1-u*v*T)*(1-r*u*T)*(1-s*u*T)*(1-r*v*T)*(1-s*v*T) =
    (1-q*T)^2 * (1-(r+s)*(u+v)*T +
      q*((r+s+u+v)^2-2*((r+s)*(u+v)+2*q)+2*q)*T^2 -
      q^2*(r+s)*(u+v)*T^3 + q^4*T^4) := by
  rw [← cross_factor (r+s) u v q T k, h, k]
  have prod (w : R) :
      1-(r+s)*w*T+q*w^2*T^2 = (1-r*w*T)*(1-s*w*T) := by
    rw [← h]
    ring
  rw [prod u, prod v, sq]
  simp only [mul_assoc]

end Algebra

#print axioms one_mark
#print axioms two_marks
#print axioms quotient
#print axioms square_trace
#print axioms exterior_factor

end LVII.Polar

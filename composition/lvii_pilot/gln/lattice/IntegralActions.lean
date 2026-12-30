import Mathlib

/- A test on a lattice inclusion with finite denominator, followed by
   detection on two fixed spaces of an S₃ action in characteristic two.
   No automorphic comparison or integral action is postulated as an axiom. -/

namespace LVII.IntegralActions
variable {M V : Type*} [AddCommGroup M] [AddCommGroup V]

theorem saturated (R B : AddSubgroup M) (P : M →+ M)
    (h : R ≤ B) (hP : ∀ x ∈ B, P x ∈ B)
    (N : ℕ) (bound : ∀ x ∈ B, P^[N] x ∈ R)
    (step : ∀ x ∈ B, P x ∈ R → x ∈ R) :
    R = B := by
  refine le_antisymm h ?_
  induction N with
  | zero =>
    intro x hx
    simpa using bound x hx
  | succ n ih =>
    apply ih
    intro x hx
    have iter : ∀ m : ℕ, P^[m] x ∈ B := by
      intro m
      induction m with
      | zero => simpa using hx
      | succ m hm =>
        rw [Function.iterate_succ_apply']
        exact hP _ hm
    apply step _ (iter n)
    have t := bound x hx
    rw [Function.iterate_succ_apply'] at t
    exact t

theorem two_tests (D : AddSubgroup V) (z s : V →+ V)
    (two : ∀ x : V, x + x = 0)
    (s2 : ∀ x, s (s x) = x)
    (z3 : ∀ x, z (z (z x)) = x)
    (inv : ∀ x, s (z x) = z (z (s x)))
    (hs : ∀ x ∈ D, s x ∈ D) (hz : ∀ x ∈ D, z x ∈ D)
    (one : ∀ x ∈ D, s x = x → z x = x → x = 0)
    (rest : ∀ x ∈ D, s x = x → x + z x + z (z x) = 0 → x = 0) :
    ∀ x ∈ D, x = 0 := by
  have fixed : ∀ x ∈ D, s x = x → x = 0 := by
    intro x hx he
    have h1 := hz x hx
    have h2 := hz _ h1
    refine rest _ hx he (one _ (D.add_mem (D.add_mem hx h1) h2) ?_ ?_)
    · rw [map_add, map_add, he, inv x, he, inv (z x), inv x, he, z3]
      abel
    · rw [map_add, map_add, z3]
      abel
  intro x hx
  have t : x + s x = 0 := by
    apply fixed _ (D.add_mem hx (hs _ hx))
    rw [map_add, s2, add_comm]
  exact fixed _ hx (add_left_cancel (t.trans (two x).symm))

theorem same_order (R B : AddSubgroup M) (P : M →+ M)
    (h : R ≤ B) (hP : ∀ x ∈ B, P x ∈ B) (inj : Function.Injective P)
    (N : ℕ) (bound : ∀ x ∈ B, P^[N] x ∈ R)
    (red : R →+ V) (D : AddSubgroup V)
    (exact_red : ∀ x : R, red x = 0 → ∃ y ∈ R, P y = (x : M))
    (loss : ∀ x ∈ B, ∀ hx : P x ∈ R, red ⟨P x, hx⟩ ∈ D)
    (detected : ∀ x ∈ D, x = 0) :
    R = B := by
  apply saturated R B P h hP N bound
  intro x hx hpx
  obtain ⟨y, hy, e⟩ := exact_red _ (detected _ (loss x hx hpx))
  have eq : y = x := inj e
  exact eq ▸ hy

end LVII.IntegralActions

#print axioms LVII.IntegralActions.saturated
#print axioms LVII.IntegralActions.two_tests
#print axioms LVII.IntegralActions.same_order

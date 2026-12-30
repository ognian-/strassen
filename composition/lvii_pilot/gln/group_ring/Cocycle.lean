import Separate

noncomputable section
open scoped Classical
open Filter
open SolubleTowers.GroupRingCancellation
namespace SolubleTowers.GroupRingCancellation.Readings

variable {Ψ Ψ' 𝒞 W I : Type} [CommGroup Ψ] [CommGroup Ψ'] [MulAction Ψ 𝒞] [Fintype I]
  (d : Readings Ψ Ψ' 𝒞 W I)

theorem swap_sub {x y z w : 𝒞 →₀ ℤ} (h : x-y=z-w) : x-z=y-w := by
  calc
    x-z = (x-y)-z+y := by abel
    _ = y-w := by rw [h]; abel

/-- The cocycle at one pair of labels has a primitive. Only the symmetry
    obtained by reversing two differences is required. -/
theorem primitive (fresh : d.PairwiseFresh) (i j : I) (hji : j ≠ i)
    (C : Ψ' → 𝒞 →₀ ℤ) (hr : ∀ᶠ w in cofinite, d.RegularAt C w)
    (h : ∀ a b, C a - act (d.lam j b / d.lam i b) (C a) =
      C b - act (d.lam j a / d.lam i a) (C b)) :
    ∃ X, ∀ a, C a = X - act (d.lam j a / d.lam i a) X := by
  have pin (t : Ψ') : ∃ w, t ∈ d.U w ∧ ∃ X, ∀ a ∈ d.U w,
      C a = X - act (d.lam j a / d.lam i a) X := by
    obtain ⟨w,⟨hw,ht⟩,b,_,hbad⟩ :=
      d.at_cofinite fresh i j hji ∅ (hr.and (d.h2 t))
    refine ⟨w,ht,d.fl w (C b),?_⟩
    intro a ha
    have e := congrArg (d.fl w) (h a b)
    rwa [map_sub, map_sub, d.sphericalPart_eq_self_of_spherical (hw a ha),
      d.fl_act_eq_zero_of_notMem_of_sph hbad (hw a ha), sub_zero,
      d.fl_act_comm_of_mem (d.ratio_good ha i j)] at e
  obtain ⟨w,_,X,hX⟩ := pin 1
  refine ⟨X,?_⟩
  intro t
  obtain ⟨v,ht,Y,hY⟩ := pin t
  obtain ⟨u,hu,b,hb,hbad⟩ :=
    d.at_cofinite fresh i j hji {w,v} (d.sph_often (X - Y))
  have e := (hX b (hb w (by simp))).symm.trans (hY b (hb v (by simp)))
  have eq : X - Y = act (d.lam j b / d.lam i b) (X - Y) := by
    rw [map_sub]
    exact swap_sub e
  have he := congrArg (d.fl u) eq
  rw [d.sphericalPart_eq_self_of_spherical hu,
      d.fl_act_eq_zero_of_notMem_of_sph hbad hu] at he
  rw [sub_eq_zero.mp he]
  exact hY t ht

def diff (j : I) (a : Ψ') (x : 𝒞 →₀ ℤ) (i : I) :=
  act (d.lam i a) x - act (d.lam j a) x

theorem primitive_diff (fresh : d.PairwiseFresh) (i j : I) (hji : j ≠ i)
    (Y : Ψ' → 𝒞 →₀ ℤ) (hr : ∀ᶠ w in cofinite, d.RegularAt Y w)
    (h : ∀ a b, d.diff j b (Y a) i = d.diff j a (Y b) i) :
    ∃ X, ∀ a, Y a = d.diff j a X i := by
  let C := fun a => act (d.lam i a)⁻¹ (Y a)
  have hc : ∀ᶠ w in cofinite, d.RegularAt C w := by
    filter_upwards [hr] with w hw
    exact fun a ha => d.sph_act ((d.Un w).inv_mem (d.h1 w a i ha)) (hw a ha)
  have norm (a b : Ψ') :
      act (d.lam i a * d.lam i b)⁻¹ (d.diff j b (Y a) i) =
        C a - act (d.lam j b / d.lam i b) (C a) := by
    change _ = act (d.lam i a)⁻¹ _ - act _ (act (d.lam i a)⁻¹ _)
    rw [diff, map_sub, ← act_mul, ← act_mul, ← act_mul,
        mul_inv, mul_assoc, inv_mul_cancel, mul_one, div_eq_mul_inv]
    congr 3
    simp only [mul_left_comm,mul_comm]
  obtain ⟨X,hX⟩ := d.primitive fresh i j hji C hc (fun a b => by
    rw [← norm a b, ← norm b a, h a b, mul_comm (d.lam i a)])
  refine ⟨X,fun a => ?_⟩
  have e := congrArg (act (d.lam i a)) (hX a)
  dsimp only [C] at e
  rwa [← act_mul, mul_inv_cancel, act_one, map_sub, ← act_mul,
    div_eq_mul_inv, mul_comm (d.lam i a) _, mul_assoc, inv_mul_cancel, mul_one] at e
end SolubleTowers.GroupRingCancellation.Readings

import Cocycle

noncomputable section
open scoped Classical
open Filter
open SolubleTowers.GroupRingCancellation
namespace SolubleTowers.GroupRingCancellation.Readings

variable {Ψ Ψ' 𝒞 W I : Type} [CommGroup Ψ] [CommGroup Ψ'] [MulAction Ψ 𝒞] [Fintype I]
  (d : Readings Ψ Ψ' 𝒞 W I)

/-- Only cofinite agreement is needed for the splitting step. -/
def Expands (s : Finset I) (F : Ψ' → 𝒞 →₀ ℤ) : Prop :=
  ∃ Y : I → W → B, ∀ a, ∀ᶠ w in cofinite,
    d.e w (F a) = ∑ i ∈ s, d.sv w (d.lam i a) * Y i w

def shift (j : I) (b : Ψ') (F : Ψ' → 𝒞 →₀ ℤ) (a : Ψ') :=
  F (b*a) - act (d.lam j b) (F a)

theorem shift_regular {F : Ψ' → 𝒞 →₀ ℤ}
    (hr : ∀ᶠ w in cofinite, d.RegularAt F w) (j : I) (b : Ψ') :
    ∀ᶠ w in cofinite, d.RegularAt (d.shift j b F) w := by
  filter_upwards [hr, d.h2 b] with w hw hb
  intro a ha
  have H := hw (b*a) ((d.U w).mul_mem hb ha)
  have K := d.sph_act (d.h1 w b j hb) (hw a ha)
  rw [shift, sph, map_sub, d.sphericalPart_eq_self_of_spherical H,
      d.sphericalPart_eq_self_of_spherical K]

theorem shift_expands {s : Finset I} {j : I} (hj : j ∉ s)
    {F : Ψ' → 𝒞 →₀ ℤ} (he : d.Expands (insert j s) F) (b : Ψ') :
    d.Expands s (d.shift j b F) := by
  obtain ⟨Y,hY⟩ := he
  refine ⟨fun i w => (d.sv w (d.lam i b) - d.sv w (d.lam j b)) * Y i w,?_⟩
  intro a
  filter_upwards [hY (b*a), hY a, d.h2 b, d.sph_often (F a)] with w hba ha hb hf
  rw [shift, map_sub, d.e_act (d.h1 w b j hb) hf, hba, ha,
      Finset.mul_sum, ← Finset.sum_sub_distrib, Finset.sum_insert hj]
  simp only [map_mul]
  rw [mul_assoc, sub_self, zero_add]
  refine Finset.sum_congr rfl fun i _ => ?_
  ring

theorem shift_comm (j : I) (a b : Ψ') (F : Ψ' → 𝒞 →₀ ℤ) :
    d.shift j a (d.shift j b F) = d.shift j b (d.shift j a F) := by
  funext t
  simp only [shift, map_sub, ← act_mul]
  rw [show b*(a*t)=a*(b*t) by ac_rfl, mul_comm (d.lam j b) (d.lam j a)]
  abel

theorem shift_packet (j : I) (b : Ψ') (s : Finset I) (X : I → 𝒞 →₀ ℤ) :
    d.shift j b (d.packet s X) = d.packet s (fun i => d.diff j b (X i) i) := by
  funext a
  rw [shift, packet, packet, packet, map_sum, ← Finset.sum_sub_distrib]
  refine Finset.sum_congr rfl fun i _ => ?_
  simp only [diff, map_sub, ← act_mul, map_mul]
  rw [mul_comm (d.lam i b), mul_comm (d.lam j b)]

/-- A cofinite local expansion has a unique global signed expansion.
    This does not assume either of the source's last two hypotheses. -/
theorem split (fresh : d.PairwiseFresh) (s : Finset I) (F : Ψ' → 𝒞 →₀ ℤ)
    (hr : ∀ᶠ w in cofinite, d.RegularAt F w) (he : d.Expands s F) :
    ∃ X : I → 𝒞 →₀ ℤ, F = d.packet s X := by
  induction s using Finset.induction_on generalizing F with
  | empty =>
    obtain ⟨_,h⟩ := he
    refine ⟨0,funext fun a => ?_⟩
    rw [packet,Finset.sum_empty]
    exact d.eq_zero_of_eventually_satake_eq_zero _ (by simpa using h a)
  | insert j s hj ih =>
    choose Y hY using fun a => ih (d.shift j a F) (d.shift_regular hr j a)
      (d.shift_expands hj he a)
    have solve (i : I) (hi : i ∈ s) : ∃ X, ∀ a, Y a i = d.diff j a X i := by
      refine d.primitive_diff fresh i j (fun h => hj (h.symm ▸ hi))
        (fun a => Y a i) ?_ ?_
      · filter_upwards [hr] with w hw
        intro a ha
        apply d.regular_coeff fresh (s := s) (X := Y a) _ i hi
        rw [← hY]
        intro b hb
        rw [shift, sph, map_sub, d.sphericalPart_eq_self_of_spherical
          (hw (a*b) ((d.U w).mul_mem ha hb)),
          d.sphericalPart_eq_self_of_spherical (d.sph_act (d.h1 w a j ha) (hw b hb))]
      · intro a b
        have h := d.shift_comm j b a F
        rw [hY, hY, shift_packet, shift_packet] at h
        exact d.unique fresh ∅ s (fun _ _ => congrFun h _) i hi
    have solve' (i : I) : ∃ X, i ∈ s → ∀ a, Y a i = d.diff j a X i := by
      by_cases h : i ∈ s
      · obtain ⟨z,hz⟩ := solve i h
        exact ⟨z,fun _ => hz⟩
      exact ⟨0,fun t => (h t).elim⟩
    choose X hX using solve'
    have hG (a : Ψ') : d.shift j a F = d.shift j a (d.packet s X) := by
      rw [hY,shift_packet]
      funext t
      exact Finset.sum_congr rfl fun i hi => by rw [hX i hi]
    let r := F 1 - d.packet s X 1
    have hh (a : Ψ') : F a = act (d.lam j a) r + d.packet s X a := by
      have u := congrFun (hG a) 1
      rw [shift,shift,mul_one] at u
      dsimp only [r]
      rw [map_sub]
      exact sub_eq_iff_eq_add.mp (swap_sub u)
    refine ⟨Function.update X j r,funext fun a => ?_⟩
    rw [hh,packet,packet,Finset.sum_insert hj,Function.update_self]
    congr 1
    exact Finset.sum_congr rfl fun i hi => by
      rw [Function.update_of_ne (show i ≠ j from fun h => hj (h ▸ hi))]

theorem assembly (fresh : d.PairwiseFresh) :
    ∃ X : I → 𝒞 →₀ ℤ, (∀ a, d.packet Finset.univ X a = tz (d.S a)) ∧
      (∀ i w, d.sph w (X i)) ∧ (∀ i x, 0 ≤ X i x) := by
  let F : Ψ' → 𝒞 →₀ ℤ := fun t => tz (d.S t)
  have hr (w : W) : d.RegularAt F w :=
    fun t ht => d.spherical_ofMultiset_iff.mpr (d.h8 t w ht).1
  have he : d.Expands Finset.univ F :=
    ⟨fun i w => tb (d.Y i w), fun t => (d.h2 t).mono fun _ ht => d.e_S ht⟩
  obtain ⟨X,hX⟩ := d.split fresh Finset.univ F (Eventually.of_forall hr) he
  have h (a) : d.packet Finset.univ X a = tz (d.S a) := congrFun hX.symm a
  refine ⟨X,h,fun i w => ?_,d.effective fresh h⟩
  exact d.regular_coeff fresh (s := Finset.univ) (X := X) (hX ▸ hr w) i (Finset.mem_univ _)

end SolubleTowers.GroupRingCancellation.Readings

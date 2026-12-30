import Readings

noncomputable section
open scoped Classical
open Filter
open SolubleTowers.GroupRingCancellation
namespace SolubleTowers.GroupRingCancellation.Readings

variable {Ψ Ψ' 𝒞 W I : Type} [CommGroup Ψ] [CommGroup Ψ'] [MulAction Ψ 𝒞] [Fintype I]
  (d : Readings Ψ Ψ' 𝒞 W I)

/-- Separate one pair at a fresh place, staying unramified on a finite set. -/
def PairwiseFresh : Prop :=
  ∀ i j : I, j ≠ i → ∀ T : Finset W, ∃ w ∉ T, ∃ t : Ψ',
    (∀ v ∈ T, t ∈ d.U v) ∧ d.lam j t / d.lam i t ∉ d.Un w

def Good (T : Finset W) (t : Ψ') : Prop := ∀ w ∈ T, t ∈ d.U w

def RegularAt (F : Ψ' → 𝒞 →₀ ℤ) (w : W) : Prop :=
  ∀ t ∈ d.U w, d.sph w (F t)

def packet (s : Finset I) (X : I → 𝒞 →₀ ℤ) (t : Ψ') :=
  ∑ i ∈ s, act (d.lam i t) (X i)

theorem at_cofinite (fresh : d.PairwiseFresh) (i j : I) (hji : j ≠ i)
    (T : Finset W) {P : W → Prop} (hP : ∀ᶠ w in cofinite, P w) :
    ∃ w, P w ∧ ∃ t, d.Good T t ∧ d.lam j t / d.lam i t ∉ d.Un w := by
  have hf := eventually_cofinite.mp hP
  obtain ⟨w, hw, t, ht, h⟩ := fresh i j hji (T ∪ hf.toFinset)
  have he : P w := by simpa using (Finset.notMem_union.mp hw).2
  exact ⟨w, he,t, fun v hv => ht v (Finset.mem_union_left _ hv), h⟩

theorem sph_often (f : 𝒞 →₀ ℤ) : ∀ᶠ w in cofinite, d.sph w f :=
  ((Filter.eventually_all_finset f.support).2 fun ρ _ => d.h3 ρ).mono fun _ h =>
    d.sph_iff.2 fun x hx => h x (Finsupp.mem_support_iff.2 hx)

theorem ratio_good {v : W} {a : Ψ'} (ha : a ∈ d.U v) (i j : I) :
    d.lam j a / d.lam i a ∈ d.Un v :=
  (d.Un v).div_mem (d.h1 v a j ha) (d.h1 v a i ha)

theorem ratio_mul (i j : I) (a b : Ψ') :
    d.lam j (a*b) / d.lam i (a*b) =
      (d.lam j a / d.lam i a) * (d.lam j b / d.lam i b) := by
  rw [map_mul, map_mul, mul_div_mul_comm]

/-- One selector protects the prescribed places and handles every rival.
    Its witness of ramification may use a different place for each rival. -/
theorem selector (fresh : d.PairwiseFresh) (T : Finset W) (s : Finset I) (i : I)
    {P : W → Prop} (hP : ∀ᶠ w in cofinite, P w) :
    ∃ t, d.Good T t ∧ ∃ R : Finset W, ∀ j ∈ s, j ≠ i →
      ∃ w ∈ R, P w ∧ d.lam j t / d.lam i t ∉ d.Un w := by
  induction s using Finset.induction_on with
  | empty => exact ⟨1,fun v _ => (d.U v).one_mem,∅,by simp⟩
  | insert j s _ ih =>
    obtain ⟨a, ha, R, hR⟩ := ih
    by_cases hj : j = i
    · refine ⟨a,ha,R,fun k hk hki => hR k ?_ hki⟩
      exact (Finset.mem_insert.mp hk).resolve_left (by simpa [hj] using hki)
    obtain ⟨w, ⟨hp,haw⟩, b, hb, hbad⟩ :=
      d.at_cofinite fresh i j hj (T ∪ R) (hP.and (d.h2 a))
    refine ⟨a*b, fun v hv => (d.U v).mul_mem (ha v hv)
      (hb v (Finset.mem_union_left _ hv)), insert w R, ?_⟩
    intro k hk hki
    rcases Finset.mem_insert.mp hk with rfl | hk
    · refine ⟨w,Finset.mem_insert_self _ _,hp,?_⟩
      rw [ratio_mul, (d.Un w).mul_mem_cancel_left (d.ratio_good haw i _)]
      exact hbad
    obtain ⟨v,hv,hpv,hav⟩ := hR k hk hki
    refine ⟨v,Finset.mem_insert_of_mem hv,hpv,?_⟩
    rw [ratio_mul, (d.Un v).mul_mem_cancel_right
      (d.ratio_good (hb v (Finset.mem_union_right _ hv)) i k)]
    exact hav

/-- An exact readback at any single coefficient. -/
theorem coefficient (fresh : d.PairwiseFresh) (T : Finset W)
    (s : Finset I) (X : I → 𝒞 →₀ ℤ) (i : I) (hi : i ∈ s) (x : 𝒞) :
    ∃ t, d.Good T t ∧ (act (d.lam i t)⁻¹ (d.packet s X t)) x = X i x := by
  have hp : ∀ᶠ w in cofinite, d.Sp w x ∧ ∀ j ∈ s, d.sph w (X j) :=
    (d.h3 x).and (Filter.eventually_all_finset s |>.mpr fun j _ => d.sph_often (X j))
  obtain ⟨t, ht, R, hR⟩ := d.selector fresh T s i hp
  refine ⟨t,ht,?_⟩
  rw [packet, map_sum, Finsupp.finsetSum_apply, Finset.sum_eq_single_of_mem i hi]
  · rw [← act_mul, inv_mul_cancel, act_one]
  intro j hj hji
  obtain ⟨v,_,⟨hs,hX⟩,hn⟩ := hR j hj hji
  have h := d.fl_act_eq_zero_of_notMem_of_sph hn (hX j hj)
  rw [← act_mul, mul_comm, ← div_eq_mul_inv]
  have hh := DFunLike.congr_fun h x
  simpa [sphericalPart_apply, Finsupp.filter_apply, hs] using hh

theorem unique (fresh : d.PairwiseFresh) (T : Finset W) (s : Finset I)
    {X Y : I → 𝒞 →₀ ℤ} (h : ∀ t, d.Good T t → d.packet s X t = d.packet s Y t)
    (i : I) (hi : i ∈ s) : X i = Y i := by
  ext x
  obtain ⟨t,ht,e⟩ := d.coefficient fresh T s (fun j => X j - Y j) i hi x
  have hz : d.packet s (fun j => X j - Y j) t = 0 := by
    simpa [packet, map_sub, Finset.sum_sub_distrib] using sub_eq_zero.mpr (h t ht)
  simpa [hz, sub_eq_zero] using e.symm

theorem regular_coeff (fresh : d.PairwiseFresh) {w : W} {s : Finset I}
    {X : I → 𝒞 →₀ ℤ} (h : d.RegularAt (d.packet s X) w)
    (i : I) (hi : i ∈ s) : d.sph w (X i) := by
  refine d.unique fresh {w} s (X := fun j => d.fl w (X j)) (Y := X) ?_ i hi
  intro t ht
  have htw := ht w (Finset.mem_singleton_self w)
  calc
    _ = d.fl w (d.packet s X t) := by
      rw [packet,packet,map_sum]
      exact Finset.sum_congr rfl fun j _ =>
        (d.fl_act_comm_of_mem (d.h1 w t j htw) (X j)).symm
    _ = _ := h t htw

theorem effective (fresh : d.PairwiseFresh) {X : I → 𝒞 →₀ ℤ}
    (h : ∀ t, d.packet Finset.univ X t = tz (d.S t)) (i : I) (x : 𝒞) : 0 ≤ X i x := by
  obtain ⟨t,_,e⟩ := d.coefficient fresh ∅ Finset.univ X i (Finset.mem_univ _) x
  rw [← e,h,act_multisetToFinsuppInt,multisetToFinsuppInt_apply]
  exact Int.natCast_nonneg _
end SolubleTowers.GroupRingCancellation.Readings

import TwistPrefix

/- The original prefix ends at the closed section on line 573.
   The new proof uses only the first closed section (through line 203).
   The setup records both the source and the import change. -/
noncomputable section
open scoped Classical
open SolubleTowers.GroupRingCancellation
namespace LVII.Twists

def moment (k : ℕ) : B →ₐ[ℤ] ℂ :=
  MonoidAlgebra.lift ℤ ℂ ℂ
    {toFun := fun x => x ^ k
     map_one' := one_pow _
     map_mul' := fun x y => mul_pow x y k}

@[simp] theorem moment_sg (k : ℕ) (x : ℂ) : moment k (sg x) = x ^ k := by
  simp [moment, sg, MonoidAlgebra.lift_single]

theorem moment_apply (k : ℕ) (v : B) :
    moment k v = ∑ x ∈ v.coeff.support, (v.coeff x : ℂ) * x ^ k := by
  simp [moment, MonoidAlgebra.lift_apply', Finsupp.sum]

def p (s : Multiset ℂ) (k : ℕ) := (s.map (· ^ k)).sum

theorem moment_tb (k : ℕ) (s : Multiset ℂ) : moment k (tb s) = p s k := by
  induction s using Multiset.induction_on with
  | empty => simp [p]
  | cons a m ih => rw [tb_cons_eq_sg_add, map_add, moment_sg, ih]; simp [p]

/-- The order requirement is checked only in the first n positive degrees.
    This includes infinite-order factors. -/
def Clear {ι : Type} (s : Finset ι) (ζ : ι → ℂˣ) (n : ℕ) : Prop :=
  ∀ i ∈ s, ∀ k : ℕ, 0 < k → k ≤ n → (ζ i : ℂ) ^ k ≠ 1

theorem clear_of_order {ι : Type} (s : Finset ι) (ζ : ι → ℂˣ) (n : ℕ)
    (h : ∀ i ∈ s, n < orderOf (ζ i)) : Clear s ζ n := by
  intro i hi k hk hkn he
  apply pow_ne_one_of_lt_orderOf hk.ne' (hkn.trans_lt (h i hi))
  exact Units.ext (by simpa using he)

theorem low_moments {ι : Type} (s : Finset ι) (ζ : ι → ℂˣ) (n : ℕ)
    (hN : Clear s ζ n) (v : B) (h : (∏ i ∈ s, (1 - sg (ζ i))) * v = 0)
    (k : ℕ) (hk : 0 < k) (hkn : k ≤ n) : moment k v = 0 := by
  have he := congrArg (moment k) h
  rw [map_mul, map_zero, map_prod] at he
  refine (mul_eq_zero.mp he).resolve_left (Finset.prod_ne_zero_iff.mpr ?_)
  intro i hi
  rw [map_sub, map_one, moment_sg]
  exact sub_ne_zero.mpr (Ne.symm (hN i hi k hk hkn))

/-- Drop the factor 2^s.card from the original support hypothesis. -/
theorem cancel_support {ι : Type} (s : Finset ι) (ζ : ι → ℂˣ) (v : B)
    (h0 : v.coeff 0 = 0) (hN : Clear s ζ v.coeff.support.card)
    (h : (∏ i ∈ s, (1 - sg (ζ i))) * v = 0) : v = 0 := by
  let S := v.coeff.support
  let e : Fin S.card ≃ S := S.equivFin.symm
  let f : Fin S.card → ℂ := fun i => (e i).val
  have hf : Function.Injective f := Subtype.val_injective.comp e.injective
  let c : Fin S.card → ℂ := fun i => (v.coeff (f i) : ℂ) * f i
  have he : c = 0 := by
    refine Matrix.eq_zero_of_forall_pow_sum_mul_pow_eq_zero hf ?_
    intro k
    have hh := low_moments s ζ _ hN v h (k.val + 1) (by omega) k.isLt
    rw [moment_apply] at hh
    calc
      _ = ∑ i : Fin S.card, (v.coeff (f i) : ℂ) * f i ^ (k.val + 1) := by
            refine Finset.sum_congr rfl fun i _ => ?_
            dsimp [c]
            rw [pow_succ', mul_assoc]
      _ = ∑ i : S, (v.coeff i.val : ℂ) * i.val ^ (k.val + 1) :=
            Equiv.sum_comp e (fun i => (v.coeff i.val : ℂ) * i.val ^ (k.val + 1))
      _ = 0 := (Finset.sum_coe_sort S (fun x => (v.coeff x : ℂ) * x ^ (k.val + 1))).trans hh
  by_contra hv
  obtain ⟨x, hx⟩ := Finsupp.support_nonempty_iff.mpr
      (show v.coeff ≠ 0 from fun z => hv (MonoidAlgebra.coeff_eq_zero.mp z))
  obtain ⟨i, hi⟩ := e.surjective (⟨x,hx⟩ : S)
  have hx0 : x ≠ 0 := by
    rintro rfl
    exact (Finsupp.mem_support_iff.mp hx) h0
  have hz : (v.coeff x : ℂ) * x = 0 := by
    simpa [c, f, hi] using congrFun he i
  have hx' : (v.coeff x : ℂ) ≠ 0 := by exact_mod_cast Finsupp.mem_support_iff.mp hx
  exact mul_ne_zero hx' hx0 hz

theorem newton (a : Multiset ℂ) (k : ℕ) :
    (k : ℂ) * a.esymm k = (-1 : ℂ) ^ (k+1) *
      ∑ i ∈ Finset.HasAntidiagonal.antidiagonal k with i.1 < k, (-1 : ℂ) ^ i.1 * a.esymm i.1 * p a i.2 := by
  let f : a → ℂ := fun x => (x : ℂ)
  let F : MvPolynomial a ℂ →ₐ[ℂ] ℂ := MvPolynomial.aeval f
  have hp (j : ℕ) : F (MvPolynomial.psum a ℂ j) = p a j := by
    simp only [F, f, MvPolynomial.psum, map_sum, map_pow, MvPolynomial.aeval_X]
    change ((Finset.univ : Finset a).val.map fun x : a => (x : ℂ) ^ j).sum = _
    rw [Multiset.map_univ a (· ^ j)]
    rfl
  have hs (j : ℕ) : F (MvPolynomial.esymm a ℂ j) = a.esymm j := by
    exact (MvPolynomial.aeval_esymm_eq_multiset_esymm a ℂ j f).trans
      (congrArg (fun m : Multiset ℂ => m.esymm j) (Multiset.map_univ_coe a))
  have h := congrArg F (MvPolynomial.mul_esymm_eq_sum a ℂ k)
  simpa only [map_mul, map_natCast, map_sum, map_pow, map_neg, map_one, hs, hp] using h

theorem determined (a b : Multiset ℂ) (hc : a.card = b.card)
    (h : ∀ k : ℕ, 0 < k → k ≤ a.card → p a k = p b k) : a = b := by
  have es (k : ℕ) (hk : k ≤ a.card) : a.esymm k = b.esymm k := by
    induction k using Nat.strong_induction_on with
    | h k ih =>
      by_cases he : k = 0
      · simp [he]
      apply mul_left_cancel₀ (show (k : ℂ) ≠ 0 by exact_mod_cast he)
      rw [newton, newton]
      congr 1
      refine Finset.sum_congr rfl fun i hi => ?_
      obtain ⟨hs, hl⟩ := Finset.mem_filter.mp hi
      have hh := Finset.HasAntidiagonal.mem_antidiagonal.mp hs
      rw [ih _ hl (by omega), h _ (by omega) (by omega)]
  have he : (a.map fun x => Polynomial.X - Polynomial.C x).prod =
      (b.map fun x => Polynomial.X - Polynomial.C x).prod := by
    rw [Multiset.prod_X_sub_X_eq_sum_esymm, Multiset.prod_X_sub_X_eq_sum_esymm, ← hc]
    refine Finset.sum_congr rfl fun k hk => ?_
    rw [es k (Nat.le_of_lt_succ (Finset.mem_range.mp hk))]
  simpa only [Polynomial.roots_multiset_prod_X_sub_C] using congrArg Polynomial.roots he

/-- With equal sizes only the mass on ONE side is charged. -/
theorem cancel_mass {ι : Type} (s : Finset ι) (ζ : ι → ℂˣ)
    (a b : Multiset ℂ) (hc : a.card = b.card) (hN : Clear s ζ a.card)
    (h : (∏ i ∈ s, (1 - sg (ζ i))) * (tb a - tb b) = 0) : a = b := by
  refine determined a b hc fun k hk hkn => ?_
  have he := low_moments s ζ _ hN _ h k hk hkn
  rwa [map_sub, moment_tb, moment_tb, sub_eq_zero] at he

end LVII.Twists
#print axioms LVII.Twists.cancel_support
#print axioms LVII.Twists.cancel_mass

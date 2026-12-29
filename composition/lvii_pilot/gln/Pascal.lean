import GaussianModel.Varieties.Pascal.Lucas

/-!
The column identity adapts the indexing argument of check_lucas from
constantterm/gln, revision 9924a353b78b2920c20fdf585ae0e302d6206451,
GaussianModel/Varieties/Pascal/Lucas.lean (Apache-2.0, GLN-LICENSE.txt).
Changes here include a general linear input identity and the converse for
the entire matrix, including the row cutoff, over a commutative ring.
-/
noncomputable section
namespace LVII.Pascal

open GaussianVarieties.Pascal Polynomial Matrix
open scoped Kronecker

variable {A : Type} [CommRing A] [Nontrivial A] {n q p k K : ℕ}

def transfer (n q p k K : ℕ) (b : A) :=
  matrixOf (n * q) (check (some b) K) * lucas (n * q) n p *
    spread (n * q) (1 - matrixOf n (check (some b) k))

def probe (p k K : ℕ) (b : A) (s u : ℕ) : A[X] →ₗ[A] A :=
  lcoeff A u ∘ₗ remainder b K ∘ₗ LinearMap.mulRight A (X ^ s) ∘ₗ
    (expand A p).toLinearMap ∘ₗ (1 - remainder b k)

theorem read (le : p ≤ q) (b : A) (u : Fin (n * q)) (r : Fin n) (s : Fin q) :
    transfer n q p k K b u (finProdFinEquiv (r,s)) =
      probe p k K b s.val u.val (X ^ r.val) := by
  let T := lcoeff A u ∘ₗ remainder b K ∘ₗ LinearMap.mulRight A (X ^ s.val) ∘ₗ
    (expand A p).toLinearMap
  have slice (i : Fin n) :
      (matrixOf (n * q) (remainder b K) * lucas (n * q) n p : Matrix _ _ A) u
        (finProdFinEquiv (i,s)) = T (X ^ i.val) := by
    have index : p * ((s + q * i) / q) + (s + q * i) % q = p * i + s := by
      simp [Nat.add_mul_div_left _ _ s.pos, Nat.div_eq_of_lt s.2, Nat.mod_eq_of_lt s.2]
    have bound : p * i.val + s.val < n * q := by nlinarith [i.2, s.2]
    simp only [mul_apply, lucas, of_apply, Nat.mul_div_cancel_left q i.pos,
      finProdFinEquiv_apply_val, index]
    rw [Fintype.sum_eq_single ⟨p * i + s, bound⟩ (by simp +contextual [Fin.ext_iff])]
    simp [T, matrixOf, pow_add, pow_mul]
  have short : ((1 - remainder b k) (X ^ r.val)).degree < n :=
    (degree_sub_le ..).trans_lt (max_lt (by simp) (degree_remainder r))
  change (matrixOf (n*q) (remainder b K) * lucas (n*q) n p *
    spread (n * q) (1 - matrixOf n (remainder b k)) : Matrix _ _ A) u (finProdFinEquiv (r,s)) =
      T ((1 - remainder b k) (X ^ r.val))
  rw [← sum_monomials (n := n) T short, ← matrixOf_one_sub, mul_apply,
    ← finProdFinEquiv.sum_comp, Fintype.sum_prod_type]
  generalize 1 - remainder b k = U at *
  simp [-finProdFinEquiv_symm_apply, spread_eq, one_apply, slice]
  rfl

theorem observe (le : p ≤ q) (b : A) (f : A[X]) (hf : f.degree < n)
    (u : Fin (n * q)) (s : Fin q) :
    ∑ r : Fin n, transfer n q p k K b u (finProdFinEquiv (r,s)) * f.coeff r =
      probe p k K b s.val u.val f := by
  simp_rw [read le]
  exact sum_monomials _ hf

theorem vanishes_iff (le : p ≤ q) (pos : 0 < q) (h : k < n) (b : A) :
    transfer n q p k K b = 0 ↔ (X - C b)^K ∣ (X^p - C b)^k := by
  let f := (X - C b)^k
  let g := expand A p f
  have mon : f.Monic := (monic_X_sub_C b).pow k
  have mono := (monic_X_sub_C b).pow K
  have sz : f.natDegree = k := by
    dsimp [f]
    rw [(monic_X_sub_C b).natDegree_pow, natDegree_X_sub_C, mul_one]
  have sf : f.degree < n := by
    apply degree_le_natDegree.trans_lt
    rw [sz]
    exact_mod_cast h
  have sg : g.degree < (↑(n * q) : WithBot ℕ) := by
    apply degree_le_natDegree.trans_lt
    dsimp [g]
    rw [natDegree_expand, sz]
    exact_mod_cast (Nat.mul_le_mul_left k le).trans_lt (Nat.mul_lt_mul_of_pos_right h pos)
  have gx : g = (X^p - C b)^k := by simp [g,f]
  rw [← gx]
  constructor
  · intro hm
    suffices remainder b K g = 0 from (modByMonic_eq_zero_iff_dvd mono).mp this
    ext i
    by_cases hi : i < n * q
    · have eq := observe (K := K) (k := k) le b f sf ⟨i,hi⟩ ⟨0,pos⟩
      have remain : remainder b k f = 0 :=
        (modByMonic_eq_zero_iff_dvd mon).mpr (dvd_refl _)
      have uf : (1 - remainder b k) f = f := by
        rw [LinearMap.sub_apply, remain, Module.End.one_apply, sub_zero]
      rw [hm] at eq
      simpa [probe, uf, g] using eq.symm
    · rw [coeff_zero]
      exact coeff_eq_zero_of_degree_lt
        (degree_modByMonic_le_left.trans_lt (sg.trans_le (by exact_mod_cast Nat.le_of_not_gt hi)))
  · intro dv
    ext u v
    obtain ⟨⟨r,s⟩,rfl⟩ := finProdFinEquiv.surjective v
    rw [read le]
    let a := (1 - remainder b k) (X ^ r.val)
    have fa : f ∣ a := by
      dsimp [a, f, remainder]
      rw [modByMonicHom_apply,
        modByMonic_eq_sub_mul_div, sub_sub_cancel]
      exact dvd_mul_right _ _
    have ga : g ∣ expand A p a := by
      obtain ⟨z, hz⟩ := fa
      refine ⟨expand A p z, ?_⟩
      rw [hz, map_mul]
    have zero : remainder b K (expand A p a * X ^ s.val) = 0 :=
      (modByMonic_eq_zero_iff_dvd mono).mpr (dvd_mul_of_dvd_left (dv.trans ga) _)
    change (remainder b K (expand A p a * X ^ s.val)).coeff u = 0
    rw [zero, coeff_zero]

#print axioms read
#print axioms observe
#print axioms vanishes_iff
end LVII.Pascal

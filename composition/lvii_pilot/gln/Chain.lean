import Mathlib

/-!
The tensor chain of length k+1. Index columns in *reverse* order, starting at
the coefficient of e_k. For the tensor differential N ⊗ 1 + 1 ⊗ S the kernel
equations are N v_i + v_(i+1) = 0 and N v_k = 0. The sign change below makes
this the plain recurrence u_(i+1) = N u_i. Neither nilpotence nor semisimplicity
is needed for the two projections or for the intertwining law.
-/
noncomputable section
namespace LVII.Chain

variable {K V : Type*} [Field K] [AddCommGroup V] [Module K V]
  (N : Module.End K V) {k : ℕ}

def killed (v : Fin (k+1) → V) : Prop :=
  (∀ i : Fin k, N (v i.castSucc) + v i.succ = 0) ∧ N (v (Fin.last k)) = 0

def signChange (v : Fin (k+1) → V) (i : Fin (k+1)) := (-1 : K) ^ i.val • v i

theorem signs (v : Fin (k+1) → V) : signChange (K := K) (signChange (K := K) v) = v := by
  funext i
  simp [signChange, smul_smul, ← mul_pow]

def strings (k : ℕ) : Submodule K (Fin (k+1) → V) where
  carrier := {u | (∀ i : Fin k, u i.succ = N (u i.castSucc)) ∧ N (u (Fin.last k)) = 0}
  add_mem' := by
    rintro u v ⟨hu,hu'⟩ ⟨hv,hv'⟩
    exact ⟨fun i => by simp [hu,hv], by simp [hu',hv']⟩
  smul_mem' := by
    rintro c u ⟨hu,hu'⟩
    exact ⟨fun i => by simp [hu], by simp [hu']⟩
  zero_mem' := ⟨fun _ => by simp, by simp⟩

theorem kernel_iff (u : Fin (k+1) → V) :
    killed N (signChange (K := K) u) ↔ u ∈ strings N k := by
  have hn : ∀ i : Fin (k+1), (-1:K)^i.val ≠ 0 := fun _ => pow_ne_zero _ (neg_ne_zero.mpr one_ne_zero)
  unfold killed
  change _ ↔ (∀ i : Fin k, u i.succ = N (u i.castSucc)) ∧ N (u (Fin.last k)) = 0
  refine and_congr (forall_congr' fun i => ?_) ?_
  · simp only [signChange, Fin.val_castSucc, Fin.val_succ, pow_succ, mul_neg_one, neg_smul,
      map_smul, ← sub_eq_add_neg, ← smul_sub]
    have hi : (-1:K)^i.val ≠ 0 := hn i.castSucc
    rw [smul_eq_zero_iff_right hi, sub_eq_zero, eq_comm]
  · simp only [signChange, map_smul, smul_eq_zero_iff_right (hn (Fin.last k))]

def fromLast (k : ℕ) (v : V) (i : Fin (k+1)) := (N ^ i.val) v

theorem coefficients {u : Fin (k+1) → V} (hu : u ∈ strings N k) (i : Fin (k+1)) :
    u i = (N ^ i.val) (u 0) := by
  induction i using Fin.induction with
  | zero => simp
  | succ i ih => rw [hu.1 i, ih, Fin.val_succ, Fin.val_castSucc, pow_succ', Module.End.mul_apply]

theorem fromLast_iff (k : ℕ) (v : V) :
    fromLast N k v ∈ strings N k ↔ v ∈ LinearMap.ker (N ^ (k+1)) := by
  constructor
  · intro h
    rw [LinearMap.mem_ker, pow_succ', Module.End.mul_apply]
    exact h.2
  · intro h
    rw [LinearMap.mem_ker, pow_succ', Module.End.mul_apply] at h
    refine ⟨?_, h⟩
    intro i
    simp only [fromLast,Fin.val_succ,Fin.val_castSucc,pow_succ',Module.End.mul_apply]

def lastProjection (k : ℕ) : strings N k ≃ₗ[K] LinearMap.ker (N ^ (k+1)) where
  toFun u := ⟨u.val 0, by
    rw [LinearMap.mem_ker,pow_succ',Module.End.mul_apply]
    have h := u.property.2
    rwa [coefficients N u.property,Fin.val_last] at h⟩
  invFun v := ⟨fromLast N k v.val,(fromLast_iff N k v.val).2 v.property⟩
  left_inv u := by
    apply Subtype.ext
    funext i
    exact (coefficients N u.property i).symm
  right_inv v := by
    apply Subtype.ext
    change (N ^ (0:ℕ)) v.val = v.val
    simp
  map_add' _ _ := rfl
  map_smul' _ _ := rfl

theorem firstProjection (k : ℕ) :
    Set.range (fun u : strings N k => u.val (Fin.last k)) =
      (↑(LinearMap.ker N ⊓ LinearMap.range (N ^ k)) : Set V) := by
  ext v
  constructor
  · rintro ⟨u,rfl⟩
    exact ⟨u.property.2, u.val 0, (coefficients N u.property (Fin.last k)).symm⟩
  · rintro ⟨h, u, rfl⟩
    have hu : fromLast N k u ∈ strings N k := by
      rw [fromLast_iff, LinearMap.mem_ker, pow_succ', Module.End.mul_apply]
      exact h
    exact ⟨⟨fromLast N k u,hu⟩,rfl⟩

variable (F : Module.End K V) (c : K)

def transport (u : Fin (k+1) → V) (i : Fin (k+1)) : V := c ^ (k-i.val) • F (u i)

theorem transport_mem (h : F * N = c • (N * F)) (u : strings N k) (hc : c ≠ 0) :
    transport F c u.val ∈ strings N k := by
  have e (v) : F (N v) = c • N (F v) := DFunLike.congr_fun h v
  constructor
  · intro i
    simp only [transport, Fin.val_succ, Fin.val_castSucc, u.property.1, e, map_smul, smul_smul]
    rw [← pow_succ, show k - (i.val+1) + 1 = k - i.val by omega]
  · have eq := e (u.val (Fin.last k))
    rw [u.property.2,map_zero] at eq
    simpa [transport] using (smul_eq_zero_iff_right hc).mp eq.symm

theorem intertwines (h : F * N = c • (N * F)) (u : strings N k) (hc : c ≠ 0) :
    (lastProjection N k ⟨transport F c u.val, transport_mem N F c h u hc⟩).val =
      c ^ k • F (lastProjection N k u).val := by
  change c ^ (k-0) • F (u.val 0) = c ^ k • F (u.val 0)
  rw [Nat.sub_zero]

#print axioms kernel_iff
#print axioms lastProjection
#print axioms firstProjection
#print axioms intertwines
end LVII.Chain

import JointRiskMargins

/-!
Sensitivity of a decision to report uncertainty, recovery weights, and missing pairs.
Recovery is a loss, so a positive recovery difference counts against the proposal.
-/

namespace RecoveryMargins

open FEP FEP.DecisionRisk FEP.JointRiskMargins
noncomputable section

/-- Exact criterion for strict preference at every weight in a closed interval,
including simultaneous adverse perturbations of the two means. -/
theorem robust_iff (g r a b q : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b) (hq : 0 ≤ q) :
    (∀ x y t : ℝ, |x-g| ≤ a → |y-r| ≤ b → 0 ≤ t → t ≤ q → 0 < x - t*y) ↔
    a < g ∧ q*(r+b) < g-a := by
  constructor
  · intro h
    have hx : |g-a-g| ≤ a := abs_le.mpr ⟨by linarith, by linarith⟩
    have hy : |r+b-r| ≤ b := abs_le.mpr ⟨by linarith, by linarith⟩
    have hz := h _ _ 0 hx hy le_rfl hq
    have he := h _ _ q hx hy hq le_rfl
    constructor <;> linarith
  · rintro ⟨hg, he⟩ x y t hx hy ht htq
    have lo := (abs_le.mp hx).1
    have hi := (abs_le.mp hy).2
    rcases le_total y 0 with hn | hp
    · have := mul_nonpos_of_nonneg_of_nonpos ht hn
      linarith
    have h₁ := mul_le_mul_of_nonneg_right htq hp
    have h₂ := mul_le_mul_of_nonneg_left (show y ≤ r+b by linarith) hq
    linarith

theorem all_prices (g r : ℝ) :
    (∀ t : ℝ, 0 ≤ t → 0 < g - t*r) ↔ 0 < g ∧ r ≤ 0 := by
  constructor
  · intro h
    have hg : 0 < g := by simpa using h 0 le_rfl
    refine ⟨hg, ?_⟩
    by_contra! hr
    have ht := h (g/r) (div_nonneg hg.le hr.le)
    rw [div_mul_cancel₀ _ hr.ne', sub_self] at ht
    exact (lt_irrefl _) ht
  · rintro ⟨hg,hr⟩ t ht
    linarith [mul_nonpos_of_nonneg_of_nonpos ht hr]

theorem tradeoff (g r t : ℝ) (hr : r < 0) :
    (0 < g - t*r ↔ g/r < t) ∧ (g - t*r = 0 ↔ t = g/r) := by
  rw [div_lt_iff_of_neg hr, eq_div_iff hr.ne]
  constructor <;> constructor <;> intro <;> linarith

variable {X Y : Type*} [Fintype X] [Fintype Y]

/-- A one-sided bound on the change in the smaller opposing mass. -/
theorem opposed_perturb (g f : Y → ℝ) :
    opposed g - (∑ y, |g y - f y|) ≤ opposed f := by
  unfold opposed
  apply le_min
  · apply sub_le_iff_le_add.mpr
    apply le_trans (min_le_left _ _)
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_le_sum fun y _ => max_le ?_ ?_
    · exact add_nonneg (le_max_left _ _) (abs_nonneg _)
    linarith [le_max_right 0 (f y), le_abs_self (g y - f y)]
  · apply sub_le_iff_le_add.mpr
    apply le_trans (min_le_right _ _)
    rw [← Finset.sum_add_distrib]
    refine Finset.sum_le_sum fun y _ => max_le ?_ ?_
    · exact add_nonneg (le_max_left _ _) (abs_nonneg _)
    linarith [le_max_right 0 (-f y), neg_le_abs (g y - f y)]

/-- Report-margin error controls the change of optimized observation value.
This uses the upstream joint risks, so zero-probability reports need no posterior. -/
theorem report_stability (loss : X → Bool → ℝ) (p : FiniteLaw X) (K L : FiniteKernel X Y) :
    |value loss p K - value loss p L| ≤ ∑ y, |gap loss p K y - gap loss p L y| := by
  rw [value_eq, value_eq]
  have h := opposed_perturb (gap loss p K) (gap loss p L)
  have k := opposed_perturb (gap loss p L) (gap loss p K)
  simp_rw [abs_sub_comm (gap loss p L _) (gap loss p K _)] at k
  exact abs_le.mpr ⟨by linarith, by linarith⟩

/-- A sufficient safety margin for paying to observe under a perturbed channel.
The added recovery debit is external to the upstream loss table. -/
theorem paid_stability (loss : X → Bool → ℝ) (p : FiniteLaw X) (K L : FiniteKernel X Y)
    (c r b q : ℝ) (hb : 0 ≤ b) (hq : 0 ≤ q)
    (margin : c + (∑ y, |gap loss p K y - gap loss p L y|) +
        max 0 (q*(r+b)) < value loss p K) :
    ∀ y t : ℝ, |y-r| ≤ b → 0 ≤ t → t ≤ q →
      observedRisk loss p L + c + t*y < blindRisk loss p := by
  have hm := report_stability loss p K L
  have test := (robust_iff (value loss p K - c) r _ b q
    (Finset.sum_nonneg (fun y _ => abs_nonneg (gap loss p K y - gap loss p L y))) hb hq).mpr
    ⟨by linarith [le_max_left 0 (q*(r+b))], by linarith [le_max_right 0 (q*(r+b))]⟩
  intro y t hy ht htq
  have h := test (value loss p L-c) y t (by
    rw [sub_sub_sub_cancel_right, abs_sub_comm]; exact hm) hy ht htq
  unfold value at h
  linarith

/-- No deletion of at most k pairs removes more than the cap bound.
A nonnegative threshold permits fewer than k deletions. -/
theorem cap_bound {I : Type*} [Fintype I] (x : I → ℝ) (s : Finset I)
    (k : ℕ) (z : ℝ) (hz : 0 ≤ z) (h : s.card ≤ k) :
    (∑ i ∈ s, x i) ≤ k*z + ∑ i, max 0 (x i-z) := by
  classical
  calc
    _ ≤ ∑ i ∈ s, (z + max 0 (x i-z)) := by
      exact Finset.sum_le_sum fun i _ => by linarith [le_max_right 0 (x i-z)]
    _ = (s.card : ℝ)*z + ∑ i ∈ s, max 0 (x i-z) := by
      rw [Finset.sum_add_distrib, Finset.sum_const, nsmul_eq_mul]
    _ ≤ _ := add_le_add (mul_le_mul_of_nonneg_right (by exact_mod_cast h) hz)
      (Finset.sum_le_sum_of_subset_of_nonneg (Finset.subset_univ s) fun _ _ _ => le_max_left _ _)

/-- The lower bound and a concrete upper witness jointly certify the first
deletion size at which the score lead can vanish, leaving at least one pair. -/
theorem deletion_iff {I : Type*} [Fintype I] (x : I → ℝ) (s : Finset I)
    (k : ℕ) (z : ℝ) (hz : 0 ≤ z) (hk : s.card = k+1) (hn : s.card < Fintype.card I)
    (hlo : k*z + (∑ i, max 0 (x i-z)) < ∑ i, x i)
    (hhi : (∑ i, x i) ≤ ∑ i ∈ s, x i) (n : ℕ) :
    (∃ t : Finset I, t.card ≤ n ∧ t.card < Fintype.card I ∧
        (∑ i, x i) - (∑ i ∈ t, x i) ≤ 0) ↔ k+1 ≤ n := by
  constructor
  · rintro ⟨t,ht,_,h⟩
    by_contra! bad
    have hc := cap_bound x t k z hz (by omega)
    linarith
  · intro h
    exact ⟨s, hk.le.trans h, hn, by linarith⟩

/-- Equality at the adverse corner destroys strict preference. -/
theorem corner : ¬(∀ x y t : ℝ, |x-3| ≤ 1 → |y-1| ≤ 1 → 0 ≤ t → t ≤ 1 → 0 < x-t*y) := by
  rw [robust_iff _ _ _ _ _ (by norm_num) (by norm_num) (by norm_num)]
  norm_num

/-- An improvement at the upper endpoint can coexist with a loss at zero. -/
theorem adverse : (0:ℝ) < -3 - 2*(-2) ∧ ¬(0:ℝ) < -3 - 0*(-2) := by norm_num

end
end RecoveryMargins

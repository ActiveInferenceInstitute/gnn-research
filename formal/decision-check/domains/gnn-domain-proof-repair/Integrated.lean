import DecisionBridge

namespace Integrated.Repair
noncomputable section

/-- Both traces satisfy the budget and stop at the first verified success. -/
theorem primary_work (p q reward work added charge : ℝ) :
    q * reward - (work + added) * charge > p * reward - work * charge ↔
      (q - p) * reward > added * charge := by
  rw [add_mul, sub_mul, net_benefit]

theorem primary_uninformative (p reward work added charge : ℝ)
    (ha : 0 < added) (hc : 0 < charge) :
    p * reward - (work + added) * charge < p * reward - work * charge := by
  rw [add_mul]
  linarith [mul_pos ha hc]

/-- broken is the realized closure, not just the directly edited nodes. -/
def penalty (broken checked : Finset ℕ) (price invalid : ℝ) : ℝ :=
  invalid * (broken \ checked).card + price * checked.card

theorem second_widen (broken small large : Finset ℕ) (sub : small ⊆ large)
    (price invalid n : ℝ) (hn : 0 < n) :
    penalty broken large price invalid / n < penalty broken small price invalid / n ↔
      price * (large \ small).card < invalid * ((broken \ small) \ (broken \ large)).card := by
  have subm : broken \ large ⊆ broken \ small := by
    intro x hx
    rw [Finset.mem_sdiff] at hx ⊢
    exact ⟨hx.1, fun xs => hx.2 (sub xs)⟩
  rw [div_lt_div_iff_of_pos_right hn, Finset.card_sdiff_of_subset sub,
    Finset.card_sdiff_of_subset subm, Nat.cast_sub (Finset.card_le_card sub),
    Nat.cast_sub (Finset.card_le_card subm)]
  unfold penalty
  constructor <;> intro <;> linarith

theorem second_extra_valid :
    penalty {0} {0} (32/100) 2 < penalty {0} {0,1} (32/100) 2 := by
  norm_num [penalty, Finset.sdiff_eq_empty_iff_subset.mpr (show ({0} : Finset ℕ) ⊆ {0,1} by simp)]

end
end Integrated.Repair

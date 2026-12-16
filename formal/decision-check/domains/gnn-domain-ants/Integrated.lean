import DecisionBridge

namespace Integrated.Ants
noncomputable section

/-- Net demand x includes prior backlog and subtracts the regular capacity. -/
theorem primary_reflection (cumulative floor step : ℤ) (hf : floor ≤ cumulative) :
    cumulative + step - min floor (cumulative + step) =
      max 0 ((cumulative-floor) + step) ∧ 0 ≤ cumulative - floor := by omega

theorem primary_relief (x reserve : ℝ) (hr : 0 ≤ reserve) :
    max 0 x - max 0 (x-reserve) = min (max 0 x) reserve := by
  rcases le_total x 0 with h | h
  · rw [max_eq_left h, max_eq_left (by linarith : x - reserve ≤ 0), min_eq_left hr, sub_zero]
  rw [max_eq_right h]
  rcases le_total x reserve with g | g
  · rw [max_eq_left (sub_nonpos.mpr g), min_eq_left g, sub_zero]
  rw [max_eq_right (sub_nonneg.mpr g), min_eq_right g]
  ring

theorem primary_switch (old next reserve charge : ℝ) (hr : 0 ≤ reserve) :
    max 0 old + max 0 (next-reserve) + charge < max 0 (old-reserve) + max 0 next ↔
    min (max 0 old) reserve + charge < min (max 0 next) reserve := by
  rw [← primary_relief old reserve hr, ← primary_relief next reserve hr]
  constructor <;> intro <;> linarith

theorem primary_saturated :
    ¬ max 0 (1:ℝ) + max 0 (2-1) + 18/100 < max 0 (1-1) + max 0 2 := by norm_num

/-- poor is the count sent to the lower-yield route. -/
theorem second_reallocation (high low : ℝ) (h : low ≤ high) (poor moved : ℕ)
    (feasible : moved ≤ poor) :
    |high-low| * poor - |high-low| * (↑(poor-moved) : ℝ) = (high-low) * moved := by
  rw [Nat.cast_sub feasible, abs_of_nonneg (sub_nonneg.mpr h)]
  ring

theorem second_yield_tie (y : ℝ) (n m : ℕ) : |y-y| * n = |y-y| * m := by simp

end
end Integrated.Ants

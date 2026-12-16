import DecisionBridge

namespace Integrated.Bees
noncomputable section

/-- Peak occupancy is computed after batching simultaneous arrivals and departures. -/
def succeeds (right : Bool) (peak quorum : ℕ) : Prop := right = true ∧ quorum ≤ peak

theorem primary_quorum_gain (right : Bool) (peak low high : ℕ) :
    (succeeds right peak low ∧ ¬succeeds right peak high) ↔
      right = true ∧ low ≤ peak ∧ peak < high := by
  unfold succeeds
  simp only [not_and]
  constructor
  · rintro ⟨⟨h, hl⟩, hh⟩
    exact ⟨h, hl, lt_of_not_ge (hh h)⟩
  · rintro ⟨h, hl, hh⟩
    exact ⟨⟨h, hl⟩, fun _ => not_le.mpr hh⟩

theorem primary_incorrect_even_at_peak : ¬succeeds false 8 3 := by simp [succeeds]

/-- x is the fraction allocated to the first patch. -/
def regret (n a b x : ℝ) : ℝ := n * |a-b| * (if b > a then x else 1-x)

theorem second_regret_delta (n a b x y : ℝ) :
    regret n a b x - regret n a b y = n * (y-x) * (a-b) := by
  unfold regret
  split
  · rw [abs_of_neg (by linarith : a-b < 0)]
    ring
  · rw [abs_of_nonneg (by linarith : 0 ≤ a-b)]
    ring

theorem second_shift (n a b x y : ℝ) (hn : 0 < n) (h : x < y) :
    regret n a b y < regret n a b x ↔ b < a := by
  rw [← sub_pos, second_regret_delta, mul_pos_iff_of_pos_left (mul_pos hn (sub_pos.mpr h)), sub_pos]

theorem second_reversal :
    regret 8 (83/100) (33/100) (3/4) < regret 8 (83/100) (33/100) (1/4) ∧
    regret 8 (33/100) (83/100) (1/4) < regret 8 (33/100) (83/100) (3/4) := by
  norm_num [regret, abs_of_neg, abs_of_pos]

end
end Integrated.Bees

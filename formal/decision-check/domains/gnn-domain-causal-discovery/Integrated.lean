import DecisionBridge

namespace Integrated.Causal
noncomputable section

def brier (p q : ℝ) : ℝ := p * (1-q)^2 + (1-p) * q^2

theorem primary_regret (p q : ℝ) :
    brier p q - brier p p = (q-p)^2 := by unfold brier; ring

theorem primary_same_class (p : ℝ) (hp : 1/2 < p) (q : ℝ) (hq : 1/2 < q) (hne : q ≠ p) :
    (p > 1/2 ↔ q > 1/2) ∧ brier p p < brier p q := by
  refine ⟨⟨fun _ => hq, fun _ => hp⟩, ?_⟩
  rw [← sub_pos, primary_regret]
  exact sq_pos_of_ne_zero (sub_ne_zero.mpr hne)

theorem second_boundary (gap : ℤ) :
    1/10 ≤ (gap : ℝ)/450 ↔ 45 ≤ gap := by
  rw [le_div_iff₀ (by norm_num : (0:ℝ)<450)]
  norm_num
  exact_mod_cast Iff.rfl

theorem second_improvement (estimate effect : ℝ) :
    (estimate-effect)^2 < (0-effect)^2 ↔
      (0 < estimate ∧ estimate < 2*effect) ∨ (estimate < 0 ∧ 2*effect < estimate) := by
  rw [← sub_pos, show (0-effect)^2 - (estimate-effect)^2 =
    estimate*(2*effect-estimate) by ring, mul_pos_iff, sub_pos, sub_neg]

theorem second_reversal : ((1:ℝ)-1/5)^2 > (0-1/5)^2 := by norm_num

end
end Integrated.Causal

import DecisionBridge

namespace Integrated.Transit
noncomputable section

/-- Transfers all miss the immediate departure but catch the held departure.
Both alternatives clear the group, without interactions with the next cycle. -/
theorem primary_hold (ready hold gap transfer through : ℝ) :
    through*hold + transfer*(hold-ready) < transfer*(gap-ready) ↔
      through*hold < transfer*(gap-hold) := by
  constructor <;> intro <;> linarith

theorem primary_caught_but_worse :
    (3:ℝ)*35 + 1*(35-15) > 1*(120-15) := by norm_num

/-- If a departure falls beyond the horizon, only the clipped part contributes. -/
def area (rate start finish horizon : ℝ) : ℝ :=
  rate * (min finish horizon - min start horizon)^2 / 2

theorem second_clipped (rate a b horizon : ℝ) (ha : a ≤ horizon) (hb : horizon ≤ b) :
    area rate a b horizon = rate * (horizon-a)^2 / 2 := by
  rw [area, min_eq_right hb, min_eq_left ha]

/-- The endpoints are fixed. No downstream propagation is included.
The right boundary may be a clipped departure or the horizon itself. -/
theorem second_shift (rate a b c horizon d through : ℝ)
    (ha : a ≤ b) (hd : 0 ≤ d) (hb : b+d ≤ min c horizon) :
    area rate a (b+d) horizon + area rate (b+d) c horizon + through*d <
    area rate a b horizon + area rate b c horizon ↔
      through*d < rate*d*((min c horizon-b)-(b-a)-d) := by
  have he := le_trans hb (min_le_right c horizon)
  unfold area
  rw [min_eq_left he, min_eq_left (by linarith : a ≤ horizon),
      min_eq_left (by linarith : b ≤ horizon)]
  constructor <;> intro <;> linarith

/-- A ten-second hold equalizes 170 and 190, saving six passenger-seconds
at the platform but charging fifty onboard. -/
theorem second_even_but_worse :
    area (6/100) 0 180 360 + area (6/100) 180 360 360 + 5*10 >
    area (6/100) 0 170 360 + area (6/100) 170 360 360 := by norm_num [area, min_def]

end
end Integrated.Transit

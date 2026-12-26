import Mathlib.Analysis.SpecialFunctions.Trigonometric.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

open Real

noncomputable def segment (t : ℝ) := t - sin t * cos t

theorem visible_area (a b t u : ℝ) :
    π * a^2 - (a^2 * segment (π - t) + b^2 * segment u) =
    a^2 * segment t - b^2 * segment u := by
  unfold segment
  rw [Real.sin_pi_sub, Real.cos_pi_sub]
  ring

-- At the same half chord t, the derivative of r² segment(arcsin(t/r))
-- is 2 t² / sqrt(r²-t²). Bound the denominators without dividing at an endpoint.
theorem denominator_bound (a b t : ℝ) (ha : 0 ≤ a) (hb : 2*a ≤ b)
    (ht : t^2 ≤ a^2) :
    2 * √(a^2 - t^2) ≤ √(b^2 - t^2) := by
  have h : 4*a^2 ≤ b^2 := by
    nlinarith [mul_nonneg (sub_nonneg.mpr hb) (show 0 ≤ b + 2*a by linarith)]
  have h₁ := Real.sq_sqrt (show 0 ≤ a^2 - t^2 by linarith)
  have h₂ := Real.sq_sqrt (show 0 ≤ b^2 - t^2 by linarith [sq_nonneg a])
  apply le_of_sq_le_sq _ (Real.sqrt_nonneg _)
  nlinarith [sq_nonneg t]

#print axioms visible_area
#print axioms denominator_bound

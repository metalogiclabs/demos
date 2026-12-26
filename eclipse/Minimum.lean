import Std

-- The encoded inputs consist of the three initial velocity differences
-- in units of 2^-44 m/s. All other initial values are fixed.
structure Probe where
  ticks : Nat
  x86 : Bool
  arm : Bool
  deriving DecidableEq

def lower : List Probe → Nat → Bool
  | [], _ => true
  | p :: ps, bound => ((p.x86 == p.arm) || decide (bound ≤ p.ticks)) && lower ps bound

theorem bound_sound (ps : List Probe) (b : Nat) (h : lower ps b = true) :
    ∀ p ∈ ps, p.x86 ≠ p.arm → b ≤ p.ticks := by
  induction ps with
  | nil => simp
  | cons a rest ih =>
    simp only [lower, Bool.and_eq_true, Bool.or_eq_true, beq_iff_eq, decide_eq_true_eq] at h
    intro p mem ne
    rcases List.mem_cons.mp mem with rfl | m
    · exact h.1.resolve_left ne
    · exact ih h.2 p m ne

-- If the unchanged state agrees, a one-coordinate witness is sparsest.
-- No continuity or monotonicity of a floating-point simulation is needed.
theorem sparse_min {State : Type} (base hit : State)
    (changed : State → Nat) (observe : State → Bool)
    (zero : ∀ s, changed s = 0 → s = base)
    (original : observe base = false) (found : observe hit = true)
    (single : changed hit = 1) :
    observe hit = true ∧ ∀ s, observe s = true → changed hit ≤ changed s := by
  refine ⟨found, ?_⟩
  intro s h
  rw [single]
  by_cases e : changed s = 0
  · rw [zero s e, original] at h
    contradiction
  · omega
#print axioms bound_sound
#print axioms sparse_min

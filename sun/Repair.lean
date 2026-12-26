def rnd (n g : Nat) :=
  let q := n / g
  let r := n % g
  if 2*r < g ∨ (2*r = g ∧ q%2 = 0) then q*g else (q+1)*g

-- Units 2^-64 for coordinates and 2^-128 for their squares.
-- Search iff rounded sqrt is at most binary64 0.1 (even significand).
def limit : Nat := 1844674407370955264
def search (s : Nat) := decide (s ≤ (limit + 128)^2)
def a : Nat := 1844673485033521152
def b : Nat := 1844674407370955
def large (x : Nat) := rnd x (2^69)
def small (x : Nat) := rnd x (2^49)
def split := large (large (a*a) + small (b*b))
def fused := large (a*a + small (b*b))

theorem boundary :
    limit % 512 = 0 ∧ a % 256 = 0 ∧
    2^121 ≤ a*a ∧ a*a < 2^122 ∧
    2^101 ≤ b*b ∧ b*b < 2^102 ∧
    2^121 ≤ split ∧ fused < 2^122 ∧
    (limit - 128)^2 < split ∧ fused < (limit + 384)^2 ∧
    search split = true ∧ search fused = false := by decide

-- Permitted evaluation plans keep the original order of additions.
-- A plan may fuse either first product into the first sum and/or
-- the third product into the second. A fence forbids that contraction.
structure Plan where
  x : Bool
  y : Bool
  z : Bool
def Allowed (f p : Plan) : Prop :=
  ¬ (p.x ∧ p.y) ∧ (f.x → ¬ p.x) ∧ (f.y → ¬ p.y) ∧ (f.z → ¬ p.z)

-- q rounds the square of a component, r rounds an addition.
def eval (q r : Nat → Nat) (p : Plan) (x y z : Nat) :=
  let prod := fun (contract : Bool) (v : Nat) =>
    if contract then v*v else q (v*v)
  r (r (prod p.x x + prod p.y y) + prod p.z z)

def noneFused : Plan := ⟨false,false,false⟩
def stable (f : Plan) : Prop :=
  ∀ p, Allowed f p → ∀ q r x y z,
    search (eval q r p x y z) = search (eval q r noneFused x y z)

-- On the witness domain {0,b,a}, addition also needs the small grid
-- when the first two components are 0 and b.
def grid (n : Nat) := if n < 2^121 then small n else large n

theorem minimum (f : Plan) : stable f ↔ f.x ∧ f.y ∧ f.z := by
  constructor
  · intro h
    refine ⟨?_,?_,?_⟩
    · cases hx : f.x with
      | true => rfl
      | false =>
        have bad := h ⟨true,false,false⟩ (by simp [Allowed,hx]) grid grid a b 0
        exact absurd bad (by decide)
    · cases hy : f.y with
      | true => rfl
      | false =>
        have bad := h ⟨false,true,false⟩ (by simp [Allowed,hy]) grid grid b a 0
        exact absurd bad (by decide)
    · cases hz : f.z with
      | true => rfl
      | false =>
        have bad := h ⟨false,false,true⟩ (by simp [Allowed,hz]) grid grid b 0 a
        exact absurd bad (by decide)
  · rintro ⟨hx,hy,hz⟩ ⟨x,y,z⟩ hp
    simp [Allowed,hx,hy,hz] at hp
    rcases hp with ⟨_,rfl,rfl,rfl⟩
    intros
    rfl
#print axioms boundary
#print axioms minimum

-- For a fixed input, keep the existing two branch payloads intact.
-- A valid repair must change every disagreeing mode. This selector
-- changes no payload when the original mode was already correct.
def selectMsg {α : Type} (searchMsg trackMsg : α) (s : Bool) :=
  if s then searchMsg else trackMsg

theorem least_change {α : Type} (s t : α) (distinct : s ≠ t)
    (old required : Bool) :
    selectMsg s t old ≠ selectMsg s t required ↔ old ≠ required := by
  cases old <;> cases required <;> simp [selectMsg, distinct, Ne.symm distinct]
#print axioms least_change

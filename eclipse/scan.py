"""Visit every binary64 Y velocity within 32 steps of the first paired hit."""
import gc
import math
from search import fly, axis

assert axis == 1
base = -4160.391790512966
center = -4159.460816636232
step = math.ulp(center)
assert fly(0.)
for offset in range(-32, 33):
    gc.collect()
    v = center + offset * step
    assert base + (v - base) == v
    fly(v - base)

import Std

-- Disk, major and minor segment areas in common exact units.
theorem complement (disk major minor cap : Int)
    (partition : major + minor = disk) :
    disk - (major + cap) = minor - cap := by omega

-- For a shared half-chord, the segment integrand is t² / sqrt(r² - t²)
-- up to a common factor. Squared denominators suffice.
theorem denominator (aa bb tt : Int) (ratio : 4 * aa ≤ bb) (h : 0 ≤ tt) :
    4 * (aa - tt) ≤ bb - tt := by omega

theorem retained (minor cap : Int) (bound : 2 * cap ≤ minor) :
    minor ≤ 2 * (minor - cap) := by omega
#print axioms complement
#print axioms denominator
#print axioms retained

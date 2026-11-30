"""Material constants. Defined here once and imported everywhere else.

Do not copy these numbers into other files: import them.
"""

# Sterling silver (925). Grams per cubic centimetre.
STERLING_DENSITY_G_PER_CM3 = 10.36
MATERIAL_NAME = "sterling silver (925)"

# UK hallmarking: silver articles weighing less than 7.78 g are exempt.
# Anything at or above this weight must be hallmarked before it is sold.
HALLMARK_EXEMPT_BELOW_G = 7.78


def grams_from_mm3(volume_mm3: float, density_g_per_cm3: float = STERLING_DENSITY_G_PER_CM3) -> float:
    """Weight in grams of a volume in cubic millimetres (1 cm3 = 1000 mm3)."""
    return volume_mm3 / 1000.0 * density_g_per_cm3


def hallmark_required(weight_g: float) -> bool:
    return weight_g >= HALLMARK_EXEMPT_BELOW_G

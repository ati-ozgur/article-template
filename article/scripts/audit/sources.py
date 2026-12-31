"""Functions that read values from data/ for the claims in claims.py.

Only functions here, no S() or O(): two versions of an article can then share this file.
Each function returns a list of numbers. J, C, V and VA (see registry.py) stop with a clear
error if the data file no longer has the expected content.
"""

from registry import C, F, J, V, VA, data  # noqa: F401


def slope_errors():
    """Rows of the example table: noise level, median error, maximum error."""
    return list(zip(*(C("slope-errors.csv", column) for column in ("noise", "median", "max"))))


def slope_medians():
    """Median slope error at noise levels 0.5, 1 and 2, followed by these noise levels."""
    return C("slope-errors.csv", "median") + C("slope-errors.csv", "noise")

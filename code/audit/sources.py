"""Functions that read values from data/ for the claims in claims.py.

Only functions here, no S() or O(): two versions of an article can then share this file.
Each function returns a list of numbers. J, C, V and VA (see registry.py) stop with a clear
error if the data file no longer has the expected content.
"""

from registry import C, F, J, V, VA, data  # noqa: F401

# def medians():
#     """Median error at noise levels 0.25, 0.5 and 1 degree."""
#     return C("errors.csv", "median")

"""Combinatorics functions for vectorized iteration of numpy arrays.

The provided functions mirror those in the itertools library, but instead of returning an iterator these return an array of indices. When used to index an existing array, a new array of all entries in the corresponding iterator are made.

>>> arr = np.array([1, 3, 5, 7])
>>> arr[npiteration.combinations(4, 2)]
array([[1, 3],
       [1, 5],
       [1, 7],
       [3, 5],
       [3, 7],
       [5, 7]])

This allows for vectorized operations on complex relationships between elements, instead of having to rely on iteration in python.

The populating of the index arrays is compiled using the numba library. This leads to long import times, but much faster function calls for large arrays.
"""

from .npiteration import (
	combinations,
	permutations,
	combinations_with_replacement,
	outer_product
)

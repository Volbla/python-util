import numpy as np
import numba, math

type TwoDUintArray = np.ndarray[tuple[int, int], np.dtype[np.uint]]


def combinations(n: int, k: int) -> TwoDUintArray:
	"""List indices for all combinations.

	Order doesn't matter. Indices are unique.
	"""

	size = math.comb(n, k)
	compact_type = np.min_scalar_type(n)

	combinations_list = np.empty((size, k), dtype=compact_type)
	current_combination = np.arange(k, dtype=compact_type)

	_combinations_loop(combinations_list, current_combination, n, k, size)
	return combinations_list


def permutations(n: int, k: int) -> TwoDUintArray:
	"""List indices for all permutations.

	Order matters. Indices are unique.
	"""

	size = math.perm(n, k)
	compact_type = np.min_scalar_type(n)

	permutations_list = np.empty((size, k), dtype=compact_type)
	options = np.arange(n, dtype=compact_type)

	_permutations_loop(permutations_list, options, n, k, size)
	return permutations_list


def combinations_with_replacement(n: int, k: int) -> TwoDUintArray:
	"""List indices for all combinations with replacement.

	Order doesn't matter. Indices can repeat.
	"""

	size = math.comb(n + k - 1, k)
	compact_type = np.min_scalar_type(n)

	combinations_list = np.empty((size, k), dtype=compact_type)
	current_combination = np.zeros(k, dtype=compact_type)

	_combinations_with_replacement_loop(combinations_list, current_combination, n, k, size)
	return combinations_list


def outer_product(n: int, k: int) -> TwoDUintArray:
	"""List indices for outer product.

	Order matters. Indices can repeat.
	"""

	size = n**k
	compact_type = np.min_scalar_type(n)

	product_list = np.empty((size, k), dtype=compact_type)
	current_product = np.zeros(k, dtype=compact_type)

	_outer_product_loop(product_list, current_product, n, k, size)
	return product_list


# All the type signatures relevant to my system and applications.
# Each included signature results in separate eager compilation, leading to longer import time.
_system_int = numba.extending.as_numba_type(int) # type:ignore
_signatures = [
	f"void(uint8[:,:],  uint8[:],  {_system_int}, {_system_int}, {_system_int})",
	# f"void(uint16[:,:], uint16[:], {_system_int}, {_system_int}, {_system_int})"
]


@numba.njit(_signatures, cache=True)
def _combinations_loop(combinations_list, current_combination, out_of, choose, size):
	"""In this implementation the most common situation (one increment, no overflow)
	has been lifted out of the main logic. This helps performance since it avoids
	calling the second loop over an empty range:

	for j in range(choose - 0, choose)

	A more straightforward approach simply starts the first loop at 1 instead of 2:

	for index in range(size):
		combinations_list[index] = current_combination

		# Increment the end of the list and iterate backwards, carrying any overflow.
		for i in range(1, choose + 1):
			current_combination[-i] += 1
			if current_combination[-i] <= out_of - i: # No overflow
				# Decrement i to signify how many entries have overflown.
				i -= 1
				break

		# Reset any overflown entries to their smallest valid value.
		for j in range(choose - i, choose):
			current_combination[j] = current_combination[j - 1] + 1
	"""

	for index in range(size):
		combinations_list[index] = current_combination
		current_combination[-1] += 1

		if current_combination[-1] > out_of - 1:
			for i in range(2, choose + 1):
				current_combination[-i] += 1
				if current_combination[-i] <= out_of - i:
					i -= 1
					break

			for j in range(choose - i, choose):
				current_combination[j] = current_combination[j - 1] + 1


@numba.njit(_signatures, cache=True)
def _permutations_loop(permutations_list, options, out_of, choose, size):
	# Implementation stolen from itertools.

	swap_inds = np.arange(choose, dtype=np.int32)
	for index in range(size):
		permutations_list[index] = options[:choose]

		for i in range(choose-1, 0-1, -1):
			swap_inds[i] += 1
			if swap_inds[i] < out_of:
				j = swap_inds[i]
				options[i], options[j] = options[j], options[i]
				break

			else:
				options[i:] = np.roll(options[i:], -1)
				swap_inds[i] = i


@numba.njit(cache=True)
def _combinations_with_replacement_loop(combinations_list, current_combination, out_of, choose, size):
	for index in range(size):
		combinations_list[index] = current_combination
		current_combination[-1] += 1

		if current_combination[-1] > out_of - 1:
			for i in range(2, choose + 1):
				current_combination[-i] += 1
				if current_combination[-i] <= out_of - 1:
					i -= 1
					break

			for j in range(choose - i, choose):
				current_combination[j] = current_combination[j - 1]


@numba.njit(cache=True)
def _outer_product_loop(product_list, current_product, out_of, choose, size):
	for index in range(size):
		product_list[index] = current_product
		current_product[-1] += 1

		for i in range(1, choose):
			if current_product[-i] >= out_of:
				current_product[-i - 1] += 1
				current_product[-i] = 0
			else:
				break

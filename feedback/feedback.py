from time import perf_counter as time
from collections import deque
import numpy as np
import re

from util.texthandling import timestamp_from_seconds

from typing import Any


class ProgressBar:
	"""Prints a simple progressbar and the estimated remaining time."""

	bar_width = 30
	# estimation_interval = 10

	def __init__(self, goal: int|float, start_immediately: bool=True) -> None:
		"""Set the target value for the progress, which starts at 0.

		Args:
			 goal (int | float): Target value.
			 start_immediately (bool, optional): Whether to automatically start the timing and printing. Defaults to True.
		"""

		self.goal = goal
		self.progress = 0
		self.max_width = 0
		self.finished = False

		# Holds tuples of (time, progress at that time)
		self.recent_updates: deque[tuple[float, int|float]] = deque()

		if start_immediately:
			self.start()


	def start(self):
		"""Starts the timer and prints an empty progress bar."""

		if self.finished:
			return

		now = time()
		self.recent_updates.append((now, 0))
		self.then = now
		print()
		self._print_bar()


	def stop(self):
		"""Prints a full progress bar and prevents further updates."""

		if self.finished:
			return

		self.finished = True
		self._print_bar()
		print()


	def update(self, current_progress: int|float|None=None):
		"""Updates the progress and prints the progress bar.

		Args:
			current_progress (int|float, optional): If None (default) adds 1 to the progress. Otherwise sets the progress to the given value.
		"""

		if self.finished:
			return

		if current_progress is None:
			self.progress += 1
		else:
			self.progress = current_progress

		if self.progress >= self.goal:
			self.stop()
			return

		now = time()
		self.recent_updates.append((now, self.progress))

		if now > self.then + 0.5:
			# Only keep a record of the last few seconds.
			# while (
			# 	self.recent_updates[0][0] < now - self.estimation_interval
			# 	and len(self.recent_updates) > 3
			# ):
			# 	self.recent_updates.popleft()

			self._print_bar()
			self.then = now


	def _print_bar(self):
		bar = "-" * round(self.progress / self.goal * self.bar_width)
		bar = bar.ljust(self.bar_width)

		time_left_stamp = self._estimate_time_left()
		bartext = f"[{bar}] {time_left_stamp}"
		self.max_width = max(self.max_width, len(bartext))

		print("\r", bartext.ljust(self.max_width), sep="", end="")


	def _estimate_time_left(self) -> str:
		if self.finished:
			return "Done"

		# Using linear regression to estimate work speed.
		time, progress = np.array(self.recent_updates).T
		matrix = np.array([
			[sum(time**2), sum(time)],
			[sum(time), len(time)]
		])
		vector = np.array([
			sum(time * progress),
			sum(progress)
		])

		try:
			speed = np.linalg.solve(matrix, vector)[0]

		except (np.linalg.LinAlgError, OverflowError):
			# If the matrix is not solvable or there's not enough data.
			return "..."

		work_left = self.goal - self.progress
		time_left = round(work_left / speed)
		time_left_stamp = timestamp_from_seconds(time_left)

		if time_left < 60:
			time_left_stamp += " s"

		return time_left_stamp + " remaining"


def printdir(object: Any, include_dunder: bool=False):
	"""Prints a beautified version of `dir(object)`.

	Args:
		 object (Any): The object to inspect.
		 include_dunder (bool, optional): Whether to include dunder-methods. Defaults to False.
	"""

	dirs = dir(object)

	if not include_dunder:
		dirs = filter(lambda s: not s.startswith("__"), dirs)

	print(*dirs, sep="\n")


def numpy_ufunc_types(ufunc: np.ufunc):
	"""Prints a beautified version of `ufunc.types`.

	Args:
		 ufunc (np.ufunc): The ufunc to inspect.
	"""

	def replacement(match: re.Match) -> str:
		s = str(np.dtype(match[0]))

		i = match.end()
		if i < len(match.string) and match.string[i].isalpha():
			s += ", "

		return s

	types = set()
	for signature in ufunc.types:
		readable_type = re.sub(r"\w", replacement, signature)
		types.add(readable_type)
		print(signature, readable_type, sep="   ")

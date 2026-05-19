from time import perf_counter as now
import io, itertools

import line_profiler

import util.fileaccess as fl

from typing import overload, Callable, Iterable, Literal, Any
from pathlib import Path


@overload
def standard(function: Callable[..., Any], *args, return_time: Literal[True], **kwargs) -> float: ...
@overload
def standard[T](function: Callable[..., T], *args, return_time: Literal[False], **kwargs) -> T: ...
@overload
def standard[T](function: Callable[..., T], *args, **kwargs) -> T: ...

def standard[T](function: Callable[..., T], *args, return_time: bool=False, **kwargs) -> T|float:
	"""Prints or returns the time it takes for a function call to finish.

	Args:
		 function (Callable[..., T]): Function to time.
		 *args: Arguments to pass to the function.
		 return_time (bool, optional): Whether to return the time value instead of printing it. Defaults to False.
		 **kwargs: Keyword arguments to pass to the function.

	Returns:
		 (T | float): The return value of the provided function, or the time taken to call it.
	"""

	s = now()
	return_value = function(*args, **kwargs)
	t = now() - s

	if not return_time:
		stamp = f"{t:.3e}" if t < 1 else f"{t:.2f}"
		print(f"{stamp} seconds")
		return return_value
	else:
		return t


def line[T](
		entrypoint: Callable[..., T],
		*args,
		functions: Iterable[Callable]|None=None,
		lines: Iterable[int]|None=None,
		destination: Path=fl.coding,
		**kwargs
	) -> T:
	"""Wrapper for the line_profiler library. Writes the full results to a textfile, or prints the results for specified lines of code to the console.

	Args:
		entrypoint (Callable[..., T]): Function that gets called by the profiler.
		*args: Arguments to pass to to the entrypoint.
		functions (Iterable[Callable], optional): Additional functions to be included in the profile, in case the entrypoint calls other functions of interest.
		lines (Iterable[int], optional): If supplied, will print the results for the given lines of code to the console instead of saving the entire profile to a file.
		destination (Path, optional): Folder where to save the profile file. Defaults to fl.coding.
		**kwargs: Keyword arguments to pass to to the entrypoint.

	Returns:
		(T): The entrypoint's return value.
	"""

	profiler = line_profiler.LineProfiler()

	mainfunc = profiler(entrypoint)
	for more in functions or ():
		profiler.add_function(more)

	return_value = mainfunc(*args, **kwargs)

	if lines is None:
		with open(fl.rename(destination/"profile.txt"), "x", newline="\n") as f:
			profiler.print_stats(stream=f)

		return return_value


	buffer = io.StringIO()
	profiler.print_stats(stream=buffer)
	buffer.seek(0,0)
	profile_lines = buffer.readlines()

	line_numbers = tuple(map(str, lines))

	specific_lines = [
		profile_lines[0],	# Timer unit
		profile_lines[6],	# Column headers
	] + [
		line.replace("\t", " " * 4)
		for line in profile_lines
		if line.strip().startswith(line_numbers)
	]

	print("".join(specific_lines), end="")

	return return_value


def dave(function: Callable, *args, seconds: float=5, **kwargs) -> None:
	"""Repeatedly runs a function for 5 seconds, then prints the number of calls per second.

	Taken from Dave's Garage and his "fastest computer language" pet project.

	Args:
		 function (Callable): Function to time.
		 *args: Arguments to pass to the function.
		 seconds (float, optional): For how long to run the test. Defaults to 5.
		 **kwargs: Keyword arguments to pass to the function.
	"""

	end_time = now() + seconds
	for runs in itertools.count(1):
		function(*args, **kwargs)
		if now() >= end_time:
			break

	overtime = now() - end_time
	score = runs / (seconds + overtime)

	print(f"Calls/s: {score:.3f}")

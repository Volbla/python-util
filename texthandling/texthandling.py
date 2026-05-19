import json
from typing import Any


def compact_json_string(jsontree: dict|list, max_list_length: int=6, max_dict_length: int=1, indent: str|int="\t") -> str:
	"""Formats a nested collection into a json-style string, but keeps short and simple collections on a single line.

	Collections are only spread across multiple lines if they contain more collections or exceed their respective `max_length`.

	Args:
		 jsontree (dict | list): Data to format.
		 max_list_length (int, optional): How long a list can be before printed to multiple lines. Defaults to 6.
		 max_dict_length (int, optional): How long a dictionary can be before printed to multiple lines. Defaults to 1.
		 indent (str, optional): Indentation to use. An integer value translates to that many spaces. Defaults to "\\t".

	Returns:
		 str: String of valid json format.
	"""

	json_repr = json.JSONEncoder(ensure_ascii=False).encode
	if isinstance(indent, int):
		indent = " " * indent
	l = len(indent)


	def has_nest(collection: list|dict) -> bool:
		match collection:
			case list():
				childlist = collection
			case dict():
				childlist = collection.values()

		return any(isinstance(elem, (list, dict)) for elem in childlist)


	def impl(treepart: Any, depth=1) -> str:
		newline = ",\n" + indent * depth

		match treepart:
			case list() if has_nest(treepart) or len(treepart) > max_list_length:
				deeper = newline.join(
					impl(branch, depth + 1)
					for branch in treepart
				)
				return f"[{newline[1:]}{deeper}{newline[1: -l]}]"

			case dict() if has_nest(treepart) or len(treepart) > max_dict_length:
				deeper = newline.join(
					f"{json_repr(key)}: {impl(val, depth + 1)}"
					for key, val in treepart.items()
				)
				return f"{{{newline[1:]}{deeper}{newline[1: -l]}}}"

			case _:
				return json_repr(treepart)

	return impl(jsontree)


def seconds_from_timestamp(time: str) -> float:
	"""Parses a timestamp into seconds.

	Args:
		 time (str): Timestamp of the format hh:mm:ss.sss.

	Returns:
		 float: Time in seconds.
	"""

	sec = 0

	for magnitude, number in enumerate(reversed(time.split(":"))):
		sec += float(number) * 60**magnitude

	return sec


def timestamp_from_seconds(time: int|float, keep_leading_zeros: bool=False) -> str:
	"""Formats time in seconds into a timestamp.

	Args:
		 time (int | float): Time in seconds. If this is a float the output will include 3 decimal places of seconds.
		 keep_leading_zeros (bool, optional): If True all leading zeros in the format are preserved (e.g. 325 seconds formats to "00:05:25"). If False the zeros are trimmed (the same example formats to "5:25"). Defaults to False.

	Returns:
		 str: Timestamp of the format hh:mm:ss or hh:mm:ss.sss.
	"""

	times = (
		time // 3600,
		time // 60 % 60,
		time % 60
	)

	if not keep_leading_zeros:
		for i, x in enumerate(times):
			if x > 0:
				times = times[i:]
				break
		else: #nobreak
			times = (0,)

	stamps = [f"{t:02.0f}" for t in times]

	if isinstance(time, float):
		stamps[-1] = f"{times[-1]:06.3f}"

	if not keep_leading_zeros:
		stamps[0] = stamps[0].removeprefix("0")

	return ":".join(stamps)


def ordinal(n: int) -> str:
	"""Adds the appropriate suffix for ordered counting in english. E.g. 1st, 3rd, 5th etc."""

	ones = n % 10
	tens = n // 10 % 10

	if (1 <= ones <= 3) and not tens == 1:
		suffix = ["st", "nd", "rd"][ones - 1]
	else:
		suffix = "th"

	return f"{n}{suffix}"

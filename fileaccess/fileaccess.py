from pathlib import Path
import json

from typing import overload, Literal, Iterable, Any


# Shortcuts to often used directories.
desktop = Path.home()/"desktop"
coding = desktop/"coding"
videos = Path.home()/"videos"
python = Path.home()/"source"/"Python"/"volbla"


@overload
def get_files_of_type(directory: Path, extension: str) -> list[Path]: ...
@overload
def get_files_of_type(directory: Path, extension: str, only_most_recent: Literal[True]) -> Path: ...
@overload
def get_files_of_type(directory: Path, extension: str, only_most_recent: Literal[False]) -> list[Path]: ...

def get_files_of_type(directory: Path, extension: str, only_most_recent: bool=False) -> Path | list[Path]:
	"""Looks for files of the given type in the given directory.

	Args:
		directory (Path): Folder to search in.
		extension (str): File extension to search for.
		only_most_recent (bool): Whether to return a list of all matching files, or only the most recently modified file. Defaults to False.

	Returns:
		(Path | list[Path]): Available file(s).
	"""

	if not extension.startswith("."):
		extension = "." + extension

	filelist = list(directory.glob("*" + extension))

	if only_most_recent:
		return max(filelist, key=lambda f: f.stat().st_mtime)

	return filelist


def rename(desired_path: Path) -> Path:
	"""Adds a numeric suffix to the desired filename in case of a name conflict.

	The suffix consists of an underscore and an integer (without padding)
	starting at 1. The filename will be changed if any such suffixed
	files exist, even if the original, suffixless file does not exist
	anymore. The returned path's suffix will always be one greater than
	the greatest existing suffix.

	Args:
		desired_path (Path): The desired, absolute filepath.

	Returns:
		(Path): A filepath which does not already exist.

	Raises:
		TypeError: Argument is not a Path object.
		NotADirectoryError: The parent folder of the desired file does not exist.
	"""

	if not isinstance(desired_path, Path):
		raise TypeError("Argument must be Path object.", desired_path, type(desired_path))
	if not desired_path.parent.is_dir():
		raise NotADirectoryError("Directory doesn't exist.", desired_path.parent)

	existing_files = list(desired_path.parent.iterdir())
	monicre = desired_path.stem + "_"

	existing_suffix_values = [
		int(val) for file in existing_files if (
			file.suffix == desired_path.suffix
			and file.stem.startswith(monicre)
			and (val := file.stem.removeprefix(monicre)).isnumeric()
		)
	]

	if desired_path not in existing_files and len(existing_suffix_values) == 0:
		return desired_path

	next_value = max(existing_suffix_values or (0,)) + 1

	return desired_path.with_stem(monicre + str(next_value))


def _sanitize_path(fp: str|Path, ext: str) -> Path:
	path = Path(fp)
	if not path.is_absolute() and isinstance(fp, str):
		path = desktop/fp

	path = path.with_suffix(path.suffix or ext)
	return rename(path)


def read_text(path: Path) -> str:
	return path.read_text("utf-8")

def write_text(text: str, outfile: Path|str="your text.txt") -> None:
	outfile = _sanitize_path(outfile, ".txt")

	with open(outfile, "x", encoding="utf-8", newline="\n") as f:
		f.write(text)


def read_json(path: Path) -> dict:
	return json.loads(path.read_text("utf-8"))

def write_json(data: dict|list, outfile: Path|str="your data.json") -> None:
	outfile = _sanitize_path(outfile, ".json")

	with open(outfile, "x", encoding="utf-8", newline="\n") as f:
		json.dump(data, fp=f, indent="\t", ensure_ascii=False)


def read_list(path: Path) -> list[str]:
	return path.read_text("utf-8").splitlines()

def write_list(lines: Iterable[Any], outfile: Path|str="your list.txt") -> None:
	outfile = _sanitize_path(outfile, ".txt")

	with open(outfile, "x", encoding="utf-8", newline="\n") as f:
		for line in lines:
			end = "" if (isinstance(line, str) and line.endswith("\n")) else "\n"
			print(line, file=f, end=end)

import os
from typing import Iterator, Tuple
from .processing import is_image_file


def walk_images(input_root: str) -> Iterator[str]:
    for root, _dirs, files in os.walk(input_root):
        for f in files:
            if is_image_file(f):
                yield os.path.join(root, f)


def map_output_path(input_root: str, output_root: str, input_file: str) -> str:
    rel = os.path.relpath(input_file, input_root)
    return os.path.join(output_root, rel)


def pair_paths(input_root: str, output_root: str) -> Iterator[Tuple[str, str]]:
    for f in walk_images(input_root):
        yield f, map_output_path(input_root, output_root, f)

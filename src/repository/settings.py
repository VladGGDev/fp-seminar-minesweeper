"""
Reads settings.properties and builds the repository it describes.
    repository = memory | binary      (default memory)
    game_file = game.pickle           (only for binary)
"""
import os

from src.domain.exceptions import PropertiesFileError
from src.repository.binary_file_repository import BinaryFileRepository
from src.repository.memory_repository import MemoryRepository


def build_repository(reader, base_dir=""):
    """
    :param reader: a PropertiesReader (or any mapping with get)
    :param base_dir: folder a relative game_file is taken from (default: current folder)
    :raises PropertiesFileError: unknown repository type, or binary without game_file
    """
    kind = reader.get("repository") or "memory"
    if kind == "memory":
        return MemoryRepository()
    if kind == "binary":
        if not reader.get("game_file"):
            raise PropertiesFileError("repository = binary needs a game_file.")
        return BinaryFileRepository(os.path.join(base_dir, reader.get("game_file")))
    raise PropertiesFileError(f"Unknown repository type: {kind}")

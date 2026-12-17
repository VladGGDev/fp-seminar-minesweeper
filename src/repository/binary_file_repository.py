"""
Saves / loads the current game to a pickle file.
pickle runs code from the file it loads: only load save files this program wrote.
"""
import pickle

from src.domain.exceptions import RepositoryError


class BinaryFileRepository:
    def __init__(self, file_name):
        self._file_name = file_name

    def save(self, game):
        """:raises RepositoryError: the file can't be written"""
        try:
            with open(self._file_name, "wb") as f:
                pickle.dump(game, f)
        except OSError as err:
            raise RepositoryError(f"Could not save the game to {self._file_name}: {err}") from err

    def load(self):
        """
        :return: the saved game, or None if the file doesn't exist yet
        :raises RepositoryError: the file can't be read or isn't a saved game
        """
        try:
            with open(self._file_name, "rb") as f:
                return pickle.load(f)
        except FileNotFoundError:
            return None
        except (OSError, pickle.UnpicklingError, EOFError) as err:
            raise RepositoryError(f"Could not load the game from {self._file_name}: {err}") from err

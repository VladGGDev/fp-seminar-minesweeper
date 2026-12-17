"""
Custom exception hierarchy (base error, validation, game rule, repository, settings).
The UIs can catch GameError to handle every error raised by the backend.
"""


class GameError(Exception):
    """Base class for all game errors."""


class InvalidMoveError(GameError, ValueError):
    """Bad board parameters or coordinates, or no game started."""


class GameOverError(GameError):
    """A move was made after the game ended."""


class RepositoryError(GameError):
    """The game could not be saved or loaded."""


class PropertiesFileError(GameError, ValueError):
    """Missing or malformed settings.properties file."""

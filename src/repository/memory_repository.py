"""
Keeps the current game in memory.
"""
import copy


class MemoryRepository:
    def __init__(self):
        self._game = None

    def save(self, game):
        # copy, so later changes to the service's game don't silently change the saved one
        self._game = copy.deepcopy(game)

    def load(self):
        """:return: a copy of the saved game, or None if nothing was saved"""
        return copy.deepcopy(self._game)

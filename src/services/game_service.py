"""
Game rules: new game, reveal (with flood fill), flag, win / lose. The UIs talk only to this layer.
"""
import random
from collections import deque

PLAYING, WON, LOST = "playing", "won", "lost"
HIDDEN, FLAG, MINE, EMPTY = "#", "F", "*", "."
MIN_SIZE, MAX_SIZE = 2, 30


class GameError(Exception):
    """Base class for all game errors."""


class InvalidMoveError(GameError):
    """Bad board parameters or coordinates."""


class GameOverError(GameError):
    """A move was made after the game ended."""


class GameService:
    """
    Holds the current game and applies the minesweeper rules to it.
    The game state is a plain dict so any repository can store it:
        rows, cols, mine_count, mines (set of (r, c), or None until the first reveal),
        revealed (set), flagged (set), status (playing / won / lost)
    """

    def __init__(self, repository=None, rng=None):
        """
        :param repository: optional object with save(game) and load() -> game or None
        :param rng: random.Random used to place mines (inject a seeded one for repeatable games)
        """
        self._repo = repository
        self._rng = rng if rng is not None else random.Random()
        self._game = None

    # ---------- setup ----------
    def new_game(self, rows, cols, mine_count, mine_positions=None):
        """
        Start a new game. Mines are placed on the first reveal, so the first click is never a mine,
        unless mine_positions is given (then exactly those cells are mines).
        :raises InvalidMoveError: size outside [MIN_SIZE, MAX_SIZE], or mine count not in [1, rows*cols - 1],
                                  or mine_positions outside the board / not matching mine_count
        """
        errors = []
        for name, value in (("rows", rows), ("cols", cols)):
            if not isinstance(value, int) or not MIN_SIZE <= value <= MAX_SIZE:
                errors.append(f"{name} must be an integer between {MIN_SIZE} and {MAX_SIZE}.")
        if not errors and (not isinstance(mine_count, int) or not 1 <= mine_count <= rows * cols - 1):
            errors.append(f"mines must be an integer between 1 and {rows * cols - 1}.")
        if errors:
            raise InvalidMoveError("\n".join(errors))
        mines = None
        if mine_positions is not None:
            mines = set(mine_positions)
            if len(mines) != mine_count or not all(0 <= r < rows and 0 <= c < cols for r, c in mines):
                raise InvalidMoveError("mine_positions must be mine_count distinct cells on the board.")
        self._game = {"rows": rows, "cols": cols, "mine_count": mine_count, "mines": mines,
                      "revealed": set(), "flagged": set(), "status": PLAYING}
        self._save()
        return self._game

    def load_game(self):
        """
        Replace the current game with the one stored in the repository.
        :return: True if a game was loaded, False if there is no repository or nothing saved
        """
        game = self._repo.load() if self._repo is not None else None
        if game is None:
            return False
        self._game = game
        return True

    # ---------- moves ----------
    def reveal(self, row, col):
        """
        Reveal a cell. A flagged or already revealed cell is left alone. A cell with no
        neighbouring mines also reveals its neighbours (flood fill).
        :return: the game status after the move
        :raises InvalidMoveError: coordinates outside the board, or no game started
        :raises GameOverError: the game already ended
        """
        game = self._playing_game(row, col)
        cell = (row, col)
        if cell in game["flagged"] or cell in game["revealed"]:
            return game["status"]
        if game["mines"] is None:
            self._place_mines(exclude=cell)
        if cell in game["mines"]:
            game["revealed"].add(cell)
            game["status"] = LOST
        else:
            self._flood_fill(cell)
            if len(game["revealed"]) == game["rows"] * game["cols"] - game["mine_count"]:
                game["status"] = WON
        self._save()
        return game["status"]

    def toggle_flag(self, row, col):
        """
        Put a flag on a hidden cell, or remove it if it is already flagged.
        :return: True if the cell is flagged now
        :raises InvalidMoveError: bad coordinates, revealed cell, or no game started
        :raises GameOverError: the game already ended
        """
        game = self._playing_game(row, col)
        cell = (row, col)
        if cell in game["revealed"]:
            raise InvalidMoveError(f"Cell ({row}, {col}) is already revealed.")
        flagged = cell not in game["flagged"]
        (game["flagged"].add if flagged else game["flagged"].discard)(cell)
        self._save()
        return flagged

    # ---------- queries ----------
    @property
    def status(self):
        return self._require_game()["status"]

    @property
    def rows(self):
        return self._require_game()["rows"]

    @property
    def cols(self):
        return self._require_game()["cols"]

    def mines_left(self):
        """Mine count minus the number of flags (can be negative if the player over-flags)."""
        game = self._require_game()
        return game["mine_count"] - len(game["flagged"])

    def adjacent_mines(self, row, col):
        """Number of mines in the 8 cells around (row, col). 0 before mines are placed."""
        mines = self._require_game()["mines"] or set()
        return sum(n in mines for n in self._neighbours((row, col)))

    def cell_view(self, row, col):
        """
        What the player sees in one cell: HIDDEN, FLAG, MINE, EMPTY or a digit 1-8.
        When the game is lost every mine is shown.
        """
        game = self._require_game()
        cell = (row, col)
        if cell in game["revealed"] or (game["status"] == LOST and cell in game["mines"]):
            if cell in (game["mines"] or ()):
                return MINE
            count = self.adjacent_mines(row, col)
            return str(count) if count else EMPTY
        return FLAG if cell in game["flagged"] else HIDDEN

    def board_view(self):
        """The whole board as a list of rows of cell_view strings (what the UIs draw)."""
        return [[self.cell_view(r, c) for c in range(self.cols)] for r in range(self.rows)]

    # ---------- helpers ----------
    def _require_game(self):
        if self._game is None:
            raise InvalidMoveError("No game started.")
        return self._game

    def _playing_game(self, row, col):
        game = self._require_game()
        if game["status"] != PLAYING:
            raise GameOverError(f"The game is over ({game['status']}).")
        if not (isinstance(row, int) and isinstance(col, int)
                and 0 <= row < game["rows"] and 0 <= col < game["cols"]):
            raise InvalidMoveError(f"Cell ({row}, {col}) is outside the {game['rows']}x{game['cols']} board.")
        return game

    def _neighbours(self, cell):
        game = self._game
        row, col = cell
        return [(r, c) for r in range(row - 1, row + 2) for c in range(col - 1, col + 2)
                if (r, c) != cell and 0 <= r < game["rows"] and 0 <= c < game["cols"]]

    def _place_mines(self, exclude):
        game = self._game
        cells = [(r, c) for r in range(game["rows"]) for c in range(game["cols"]) if (r, c) != exclude]
        game["mines"] = set(self._rng.sample(cells, game["mine_count"]))

    def _flood_fill(self, start):
        """Reveal start; spread through cells with 0 adjacent mines. Flagged cells are skipped."""
        game = self._game
        queue = deque([start])
        game["revealed"].add(start)
        while queue:
            cell = queue.popleft()
            if self.adjacent_mines(*cell):
                continue
            for n in self._neighbours(cell):
                if n not in game["revealed"] and n not in game["flagged"] and n not in game["mines"]:
                    game["revealed"].add(n)
                    queue.append(n)

    def _save(self):
        if self._repo is not None:
            self._repo.save(self._game)

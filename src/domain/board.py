"""
Board / cell entities: size, mine positions, revealed and flagged cells, game status.
"""
import random


class Board:
    MINE = "*"

    def __init__(self, rows, cols, mine_count, rng=None):
        if not isinstance(rows, int) or rows < 1:
            raise ValueError("rows must be a positive integer")
        if not isinstance(cols, int) or cols < 1:
            raise ValueError("cols must be a positive integer")

        max_mines = (rows - 1) * (cols - 1)
        if not isinstance(mine_count, int) or not 1 <= mine_count <= max_mines:
            raise ValueError(
                f"mine_count must be between 1 and {max_mines} "
                f"for a {rows}x{cols} board"
            )

        self.rows = rows
        self.cols = cols
        self.mine_count = mine_count
        self._rng = rng or random.Random()

        # None means mines have not been placed yet.
        self._mines = None
        self._cells = [[0 for _ in range(cols)] for _ in range(rows)]

    @property
    def mines_placed(self):
        return self._mines is not None

    def place_mines(self, exclude=None):
        """Place mines, optionally excluding a cell for the first reveal."""
        if self.mines_placed:
            return

        candidates = [
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if (r, c) != exclude
        ]

        if len(candidates) < self.mine_count:
            raise ValueError("Not enough cells available for the requested mines.")

        self._mines = set(self._rng.sample(candidates, self.mine_count))

        for r, c in self._mines:
            self._cells[r][c] = self.MINE

        for r, c in self._mines:
            for nr, nc in self.neighbours(r, c):
                if (nr, nc) not in self._mines:
                    self._cells[nr][nc] += 1

    def neighbours(self, row, col):
        """Yield valid neighbouring coordinates, excluding the cell itself."""
        for r in range(max(0, row - 1), min(self.rows, row + 2)):
            for c in range(max(0, col - 1), min(self.cols, col + 2)):
                if (r, c) != (row, col):
                    yield r, c

    def is_mine(self, row, col):
        self._check_coordinates(row, col)
        return self.mines_placed and (row, col) in self._mines

    def adjacent_mines(self, row, col):
        self._check_coordinates(row, col)
        if not self.mines_placed:
            return 0
        return sum(
            (r, c) in self._mines
            for r, c in self.neighbours(row, col)
        )

    def value_at(self, row, col):
        """Return '*', 0, or the number of neighbouring mines."""
        self._check_coordinates(row, col)
        if not self.mines_placed:
            raise RuntimeError("Mines have not been placed yet.")
        return self._cells[row][col]

    def matrix(self):
        """Return a copy of the underlying matrix."""
        return [row[:] for row in self._cells]

    def _check_coordinates(self, row, col):
        if not (
            isinstance(row, int)
            and isinstance(col, int)
            and 0 <= row < self.rows
            and 0 <= col < self.cols
        ):
            raise ValueError(
                f"Cell ({row}, {col}) is outside the "
                f"{self.rows}x{self.cols} board."
            )

"""
Validation for board parameters (rows, cols, mine count) and coordinates.
"""
from src.domain.exceptions import InvalidMoveError

MIN_SIZE, MAX_SIZE = 2, 30


def validate_board(rows, cols, mine_count, mine_positions=None):
    """
    :raises InvalidMoveError: size outside [MIN_SIZE, MAX_SIZE], mine count not in [1, rows*cols - 1],
                              or mine_positions outside the board / not matching mine_count
    """
    errors = []
    for name, value in (("rows", rows), ("cols", cols)):
        if not _is_int(value) or not MIN_SIZE <= value <= MAX_SIZE:
            errors.append(f"{name} must be an integer between {MIN_SIZE} and {MAX_SIZE}.")
    if not errors and (not _is_int(mine_count) or not 1 <= mine_count <= rows * cols - 1):
        errors.append(f"mines must be an integer between 1 and {rows * cols - 1}.")
    if errors:
        raise InvalidMoveError("\n".join(errors))
    if mine_positions is not None:
        mines = set(mine_positions)
        if len(mines) != mine_count or not all(is_on_board(rows, cols, r, c) for r, c in mines):
            raise InvalidMoveError("mine_positions must be mine_count distinct cells on the board.")


def validate_cell(rows, cols, row, col):
    """:raises InvalidMoveError: (row, col) is not a cell of a rows x cols board"""
    if not is_on_board(rows, cols, row, col):
        raise InvalidMoveError(f"Cell ({row}, {col}) is outside the {rows}x{cols} board.")


def is_on_board(rows, cols, row, col):
    return _is_int(row) and _is_int(col) and 0 <= row < rows and 0 <= col < cols


def _is_int(value):
    # bool is a subclass of int, but True/False are not sizes or coordinates
    return isinstance(value, int) and not isinstance(value, bool)

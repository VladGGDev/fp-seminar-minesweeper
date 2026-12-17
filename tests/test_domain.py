"""
Unit tests for src/domain.
"""
import os
import random
import tempfile
import unittest

from src.domain.board import Board
from src.domain.exceptions import (GameError, GameOverError, InvalidMoveError, PropertiesFileError,
                                   RepositoryError)
from src.domain.properties_reader import PropertiesReader
from src.domain.validators import is_on_board, validate_board, validate_cell


class TestExceptions(unittest.TestCase):
    def test_all_are_game_errors(self):
        for error in (InvalidMoveError, GameOverError, RepositoryError, PropertiesFileError):
            self.assertTrue(issubclass(error, GameError))

    def test_value_errors(self):
        # old code caught ValueError for bad input; it must still work
        self.assertTrue(issubclass(InvalidMoveError, ValueError))
        self.assertTrue(issubclass(PropertiesFileError, ValueError))


class TestValidators(unittest.TestCase):
    def test_valid_board(self):
        validate_board(2, 2, 3)
        validate_board(30, 30, 1, [(29, 29)])

    def test_invalid_board(self):
        for args in ((1, 9, 3), (9, 31, 3), (9, 9, 0), (3, 3, 9), ("9", 9, 3), (True, 9, 3), (9, 9, 2.5),
                     (3, 3, 1, [(5, 5)]), (3, 3, 2, [(0, 0), (0, 0)])):
            with self.assertRaises(InvalidMoveError, msg=args):
                validate_board(*args)

    def test_both_size_errors_reported(self):
        with self.assertRaises(InvalidMoveError) as ctx:
            validate_board(1, 99, 3)
        self.assertIn("rows", str(ctx.exception))
        self.assertIn("cols", str(ctx.exception))

    def test_cell(self):
        self.assertTrue(is_on_board(3, 4, 2, 3))
        validate_cell(3, 4, 0, 0)
        for row, col in ((-1, 0), (3, 0), (0, 4), ("a", 0), (0, None), (False, 0)):
            self.assertFalse(is_on_board(3, 4, row, col))
            with self.assertRaises(InvalidMoveError):
                validate_cell(3, 4, row, col)


class TestBoard(unittest.TestCase):
    def test_invalid_params(self):
        for args in ((0, 3, 1), (3, "3", 1), (3, 3, 0), (3, 3, 5)):
            with self.assertRaises(ValueError):
                Board(*args)

    def test_place_mines(self):
        board = Board(5, 5, 10, rng=random.Random(1))
        self.assertFalse(board.mines_placed)
        with self.assertRaises(RuntimeError):
            board.value_at(0, 0)
        board.place_mines(exclude=(2, 2))
        self.assertTrue(board.mines_placed)
        self.assertFalse(board.is_mine(2, 2))
        cells = [(r, c) for r in range(5) for c in range(5)]
        self.assertEqual(sum(board.is_mine(r, c) for r, c in cells), 10)
        for r, c in cells:
            if not board.is_mine(r, c):
                self.assertEqual(board.value_at(r, c), board.adjacent_mines(r, c))

    def test_place_mines_twice_keeps_mines(self):
        board = Board(4, 4, 3, rng=random.Random(2))
        board.place_mines()
        before = board.matrix()
        board.place_mines()
        self.assertEqual(board.matrix(), before)

    def test_neighbours(self):
        board = Board(3, 3, 1)
        self.assertEqual(len(list(board.neighbours(0, 0))), 3)
        self.assertEqual(len(list(board.neighbours(1, 1))), 8)

    def test_bad_coordinates(self):
        board = Board(3, 3, 1)
        with self.assertRaises(InvalidMoveError):
            board.is_mine(3, 0)


class TestPropertiesReader(unittest.TestCase):
    def _write(self, text):
        fd, path = tempfile.mkstemp(suffix=".properties")
        with os.fdopen(fd, "w") as f:
            f.write(text)
        self.addCleanup(os.remove, path)
        return path

    def test_read(self):
        reader = PropertiesReader(self._write("# comment\n\nui = gui\nrepository=binary\nurl = a=b\n"))
        self.assertEqual(reader["ui"], "gui")
        self.assertEqual(reader.get("repository"), "binary")
        self.assertEqual(reader["url"], "a=b")
        self.assertIsNone(reader.get("missing"))
        self.assertIn("ui", reader)
        self.assertEqual(set(reader), {"ui", "repository", "url"})

    def test_bad_line(self):
        with self.assertRaises(PropertiesFileError):
            PropertiesReader(self._write("ui = cli\nnot a property\n"))

    def test_missing_file(self):
        with self.assertRaises(PropertiesFileError):
            PropertiesReader(os.path.join(tempfile.gettempdir(), "no_such_file.properties"))


if __name__ == "__main__":
    unittest.main()

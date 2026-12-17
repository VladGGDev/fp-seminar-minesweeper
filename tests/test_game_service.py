"""
Unit tests for src/services.
"""
import os
import random
import tempfile
import unittest

from src.domain.exceptions import PropertiesFileError
from src.services.project_init_service import ProjectInitServices

from src.services.game_service import (EMPTY, FLAG, HIDDEN, LOST, MINE, PLAYING, WON, GameOverError,
                                       GameService, InvalidMoveError)


class FakeRepo:
    def __init__(self):
        self.game = None

    def save(self, game):
        self.game = game

    def load(self):
        return self.game


class TestNewGame(unittest.TestCase):
    def test_valid(self):
        service = GameService()
        service.new_game(9, 9, 10)
        self.assertEqual((service.rows, service.cols, service.status, service.mines_left()), (9, 9, PLAYING, 10))
        self.assertTrue(all(cell == HIDDEN for row in service.board_view() for cell in row))

    def test_invalid(self):
        service = GameService()
        for args in ((1, 9, 3), (9, 31, 3), (9, 9, 0), (3, 3, 9), ("9", 9, 3), (3, 3, 1, [(5, 5)])):
            with self.assertRaises(InvalidMoveError):
                service.new_game(*args)

    def test_no_game(self):
        with self.assertRaises(InvalidMoveError):
            GameService().reveal(0, 0)


class TestMoves(unittest.TestCase):
    def setUp(self):
        # 3x3, one mine in the corner
        # * 1 .
        # 1 1 .
        # . . .
        self.service = GameService()
        self.service.new_game(3, 3, 1, mine_positions=[(0, 0)])

    def test_flood_fill_wins(self):
        self.assertEqual(self.service.reveal(2, 2), WON)
        self.assertEqual(self.service.board_view(), [[HIDDEN, "1", EMPTY], ["1", "1", EMPTY], [EMPTY] * 3])

    def test_number_stops_fill(self):
        self.assertEqual(self.service.reveal(1, 1), PLAYING)
        self.assertEqual(self.service.cell_view(1, 1), "1")
        self.assertEqual(self.service.cell_view(2, 2), HIDDEN)

    def test_lose_shows_mines(self):
        self.assertEqual(self.service.reveal(0, 0), LOST)
        self.assertEqual(self.service.cell_view(0, 0), MINE)
        with self.assertRaises(GameOverError):
            self.service.reveal(2, 2)
        with self.assertRaises(GameOverError):
            self.service.toggle_flag(2, 2)

    def test_flag(self):
        self.assertTrue(self.service.toggle_flag(0, 0))
        self.assertEqual((self.service.cell_view(0, 0), self.service.mines_left()), (FLAG, 0))
        self.assertEqual(self.service.reveal(0, 0), PLAYING)  # flagged cell can't be revealed
        self.assertFalse(self.service.toggle_flag(0, 0))
        self.assertEqual(self.service.mines_left(), 1)

    def test_flag_blocks_flood_fill(self):
        self.service.toggle_flag(2, 0)
        self.service.reveal(2, 2)
        self.assertEqual(self.service.cell_view(2, 0), FLAG)
        self.assertEqual(self.service.status, PLAYING)

    def test_flag_revealed_cell(self):
        self.service.reveal(1, 1)
        with self.assertRaises(InvalidMoveError):
            self.service.toggle_flag(1, 1)

    def test_out_of_board(self):
        for row, col in ((-1, 0), (3, 0), (0, 3), ("a", 0)):
            for move in (self.service.reveal, self.service.toggle_flag, self.service.cell_view,
                         self.service.adjacent_mines):
                with self.assertRaises(InvalidMoveError):
                    move(row, col)


class TestFirstClickAndRepository(unittest.TestCase):
    def test_first_click_never_a_mine(self):
        for seed in range(50):
            service = GameService(rng=random.Random(seed))
            service.new_game(2, 2, 3)  # only one safe cell, it must be the clicked one
            self.assertEqual(service.reveal(1, 1), WON)

    def test_save_and_load(self):
        repo = FakeRepo()
        service = GameService(repo)
        self.assertTrue(not service.load_game())
        service.new_game(3, 3, 1, mine_positions=[(0, 0)])
        service.reveal(1, 1)
        other = GameService(repo)
        self.assertTrue(other.load_game())
        self.assertEqual(other.board_view(), service.board_view())


class TestProjectInit(unittest.TestCase):
    def _init(self, text):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        path = os.path.join(folder.name, "settings.properties")
        with open(path, "w") as f:
            f.write(text)
        return ProjectInitServices(path), folder.name

    def test_ui_type(self):
        init, _ = self._init("ui = console\n")
        self.assertEqual(init.get_ui_type(), "cli")
        self.assertEqual(init.get_ui_type("gui"), "gui")
        for text, override in (("ui = web\n", None), ("", None), ("ui = cli\n", "web")):
            init, _ = self._init(text)
            with self.assertRaises(PropertiesFileError):
                init.get_ui_type(override)

    def test_service_saves_next_to_settings(self):
        init, folder = self._init("ui = cli\nrepository = binary\ngame_file = game.pickle\n")
        init.build_service().new_game(3, 3, 1)
        self.assertTrue(os.path.exists(os.path.join(folder, "game.pickle")))
        self.assertTrue(init.build_service().load_game())


if __name__ == "__main__":
    unittest.main()

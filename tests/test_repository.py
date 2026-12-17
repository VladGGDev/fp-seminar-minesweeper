"""
Unit tests for src/repository.
"""
import os
import tempfile
import unittest

from src.domain.exceptions import PropertiesFileError, RepositoryError
from src.repository.binary_file_repository import BinaryFileRepository
from src.repository.memory_repository import MemoryRepository
from src.repository.settings import build_repository
from src.services.game_service import GameService

GAME = {"rows": 3, "cols": 3, "mine_count": 1, "mines": {(0, 0)},
        "revealed": {(1, 1)}, "flagged": set(), "status": "playing"}


class TestMemoryRepository(unittest.TestCase):
    def test_save_load(self):
        repo = MemoryRepository()
        self.assertIsNone(repo.load())
        repo.save(GAME)
        self.assertEqual(repo.load(), GAME)

    def test_saved_game_is_a_copy(self):
        repo = MemoryRepository()
        game = {"revealed": set()}
        repo.save(game)
        game["revealed"].add((0, 0))
        self.assertEqual(repo.load(), {"revealed": set()})


class TestBinaryFileRepository(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.path = os.path.join(self.dir.name, "game.pickle")

    def test_missing_file(self):
        self.assertIsNone(BinaryFileRepository(self.path).load())

    def test_save_load(self):
        BinaryFileRepository(self.path).save(GAME)
        self.assertEqual(BinaryFileRepository(self.path).load(), GAME)

    def test_corrupt_file(self):
        with open(self.path, "wb") as f:
            f.write(b"not a pickle")
        with self.assertRaises(RepositoryError):
            BinaryFileRepository(self.path).load()

    def test_unwritable(self):
        with self.assertRaises(RepositoryError):
            BinaryFileRepository(os.path.join(self.dir.name, "no_dir", "game.pickle")).save(GAME)

    def test_with_service(self):
        service = GameService(BinaryFileRepository(self.path))
        service.new_game(3, 3, 1, mine_positions=[(0, 0)])
        service.reveal(1, 1)
        other = GameService(BinaryFileRepository(self.path))
        self.assertTrue(other.load_game())
        self.assertEqual(other.board_view(), service.board_view())


class TestSettings(unittest.TestCase):
    def test_build(self):
        self.assertIsInstance(build_repository({}), MemoryRepository)
        self.assertIsInstance(build_repository({"repository": "memory"}), MemoryRepository)
        self.assertIsInstance(build_repository({"repository": "binary", "game_file": "g.pickle"}),
                              BinaryFileRepository)

    def test_bad_settings(self):
        for settings in ({"repository": "sql"}, {"repository": "binary"}):
            with self.assertRaises(PropertiesFileError):
                build_repository(settings)


if __name__ == "__main__":
    unittest.main()

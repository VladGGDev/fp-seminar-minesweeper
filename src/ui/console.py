"""
Console UI (frontend): reads commands, calls the game service, prints the board.
"""
from src.services.game_service import GameService, GameError, PLAYING, WON, LOST


class CLI:
    DIFFICULTIES = {
        1: (4, 5, 3),    # Beginner
        2: (8, 10, 11),  # Advanced
    }

    def __init__(self, service=None):
        self._service = service if service is not None else GameService()

    def run_ui(self):
        while True:
            self._print_menu()
            try:
                choice = self._read_int("Your choice: ", "Invalid choice!")
                if choice == 0:
                    print("Bye!")
                    return
                if choice in self.DIFFICULTIES:
                    rows, cols, mines = self.DIFFICULTIES[choice]
                elif choice == 3:
                    rows, cols, mines = self._read_custom_difficulty()
                elif choice == 4:
                    if self._service.load_game() and self._service.status == PLAYING:
                        self._play()
                    else:
                        print("No unfinished saved game.")
                    continue
                else:
                    print("Invalid choice!")
                    continue

                self._service.new_game(rows, cols, mines)
                self._play()
            except (ValueError, GameError) as err:
                print(f"Error: {err}")

    def _play(self):
        while self._service.status == PLAYING:
            self._print_board()
            action = self._next_move_ui()
            if action == "q":
                print("Game abandoned.")
                return

        self._print_board()
        if self._service.status == WON:
            print("You won!")
        elif self._service.status == LOST:
            print("Boom! You hit a mine.")

    def _read_custom_difficulty(self):
        rows = self._read_int("Number of rows: ", "Enter an integer!")
        cols = self._read_int("Number of columns: ", "Enter an integer!")
        mines = self._read_int("Number of mines: ", "Enter an integer!")
        return rows, cols, mines

    def _next_move_ui(self):
        print("Move: [r]eveal, [f]lag/unflag, [q]uit")
        action = input("Action: ").strip().lower()
        if action == "q":
            return "q"
        if action not in ("r", "f"):
            print("Please enter 'r', 'f', or 'q'.")
            return None

        try:
            row = self._read_int("Enter the row: ", "Enter an integer!")
            col = self._read_int("Enter the column: ", "Enter an integer!")
            if action == "r":
                self._service.reveal(row, col)
            else:
                flagged = self._service.toggle_flag(row, col)
                print("Flag placed." if flagged else "Flag removed.")
        except (ValueError, GameError) as err:
            print(f"Error: {err}")
        return action

    def _print_board(self):
        board = self._service.board_view()
        rows, cols = len(board), len(board[0])
        col_width = max(1, len(str(cols - 1)))
        row_width = len(str(rows - 1))

        header = " " * (row_width + 2) + " ".join(f"{c:>{col_width}}" for c in range(cols))
        print(f"\nMines left: {self._service.mines_left()}")
        print(header)
        print(" " * (row_width + 1) + "-" * (len(header) - row_width - 1))
        for r, row in enumerate(board):
            line = " ".join(f"{cell:>{col_width}}" for cell in row)
            print(f"{r:>{row_width}} |{line}")
        print()

    @staticmethod
    def _read_int(prompt, error_message):
        try:
            return int(input(prompt))
        except ValueError:
            raise ValueError(error_message)

    @staticmethod
    def _print_menu():
        print("""
        =========== Mine Sweeper =========
        Choose the difficulty:
1. Beginner (4x5, 3 mines)
2. Advanced (8x10, 11 mines)
3. Custom
4. Continue saved game
0. Exit
        """)


if __name__ == "__main__":
    ui = CLI()
    ui.run_ui()

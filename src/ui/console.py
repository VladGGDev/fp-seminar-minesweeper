"""
Console UI (frontend): reads commands, calls the game service, prints the board.
"""
from GAME import minesweeper


class CLI:
    # choice: arguments passed to minesweeper()
    DIFFICULTIES = {
        1: (4, 5, 3),    # Beginner
        2: (8, 10, 11),  # Advanced
    }

    def __init__(self):
        self.__game = minesweeper(*self.DIFFICULTIES[1])

    def run_ui(self):
        
        self._print_menu()
        choice = self._read_int("Your choice: ", "Invalid choice!")

        if choice == 0:
            print("Bye!")
        elif choice in self.DIFFICULTIES:
            self.__game = minesweeper(*self.DIFFICULTIES[choice])
        elif choice == 3:
            self.__game = minesweeper(*self._read_custom_difficulty())
            # TODO: call a play function which, until we have a winner,
            # displays the other board, reads the next move and makes it

    def _read_custom_difficulty(self):
        rows = self._read_int("Number of rows: ", "Enter an integer!")
        cols = self._read_int("Number of columns: ", "Enter an integer!")
        mines = self._read_int("Number of mines: ", "Enter an integer!")
        if rows < 2 or cols < 2:
            raise ValueError("The board must be at least 2x2!")
        if mines < 1 or mines >= rows * cols:
            raise ValueError("The number of mines must be between 1 and " + str(rows * cols - 1) + "!")
        return rows, cols, mines

    def next_move_ui(self):
        print("Enter your next move!")
        self._read_int("Enter the line: ", "Enter an integer!")
        self._read_int("Enter the column: ", "Enter an integer!")

    @staticmethod
    def _read_int(prompt, error_message):
        try:
            return int(input(prompt))
        except ValueError:
            raise ValueError(error_message)

    def _print_menu(self):
        print("""
        =========== Mine Sweeper =========
        Choose the difficulty:
        1. Beginner
        2. Advanced
        3. Custom
        0. Exit
        """)


if __name__ == '__main__':
    ui = CLI()
    ui.run_ui()

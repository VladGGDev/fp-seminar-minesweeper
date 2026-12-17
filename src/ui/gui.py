"""
Graphical UI (frontend, tkinter): grid of cells, left click reveals, right click flags.
All the rules live in GameService; this file only draws its board_view and forwards clicks.
"""
import sys
import tkinter as tk
from tkinter import messagebox, simpledialog

from src.services.game_service import (EMPTY, FLAG, HIDDEN, LOST, MINE, PLAYING, WON, GameError,
                                       GameService)

NUMBER_COLORS = {1: "blue", 2: "green", 3: "red", 4: "darkblue", 5: "darkred", 6: "teal", 7: "black", 8: "gray"}
HIDDEN_BG, REVEALED_BG, MINE_BG = "#bdbdbd", "#e0e0e0", "red"
# macOS reports the right mouse button as Button-2 (and Ctrl+click), the others as Button-3
RIGHT_CLICKS = ("<Button-2>", "<Control-Button-1>") if sys.platform == "darwin" else ("<Button-3>",)


class GUI:
    DIFFICULTIES = {
        "Beginner": (9, 9, 10),
        "Intermediate": (16, 16, 40),
        "Expert": (16, 30, 99),
    }

    def __init__(self, service=None):
        self._service = service if service is not None else GameService()
        self.root = tk.Tk()
        self.root.title("MineSweeper")
        self.cells = {}
        self._difficulty = tk.StringVar(value="Beginner")
        self._create_widgets()

        # continue an unfinished saved game, otherwise start a new one
        if not (self._try(self._service.load_game) and self._service.status == PLAYING):
            self.new_game()
        else:
            self._build_grid()

    # ---------- widgets ----------
    def _create_widgets(self):
        top_frame = tk.Frame(self.root, pady=5)
        top_frame.pack()

        self.mine_label = tk.Label(top_frame, font=("Arial", 12, "bold"))
        self.mine_label.pack(side=tk.LEFT, padx=10)

        tk.OptionMenu(top_frame, self._difficulty, *self.DIFFICULTIES, "Custom...",
                      command=lambda _: self.new_game()).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="Restart", command=self.new_game, font=("Arial", 10)).pack(side=tk.LEFT, padx=5)

        self.status_label = tk.Label(self.root, font=("Arial", 12))
        self.status_label.pack()

        self.grid_frame = tk.Frame(self.root)
        self.grid_frame.pack(padx=10, pady=10)

    def _build_grid(self):
        for cell in self.cells.values():
            cell.destroy()
        self.cells.clear()
        for r in range(self._service.rows):
            for c in range(self._service.cols):
                # Labels, not Buttons: macOS buttons ignore background colours
                cell = tk.Label(self.grid_frame, width=2, font=("Arial", 12, "bold"), relief=tk.RAISED, bd=2)
                cell.bind("<Button-1>", lambda e, r=r, c=c: self.left_click(r, c))
                for event in RIGHT_CLICKS:
                    cell.bind(event, lambda e, r=r, c=c: self.right_click(r, c))
                cell.grid(row=r, column=c)
                self.cells[(r, c)] = cell
        self._redraw()

    # ---------- actions ----------
    def new_game(self):
        if self._difficulty.get() == "Custom...":
            size = self._ask_custom()
            if size is None:
                return
        else:
            size = self.DIFFICULTIES[self._difficulty.get()]
        if self._try(self._service.new_game, *size) is not None:
            self._build_grid()

    def left_click(self, r, c):
        if self._service.status == PLAYING and self._try(self._service.reveal, r, c) is not None:
            self._redraw()
            if self._service.status == WON:
                messagebox.showinfo("You Win", "All safe cells revealed!")
            elif self._service.status == LOST:
                messagebox.showinfo("Game Over", "Boom! HOPAAAA bro died!")

    def right_click(self, r, c):
        # flagging a revealed cell is not an error worth a popup, just ignore it
        if self._service.status == PLAYING and self._service.cell_view(r, c) in (HIDDEN, FLAG):
            self._try(self._service.toggle_flag, r, c)
            self._redraw()

    # ---------- drawing ----------
    def _redraw(self):
        for r, row in enumerate(self._service.board_view()):
            for c, view in enumerate(row):
                self._draw_cell(self.cells[(r, c)], view)
        self.mine_label.config(text=f"Mines: {self._service.mines_left()}")
        self.status_label.config(text={PLAYING: "", WON: "You won!", LOST: "You lost."}[self._service.status])

    @staticmethod
    def _draw_cell(cell, view):
        if view == HIDDEN:
            cell.config(text="", relief=tk.RAISED, bg=HIDDEN_BG)
        elif view == FLAG:
            cell.config(text="🚩", fg="red", relief=tk.RAISED, bg=HIDDEN_BG)
        elif view == MINE:
            cell.config(text="💣", relief=tk.SUNKEN, bg=MINE_BG)
        elif view == EMPTY:
            cell.config(text="", relief=tk.SUNKEN, bg=REVEALED_BG)
        else:
            cell.config(text=view, fg=NUMBER_COLORS[int(view)], relief=tk.SUNKEN, bg=REVEALED_BG)

    # ---------- helpers ----------
    def _ask_custom(self):
        values = []
        for name, high in (("rows", 30), ("columns", 30), ("mines", 899)):
            value = simpledialog.askinteger("Custom", f"Number of {name}:", parent=self.root, minvalue=1, maxvalue=high)
            if value is None:
                return None
            values.append(value)
        return tuple(values)

    def _try(self, action, *args):
        """Run a service call; show the error and return None if it fails."""
        try:
            return action(*args)
        except GameError as err:
            messagebox.showerror("Error", str(err), parent=self.root)
            return None

    def run(self):
        # started from a terminal, the window opens behind it on macOS: raise it once
        self.root.lift()
        self.root.attributes("-topmost", True)
        self.root.after(300, self.root.attributes, "-topmost", False)
        self.root.focus_force()
        self.root.mainloop()


if __name__ == "__main__":
    GUI().run()

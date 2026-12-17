"""
Graphical UI (frontend, tkinter): grid of buttons, left click reveals, right click flags.
"""
import tkinter as tk
from tkinter import messagebox
import random

class GUI:
    def __init__(self, rows: int=9, cols: int=9, mines: int=10):
        self.root = tk.Tk()
        self.root.title("MineSweeper")
        self.rows = rows
        self.cols = cols
        self.mines = mines

        self.buttons = {}
        self.mine_positions = set()
        self.flags = set()
        self.revealed = set()

        self.create_widgets()

    def create_widgets(self):
        # Top control panel
        top_frame = tk.Frame(self.root, pady=5)
        top_frame.pack()

        self.mine_label = tk.Label(top_frame, text=f"Mines: {self.mines}", font=('Arial', 12, "bold"))
        self.mine_label.pack(side=tk.LEFT, padx=10)

        reset_btn = tk.Button(top_frame, text="Restart", command=self.reset_game, font=('Arial', 10))
        reset_btn.pack(side=tk.RIGHT, padx=10)

        # game grid frame
        self.grid_frame = tk.Frame(self.root)
        self.grid_frame.pack(padx=10, pady=10)

        for r in range(self.rows):
            for c in range(self.cols):
                btn = tk.Button(
                    self.grid_frame,
                    width=3,
                    height=1,
                    font=('Arial', 12, "bold"),
                    relief=tk.RAISED,
                    command=lambda r=r, c=c: self.left_click(r, c)
                )
                btn.bind("<Button-3>", lambda e, r=r, c=c: self.right_click(r, c))
                btn.grid(row=r, column=c)
                self.buttons[(r, c)] = btn

    def place_mines(self):
        while len(self.mine_positions) < self.mines:
            r = random.randint(0, self.rows - 1)
            c = random.randint(0, self.cols - 1)
            self.mine_positions.add((r, c))

    def get_neighbours(self, r: int, c: int):
        neighbours = []
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    neighbours.append((nr, nc))
        return neighbours

    def count_adjacent_mines(self, r: int, c: int):
        return sum(1 for n in self.get_neighbours(r, c) if n in self.revealed)

    def left_click(self, r: int, c: int):
        if self.game_over or (r, c) in self.flags or (r, c) in self.revealed:
            return

        if (r, c) in self.mine_positions:
            self.reveal_mines()
            self.game_over = True
            messagebox.showinfo("Game Over", "Boom! HOPAAAA bro died!")
            return

        self.reveal_cell(r, c)
        self.check_win()


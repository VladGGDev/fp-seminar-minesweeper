"""
Graphical UI (frontend, tkinter): grid of buttons, left click reveals, right click flags.
"""
import tkinter as tk
from tkinter import messagebox
import random

class GUI:
    def __init__(self, rows: int=9, col: int=9, mines: int=10):
        self.root = tk.Tk()
        self.root.title("MineSweeper")
        self.rows = rows
        self.col = col
        self.mines = mines

        self.buttons = {}
        self.mine_positions = set()
        self.flags = set()
        self.revealed = set()

        self.create_widgets()

    def create_widgets(self):
        pass


    def place_mines(self):
        while len(self.mine_positions) < self.mines:
            r = random.randint(0, self.rows - 1)
            c = random.randint(0, self.col - 1)
            self.mine_positions.add((r, c))



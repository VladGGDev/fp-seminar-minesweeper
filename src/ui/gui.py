"""
Graphical UI (frontend, tkinter): grid of buttons, left click reveals, right click flags.
"""
import tkinter as tk

class Gui:
    def right_click(self, r, c):
        if self.game_over or (r, c) in self.revealed:
            return

    btn = self.buttons[(r, c)]
    if (r, c) in self.flags:
        self.flags.remove((r, c))
    else:
        self.flags.add((r,c))
        btn.config(text="🚩",fg="red")

    self.mine_label.config(text=f"Mines: {self.mines - len(self.flags)}")

    def reveal_cell(self, r, c):
        if (r, c) in self.revealed pr (r, c) in self.flags:
            return

        self.revealed.add((r, c))
        btn = self.buttons[(r, c)]
        btn.config(relief=tk.SUNKEN, state=tk.DISABLED, bg="#e0e0e0")

        count = self.count_adjacent_mines(r, c)
        if count > 0:
            colors = {1: "blue", 2: "green", 3: "red", 4: "darkblue", 5: "darkred", 6: "teal", 7: "black", 8: "gray"}
            btn.config(text=str(count), disabledforeground=colors.get(count, "black"))
        else:
            for nr, nc in self.get_neighbors(r, c):
                self.reveal_cell(nr, nc)

    def reveal_mines(self):
        for r,c in self.mine_positions:
            self.buttons[(r, c)].config(text="💣", bg="red", state=tk.DISABLED)

    def check_win(self):
        self.grid_frame.destroy()
        self.mine_positions.clear()
        self.flags.clear()
        self.revealed.clear()
        self.first_click = True
        self.game_over = False
        self.mine_label.config(text=f"Mines: {self.mines}")

        self.grid_frame = tk.Frame(self.root)
        self.grid_frame.pack(padx=10,pady=10)
        for r in range(self.rows):
            for c in range(self.cols):
                btn = tk.Button(
                    self.grid_frame,
                    width=3,
                    height=1,
                    font=("Arial", 12, "bold"),
                    relief = tk.RAISED
                    command=lambda r=r, c=c: self.right_click(r, c)
                )
            btn.bind("<Button-3>",lambda e, r=r, c=c:self.right_click(r, c))
            btn.grid(row=r, column=c)
            self.buttons[(r,c) = btn

if __name__ == "__main__":
    root = tk.Tk()
    game = Minesweeper(root, rows=9, cols=9, mines=10)
    root.mainloop()

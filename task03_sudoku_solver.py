import tkinter as tk
import copy, time, random

BG      = "#070e1a"
CARD    = "#0c1729"
SURFACE = "#111f35"
ACCENT  = "#00d4e8"
DIM     = "#1a2d4a"
TEXT    = "#e8f4f8"
TEXT2   = "#5a8a9f"
TEXT3   = "#1e3a52"
GREEN   = "#00e5a0"
RED     = "#ff4d6d"
ORANGE  = "#ff8c42"
YELLOW  = "#ffd166"
GIVEN_BG  = "#111f35"
SOLVED_FG = "#00d4e8"
ERROR_BG  = "#1f0a0e"

PUZZLES = {
    "Easy": [
        [5,3,0,0,7,0,0,0,0],[6,0,0,1,9,5,0,0,0],[0,9,8,0,0,0,0,6,0],
        [8,0,0,0,6,0,0,0,3],[4,0,0,8,0,3,0,0,1],[7,0,0,0,2,0,0,0,6],
        [0,6,0,0,0,0,2,8,0],[0,0,0,4,1,9,0,0,5],[0,0,0,0,8,0,0,7,9],
    ],
    "Medium": [
        [0,0,0,2,6,0,7,0,1],[6,8,0,0,7,0,0,9,0],[1,9,0,0,0,4,5,0,0],
        [8,2,0,1,0,0,0,4,0],[0,0,4,6,0,2,9,0,0],[0,5,0,0,0,3,0,2,8],
        [0,0,9,3,0,0,0,7,4],[0,4,0,0,5,0,0,3,6],[7,0,3,0,1,8,0,0,0],
    ],
    "Hard": [
        [0,0,0,0,0,0,0,0,0],[0,0,0,0,0,3,0,8,5],[0,0,1,0,2,0,0,0,0],
        [0,0,0,5,0,7,0,0,0],[0,0,4,0,0,0,1,0,0],[0,9,0,0,0,0,0,0,0],
        [5,0,0,0,0,0,0,7,3],[0,0,2,0,1,0,0,0,0],[0,0,0,0,4,0,0,0,9],
    ],
}

class SudokuSolver(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Sudoku Solver")
        self.geometry("520x660")
        self.configure(bg=BG)
        self.resizable(False,False)
        self.cells    = [[None]*9 for _ in range(9)]
        self.cvars    = [[tk.StringVar() for _ in range(9)] for _ in range(9)]
        self.original = [[0]*9 for _ in range(9)]
        self._ui()
        self._load("Easy")

    def _ui(self):
        # header
        h = tk.Frame(self, bg=BG)
        h.pack(fill="x", padx=24, pady=(22,0))
        tk.Label(h, text="Sudoku", bg=BG, fg=TEXT2,
                 font=("SF Pro Display","12")).pack(side="left")
        tk.Label(h, text=" Solver", bg=BG, fg=TEXT,
                 font=("SF Pro Display","12","bold")).pack(side="left")

        # difficulty
        dr = tk.Frame(self, bg=BG)
        dr.pack(pady=(12,0))
        self.d_btns = {}
        for name in PUZZLES:
            b = tk.Button(dr, text=name, bg=DIM, fg=TEXT2,
                          font=("SF Pro Display","9"), bd=0,
                          padx=14, pady=5, cursor="hand2", relief="flat",
                          command=lambda n=name: self._load(n))
            b.pack(side="left", padx=4)
            self.d_btns[name] = b

        # grid
        gf = tk.Frame(self, bg=DIM, padx=2, pady=2)
        gf.pack(pady=(14,0))
        inner = tk.Frame(gf, bg=DIM)
        inner.pack()
        vcmd = (self.register(lambda v: v=="" or (v.isdigit() and 1<=int(v)<=9)), '%P')
        for r in range(9):
            for c in range(9):
                pr = 3 if r in (2,5) else 1
                pc = 3 if c in (2,5) else 1
                bg = GIVEN_BG
                e = tk.Entry(inner, textvariable=self.cvars[r][c],
                             width=2, justify="center",
                             bg=bg, fg=TEXT,
                             insertbackground=ACCENT,
                             font=("SF Pro Display","14","bold"),
                             bd=0, highlightthickness=0,
                             validate="key", validatecommand=vcmd)
                e.grid(row=r, column=c, padx=(1,pc), pady=(1,pr), ipadx=7, ipady=6)
                self.cells[r][c] = e

        # status
        self.status_lbl = tk.Label(self, text="", bg=BG, fg=TEXT2,
                                    font=("SF Pro Display","11"))
        self.status_lbl.pack(pady=(14,0))

        # controls
        cr = tk.Frame(self, bg=BG)
        cr.pack(pady=(10,0))
        btns = [("Solve", ACCENT, BG, self._solve),
                ("Clear", DIM, TEXT2, self._clear),
                ("Validate", DIM, TEXT2, self._validate),
                ("Hint", DIM, TEXT2, self._hint)]
        for txt,bg,fg,cmd in btns:
            tk.Button(cr, text=txt, bg=bg, fg=fg,
                      font=("SF Pro Display","10","bold"), bd=0,
                      padx=14, pady=7, cursor="hand2", relief="flat",
                      command=cmd).pack(side="left", padx=4)

        tk.Label(self, text="Task 03  ·  Software Engineering Intern",
                 bg=BG, fg=TEXT3, font=("SF Pro Display","8")).pack(side="bottom", pady=10)

    def _load(self, name):
        self.cur = name
        for n,b in self.d_btns.items():
            b.config(bg=ACCENT if n==name else DIM,
                     fg=BG    if n==name else TEXT2)
        p = copy.deepcopy(PUZZLES[name])
        self.original = copy.deepcopy(p)
        for r in range(9):
            for c in range(9):
                v = p[r][c]
                self.cvars[r][c].set(str(v) if v else "")
                self.cells[r][c].config(
                    fg=TEXT, bg=GIVEN_BG,
                    state="readonly" if v else "normal",
                    readonlybackground=SURFACE)
        self.status_lbl.config(text=f"{name} puzzle loaded — click Solve", fg=TEXT2)

    def _get_grid(self):
        return [[int(self.cvars[r][c].get()) if self.cvars[r][c].get() else 0
                 for c in range(9)] for r in range(9)]

    def _valid(self, g, r, c, n):
        if n in g[r]: return False
        if n in [g[i][c] for i in range(9)]: return False
        br,bc = (r//3)*3,(c//3)*3
        return not any(g[i][j]==n for i in range(br,br+3) for j in range(bc,bc+3))

    def _backtrack(self, g):
        for r in range(9):
            for c in range(9):
                if g[r][c]==0:
                    for n in range(1,10):
                        if self._valid(g,r,c,n):
                            g[r][c]=n
                            if self._backtrack(g): return True
                            g[r][c]=0
                    return False
        return True

    def _solve(self):
        g = self._get_grid()
        t = time.time()
        if self._backtrack(g):
            ms = (time.time()-t)*1000
            for r in range(9):
                for c in range(9):
                    self.cvars[r][c].set(str(g[r][c]))
                    if self.original[r][c]==0:
                        self.cells[r][c].config(fg=SOLVED_FG)
            self.status_lbl.config(text=f"Solved in {ms:.1f}ms using backtracking  ✓", fg=GREEN)
        else:
            self.status_lbl.config(text="No solution exists for this puzzle", fg=RED)

    def _clear(self):
        for r in range(9):
            for c in range(9):
                if self.original[r][c]==0:
                    self.cvars[r][c].set("")
                    self.cells[r][c].config(fg=TEXT, bg=GIVEN_BG)
        self.status_lbl.config(text="Board cleared", fg=TEXT2)

    def _validate(self):
        g = self._get_grid()
        errs = 0
        for r in range(9):
            for c in range(9):
                v = g[r][c]
                if not v: continue
                g[r][c]=0
                if not self._valid(g,r,c,v):
                    self.cells[r][c].config(bg=ERROR_BG); errs+=1
                else:
                    self.cells[r][c].config(bg=GIVEN_BG)
                g[r][c]=v
        msg = f"{errs} conflict(s) found" if errs else "No conflicts — puzzle is valid ✓"
        self.status_lbl.config(text=msg, fg=RED if errs else GREEN)

    def _hint(self):
        g = self._get_grid()
        empty = [(r,c) for r in range(9) for c in range(9) if g[r][c]==0]
        if not empty:
            self.status_lbl.config(text="Board is complete!", fg=GREEN); return
        solved = copy.deepcopy(g)
        if not self._backtrack(solved):
            self.status_lbl.config(text="No solution — can't give hint", fg=RED); return
        r,c = random.choice(empty)
        self.cvars[r][c].set(str(solved[r][c]))
        self.cells[r][c].config(fg=YELLOW)
        self.status_lbl.config(text=f"Hint placed at row {r+1}, col {c+1}", fg=YELLOW)

if __name__=="__main__":
    SudokuSolver().mainloop()

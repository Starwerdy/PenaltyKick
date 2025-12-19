import wx
import random, time

class PenaltyShootout(wx.Frame):
    def __init__(self):
        super().__init__(None, title="Penalty Shootout", size=(1200, 800))
        self.Maximize()
        self.SetBackgroundColour('#0a0e14')
        
        # Game State
        self.scores = [0, 0] # [Player, CPU]
        self.round, self.turn = 1, "player"
        self.draw_func, self.click_area = None, None
        
        # Assets & Fonts
        self.font_xl = wx.Font(72, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD, False, "Agency FB")
        self.font_lg = wx.Font(36, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL, False, "Agency FB")
        self.font_md = wx.Font(24, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD, False, "Agency FB")
        self.font_sm = wx.Font(16, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL, False, "Agency FB")
        
        # Colors
        self.c_bg = '#0a0e14'   # Dark Background
        self.c_pri = '#58a6ff'  # Blue
        self.c_acc = "#008000"  # Gold (Net Color)
        self.c_red = '#f85149'  # Red
        self.c_grn = '#7ee787'  # Green
        self.c_anet = '#ffd700'
        # Layout Setup
        main = wx.BoxSizer(wx.VERTICAL)
        
        # Canvas
        self.cvs = wx.Panel(self)
        self.cvs.SetBackgroundColour(self.c_bg)
        self.cvs.Bind(wx.EVT_PAINT, lambda e: self.render(wx.PaintDC(self.cvs)))
        self.cvs.Bind(wx.EVT_LEFT_DOWN, self.on_click)
        main.Add(self.cvs, 1, wx.EXPAND)

        # Control Buttons
        bp = wx.Panel(self); bp.SetBackgroundColour(self.c_bg)
        bs = wx.BoxSizer(wx.HORIZONTAL)
        self.btns = []
        for t, c, tag in [("◄ LEFT", self.c_red, "left"), ("▲ CENTER", self.c_pri, "center"), ("► RIGHT", self.c_acc, "right")]:
            b = wx.Button(bp, label=t, size=(160, 50))
            b.SetBackgroundColour(c); b.SetForegroundColour('black'); b.SetFont(self.font_md)
            b.Bind(wx.EVT_BUTTON, lambda e, x=tag: self.play(x))
            bs.Add(b, 0, wx.ALL, 20); self.btns.append(b)
        bp.SetSizer(bs)
        main.Add(bp, 0, wx.ALIGN_CENTER | wx.BOTTOM, 20)

        self.SetSizer(main); self.set_state("start"); self.Show()

    # --- Rendering System ---
    def render(self, dc):
        dc.Clear()
        w, h = self.cvs.GetSize()
        
        # Always draw scoreboard unless on start screen
        if self.draw_func != self.draw_start: 
            self.draw_scoreboard(dc, w)
            
        if self.draw_func: self.draw_func(dc)

    def txt(self, dc, t, x, y, font, color, center=True):
        dc.SetFont(font); dc.SetTextForeground(color)
        w, h = dc.GetTextExtent(t)
        dc.DrawText(t, x - (w//2 if center else 0), y - (h//2 if center else 0))

    def draw_scoreboard(self, dc, w):
        # Glass Panel
        rect_w, rect_h = 500, 90
        rx, ry = (w - rect_w)//2, 30
        
        dc.SetPen(wx.Pen(self.c_pri, 2)); dc.SetBrush(wx.Brush('#161b22'))
        dc.DrawRoundedRectangle(rx, ry, rect_w, rect_h, 15)
        
        # Text
        self.txt(dc, f"ROUND {self.round} / 3", w//2, ry + 25, self.font_sm, self.c_acc)
        
        p_col = self.c_grn if self.turn == "player" else self.c_pri
        c_col = self.c_grn if self.turn == "cpu" else self.c_pri
        
        self.txt(dc, f"PLAYER  {self.scores[0]}", w//2 - 120, ry + 60, self.font_md, p_col)
        self.txt(dc, "-", w//2, ry + 60, self.font_md, 'white')
        self.txt(dc, f"{self.scores[1]}  CPU", w//2 + 120, ry + 60, self.font_md, c_col)
        
        turn_txt = "SHOOT!" if self.turn == "player" else "DEFEND!"
        self.txt(dc, turn_txt, w//2, ry + 130, self.font_lg, self.c_grn if self.turn == "player" else self.c_red)

    def draw_field(self, dc):
        w, h = self.cvs.GetSize()
        gx, gy, gw, gh = w//2-300, h//2-120, 600, 260
        
        # --- REMOVED THE GROUND RECTANGLE HERE ---
        
        # Net Frame (Golden)
        dc.SetPen(wx.Pen(self.c_anet, 4)); dc.SetBrush(wx.Brush('#0d1117'))
        dc.DrawRectangle(gx, gy, gw, gh)
        
        # Net Grid (Golden)
        dc.SetPen(wx.Pen(self.c_acc, 1))
        for i in range(gx, gx+gw, 40): dc.DrawLine(i, gy, i, gy+gh)
        for i in range(gy, gy+gh, 40): dc.DrawLine(gx, i, gx+gw, i)

    # --- States ---
    def set_state(self, mode):
        if mode == "start":
            self.draw_func = self.draw_start
            self.click_area = lambda w, h: (w//2-100, h//2+80, w//2+100, h//2+140)
            self.action = self.reset
        elif mode == "game":
            self.draw_func = self.draw_field
            self.click_area = None
        elif mode == "end":
            self.draw_func = self.draw_end
            self.click_area = lambda w, h: (0, 0, w, h)
            self.action = self.reset
            
        self.cvs.Refresh()
        self.cvs.SetCursor(wx.Cursor(wx.CURSOR_HAND if self.click_area else wx.CURSOR_ARROW))

    def draw_start(self, dc):
        w, h = self.cvs.GetSize()
        self.txt(dc, "PENALTY SHOOTOUT", w//2, h//2 - 100, self.font_xl, self.c_pri)
        self.txt(dc, "BEST OF 3 ROUNDS", w//2, h//2 - 20, self.font_md, self.c_grn)
        dc.SetPen(wx.Pen(self.c_pri, 3)); dc.SetBrush(wx.Brush('#161b22'))
        dc.DrawRectangle(w//2 - 100, h//2 + 80, 200, 60)
        self.txt(dc, "START", w//2, h//2 + 110, self.font_md, 'white')

    def draw_end(self, dc):
        self.draw_field(dc)
        w, h = self.cvs.GetSize()
        dc.SetBrush(wx.Brush(wx.Colour(10, 14, 20, 230)))
        dc.DrawRectangle(0, 0, w, h)
        
        res = "VICTORY" if self.scores[0] > self.scores[1] else "DEFEAT" if self.scores[1] > self.scores[0] else "DRAW"
        col = self.c_grn if res == "VICTORY" else self.c_red if res == "DEFEAT" else self.c_acc
        
        self.txt(dc, res, w//2, h//2 - 60, self.font_xl, col)
        self.txt(dc, f"{self.scores[0]} - {self.scores[1]}", w//2, h//2 + 40, self.font_lg, 'white')
        self.txt(dc, "[ CLICK TO RESTART ]", w//2, h//2 + 120, self.font_sm, self.c_pri)

    # --- Game Logic ---
    def on_click(self, e):
        if self.click_area:
            w, h = self.cvs.GetSize()
            x1, y1, x2, y2 = self.click_area(w, h)
            if x1 <= e.GetX() <= x2 and y1 <= e.GetY() <= y2: self.action()

    def reset(self):
        self.scores, self.round, self.turn = [0, 0], 1, "player"
        for b in self.btns: b.Enable()
        self.set_state("game")

    def play(self, choice):
        for b in self.btns: b.Disable()
        
        cpu_choice = random.choice(["left", "center", "right"])
        shooter = choice if self.turn == "player" else cpu_choice
        keeper = cpu_choice if self.turn == "player" else choice
        goal = shooter != keeper

        w, h = self.cvs.GetSize()
        pos_x = {"left": w//2-200, "center": w//2, "right": w//2+200}
        
        def animate(dc, by=None):
            self.draw_field(dc)
            kx = pos_x[keeper]
            dc.SetBrush(wx.Brush("#fcde1a")); dc.SetPen(wx.Pen('red', 4))
            dc.DrawRoundedRectangle(kx-50, h//2-60, 100, 60, 10)
            self.txt(dc, "KEEPER", kx, h//2-30, self.font_sm, 'black')
            
            # Ball
            if by is not None:
                dc.SetBrush(wx.Brush('white')); dc.SetPen(wx.Pen('black'))
                dc.DrawCircle(pos_x[shooter], int(by), 18)

        # Animation Loop
        for y in range(h-100, h//2-60, -20):
            self.draw_func = lambda dc, y=y: animate(dc, y)
            self.cvs.Refresh(); wx.Yield(); time.sleep(0.02)

        # Result Display
        if goal: self.scores[0 if self.turn == "player" else 1] += 1
        
        txt, col = ("GOAL!", self.c_grn) if goal else ("SAVED!", self.c_red)
        self.draw_func = lambda dc: [animate(dc, h//2-60), self.txt(dc, txt, w//2, h//2, self.font_xl, col)]
        self.cvs.Refresh(); wx.Yield(); time.sleep(1.2)

        # Next Turn Logic
        self.turn = "cpu" if self.turn == "player" else "player"
        if self.turn == "player": self.round += 1
        
        if self.round > 3: self.set_state("end")
        else: 
            self.set_state("game")
            for b in self.btns: b.Enable()

if __name__ == '__main__':
    app = wx.App()
    PenaltyShootout()
    app.MainLoop()

"""Animated playback of an exact seeded test run, with a fixed-time reference."""
import tkinter as tk
from tkinter import ttk

from agent import QAgent, encode
from arrivals import generate, SCENARIOS
from main import controller, NAMES
from training import run
from environment import TrafficIntersectionEnvironment as Traffic

BG, ROAD, WHITE = "#0b1828", "#24354b", "#eef6ff"
MINT, GOLD = "#55e9bb", "#ffc072"
SIGNALS = {"red": "#ff627a", "green": MINT, "yellow": GOLD}
DIRECTIONS = [(0,-1), (0,1), (1,0), (-1,0)]


def replay(name, scenario, seed):
    trace = generate(scenario, seed=seed)
    policy = controller(name, seed + 1000)
    frames, baseline = [], []

    def capture(e, row, state, action):
        q = policy.q.get(encode(state), (0, 0)) if isinstance(policy, QAgent) else None
        frames.append((e.state[:4], e.last_lights, row, e.passed, e.total_wait,
                       e.arrived, e.switches, action, q,
                       Traffic.allowed(state.green_elapsed, state.clearance_left)))

    run(controller("Fixed", seed), trace,
        watch=lambda e, *_: baseline.append(sum(e.state[:4])))
    run(policy, trace, watch=capture)
    return frames, baseline


class Dashboard:
    def __init__(self, root):
        self.root = root
        root.title("Traffic Lab   /   Single intersection")
        root.configure(bg=BG)
        bar = ttk.Frame(root, padding=10)
        bar.pack(fill="x")

        def menu(values, initial, width, reset=True):
            box = ttk.Combobox(bar, values=values, state="readonly", width=width)
            box.set(initial)
            box.pack(side="left", padx=4)
            if reset:
                box.bind("<<ComboboxSelected>>", self.reset)
            return box

        self.name = menu(NAMES, "Q-wait", 13)
        self.scenario = menu(SCENARIOS, "Reversal", 13)
        ttk.Label(bar, text="Seed").pack(side="left")
        self.seed = menu(list(range(10000, 10020)), 10000, 7)
        self.speed = menu(["1x", "2x", "5x", "10x"], "2x", 5, False)
        self.play = ttk.Button(bar, text="Start", command=self.toggle)
        self.play.pack(side="left", padx=4)
        for title, fn in [("Step 1s", self.step), ("Reset", self.reset)]:
            ttk.Button(bar, text=title, command=fn).pack(side="left", padx=4)
        self.c = tk.Canvas(root, width=920, height=550, bg=BG, highlightthickness=0)
        self.c.pack()
        self.running = False
        self.reset()
        self.tick()

    def reset(self, event=None):
        self.frames, self.base = replay(self.name.get(), self.scenario.get(), int(self.seed.get()))
        self.queues = [sum(f[0]) for f in self.frames]
        self.index = self.part = 0
        self.pause()
        self.draw()

    def pause(self):
        self.running = False
        self.play.configure(text="Start")

    def toggle(self):
        if self.running:
            self.pause()
        else:
            if self.index == len(self.frames):
                self.reset()
            self.running = True
            self.play.configure(text="Pause")

    def step(self):
        self.pause()
        self.index = min(len(self.frames), self.index + 1)
        self.part = 0
        self.draw()

    def tick(self):
        if self.running:
            self.part += int(self.speed.get()[:-1])
            if self.part >= 40:
                self.part -= 40
                self.index += 1
                if self.index == len(self.frames):
                    self.part = 0
                    self.pause()
            self.draw()
        self.root.after(25, self.tick)

    def label(self, x, y, text, size=12, color=WHITE, anchor="w"):
        self.c.create_text(x, y, text=text, font=("Segoe UI", size, "bold"),
                           anchor=anchor, fill=color)

    def car(self, dx, dy, distance, color):
        x, y = 270+dx*distance-23*dy, 275+dy*distance+23*dx
        a, b = (10, 6) if dx else (6, 10)
        self.c.create_rectangle(x-a, y-b, x+a, y+b, fill=color, outline=BG)
        self.c.create_rectangle(x-a+3, y-b+3, x+a-3, y+b-3, fill="#294058", outline="")

    def draw(self):
        c = self.c
        c.delete("all")
        i = self.index
        f = self.part / 40
        prev = self.frames[i-1] if i else ((0,)*4, None, None, 0, 0, 0, 0)
        after, lights, arrivals, _, _, _, _, action, values, legal = self.frames[min(i, len(self.frames)-1)]
        c.create_rectangle(0, 0, 540, 550, fill="#123239", outline="")
        for x, y in [(18,18), (338,18), (18,343), (338,343)]:
            c.create_rectangle(x,y,x+184,y+189, fill="#193f46", outline="")
        c.create_rectangle(222,0,318,550,fill=ROAD,outline="")
        c.create_rectangle(0,227,540,323,fill=ROAD,outline="")
        for j,(dx,dy) in enumerate(DIRECTIONS):
            x,y = 270+dx*68,275+dy*68
            c.create_line(x,y,x+dx*210,y+dy*210,fill="#b5c3ce",dash=(9,8),width=2)
            c.create_line(x,y,x-44*dy,y+44*dx,fill=WHITE,width=3)
            ox,oy = x-65*dy,y+65*dx
            c.create_oval(ox-11,oy-11,ox+11,oy+11,fill=SIGNALS[lights[j]],outline=BG,width=3)
            count = prev[0][j]
            self.label(270+dx*162-110*dy,275+dy*162+110*dx,
                       f"{'NSEW'[j]}   {count}", 15, WHITE, "center")
            moving = i < len(self.frames) and count + arrivals[j] > after[j]
            for k in range(min(count, 8)):
                if k == 0 and moving:
                    self.car(dx,dy,82-330*f,GOLD)
                else:
                    self.car(dx,dy,82+24*(k-f*moving),MINT)
            if f:
                for k in range(count, min(8, count+arrivals[j])):
                    target = -248 if not k and moving else 82+24*(k-moving)
                    origin = 260+24*(k-count)
                    distance = origin+(target-origin)*f
                    if distance <= 258:
                        self.car(dx,dy,distance,WHITE)
        self.label(568,34,self.scenario.get().upper(),12,MINT)
        self.label(568,73,self.name.get(),22)
        self.label(891,74,f"{i} / 300 s",13,GOLD,"e")
        passed, wait, arrived, switches = prev[3:7]
        metrics = [("Waiting",sum(prev[0])), ("Passed",passed),
                   ("Wait / arrival",f"{wait/max(1,arrived):.1f}s"), ("Switches",switches)]
        for k,(key,value) in enumerate(metrics):
            x,y = 568+165*(k%2),123+77*(k//2)
            self.label(x,y,key,11,"#a1b6cd")
            self.label(x,y+30,value,18)
        label = ("KEEP", "SWITCH")[action] if i < len(self.frames) else "COMPLETE"
        self.label(568,277,"Decision   /   "+label,14,GOLD)
        if i == len(self.frames):
            self.label(568,307,"Start to replay the same traffic",10)
        elif len(legal) == 1:
            self.label(568,307,"Signal timing limits this decision",10)
        elif values is not None:
            self.label(568,307,f"Q    Keep {values[0]:.1f}    Switch {values[1]:.1f}",10)
        self.label(568,355,"Queue total",12,MINT)
        self.label(888,355,"Fixed reference",11,GOLD,"e")
        top = max(1,max(self.queues),max(self.base))
        for v in (0,top):
            y = 503-v*115/top
            c.create_line(595,y,895,y,fill=ROAD)
            self.label(586,y,v,9,WHITE,"e")
        for data,color in [(self.base,GOLD),(self.queues,MINT)]:
            points = [(595,503)]+[(596+k,503-v*115/top) for k,v in enumerate(data[:i])]
            if i:
                c.create_line(*points,fill=color,width=2)
        self.label(568,530,"0 s",9)
        self.label(895,530,"300 s",9,WHITE,"e")


if __name__ == "__main__":
    window = tk.Tk()
    Dashboard(window)
    window.mainloop()

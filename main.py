# """
# Author's Solution 1 implements the core Pomodoro with Tkinter. It uses after(1000, ...) for ticking, toggles between Focus/Break, tracks completed sessions, and exposes Start/Pause/Resume/Reset/Skip.
# Author's Solution 2 builds on that with long breaks after N sessions and an optional CSV logger (date, task, focus minutes). It also adds a task name field and a checkbox to enable logging.
# Comparison:
# Solution 1 is minimal and easy to follow for a first GUI timer.
# Solution 2 adds more real-world features (long break cadence, history), with a slightly larger but still approachable codebase.
# Choose the one that best matches your needs—and feel free to mix features from both.
# """
# ## Solution 1
# import tkinter as tk
# from datetime import datetime
#
# class PomodoroApp:
#
#     def __init__(self, root):
#         self.start = None
#         self.root = root
#         root.title("Timeboxed Task Tracker")
#
#         # State
#         self.running = False
#         self.paused = False
#         self.mode = "Focus"  # Focus or Break
#         self.remaining = 50 * 60
#         self.completed = 0
#         self.tick_id = None
#
#         # UI
#         self.focus_var = tk.StringVar(value="50")
#         self.break_var = tk.StringVar(value="10")
#         self.task_var = tk.StringVar(value="")
#
#         tk.Label(root, text="Focus (min)").grid(row=0, column=0, padx=5, pady=5)
#         tk.Entry(root, textvariable=self.focus_var, width=6).grid(row=0, column=1, padx=5)
#         tk.Label(root, text="Break (min)").grid(row=0, column=2, padx=5, pady=5)
#         tk.Entry(root, textvariable=self.break_var, width=6).grid(row=0, column=3, padx=5)
#         tk.Label(root, text="Task (optional)").grid(row=1, column=0, padx=5)
#         tk.Entry(root, textvariable=self.task_var, width=24).grid(row=1, column=1, columnspan=3, sticky="we", padx=5)
#
#         self.mode_lbl = tk.Label(root, text="Mode: Focus", font=("Arial", 12))
#         self.mode_lbl.grid(row=2, column=0, columnspan=4, pady=(8,0))
#
#         self.timer_lbl = tk.Label(root, text=self.fmt(self.remaining), font=("Arial", 28, "bold"))
#         self.timer_lbl.grid(row=3, column=0, columnspan=4, pady=8)
#
#         self.summary_lbl = tk.Label(root, text="Completed session: 0")
#         self.summary_lbl.grid(row=4, column=0, columnspan=4)
#
#         btns = tk.Frame(root)
#         btns.grid(row=5, column=0, columnspan=4, pady=8)
#         tk.Button(btns, text="Start", command=self.start).grid(row=0, column=0, padx=5)
#         tk.Button(btns, text="Pause", command=self.pause).grid(row=0, column=1, padx=5)
#         tk.Button(btns, text="Resume", command=self.resume).grid(row=0, column=2, padx=5)
#         tk.Button(btns, text="Reset", command=self.reset).grid(row=0, column=3, padx=5)
#         tk.Button(btns, text="Skip", command=self.skip).grid(row=0, column=4, padx=5)
#
#
#     def fmt(self, sec):
#         m, s = divmod(int(sec), 60)
#         return f"{m:02d}:{s:02d}"
#
#     def get_minutes(self, var, default):
#         try:
#             val = int(var.get())
#             return max(1, val)
#         except Exception:
#             return default
#
#     def start(self):
#         if self.running:
#             return
#         self.mode = "Focus"
#         self.remaining = self.get_minutes(self.focus_var, 50) * 60
#         self.running = True
#         self.paused = False
#         self.tick()
#
#     def pause(self):
#         if not self.running or self.paused:
#             return
#         self.paused = True
#         if self.tick_id:
#             self.root.after_cancel(self.tick_id)
#             self.tick_id = None
#
#     def resume(self):
#         if not self.running or not self.paused:
#             return
#         self.paused = False
#         self.tick()
#
#     def reset(self):
#         if self.tick_id:
#             self.root.after_cancel(self.tick_id)
#             self.tick_id = None
#         self.running = False
#         self.paused = False
#         self.mode = "Focus"
#         self.remaining = self.get_minutes(self.focus_var, 50) * 60
#
#     def skip(self):
#         # Switch modes immediately
#         if self.mode == "Focus":
#             self.completed += 1
#             self.mode = "Break"
#             self.remaining = self.get_minutes(self.break_var, 10) * 60
#         else:
#             self.mode = "Focus"
#             self.remaining = self.get_minutes(self.focus_var, 50) * 60
#         self.update_ui()
#         if self.running and not self.paused:
#             self.tick()
#
#     def tick(self):
#         self.update_ui()
#         if not self.running or self.paused:
#             return
#         if self.remaining <= 0:
#             # Beep/Notify
#             try:
#                 self.root.bel()
#             except Exception:
#                 pass
#             if self.mode == "Focus":
#                 self.completed += 1
#                 self.mode = "Break"
#                 self.remaining = self.get_minutes(self.break_var, 10) * 60
#             else:
#                 self.mode = "Focus"
#                 self.remaining = self.get_minutes(self.focus_var, 50) * 60
#             self.update_ui()
#         else:
#             self.remaining -= 1
#         self.tick_id = self.root.after(1000, self.tick)
#
#     def update_ui(self):
#         self.mode_lbl.config(text=f"Mode: {self.mode}")
#         self.timer_lbl.config(text=self.fmt(self.remaining))
#         self.summary_lbl.config(text=f"Completed sessions: {self.completed}")
#
#
#
# if __name__ == "__main__":
#     root = tk.Tk()
#     app = PomodoroApp(root)
#     root.mainloop()



## SOLUTION 2

#@title Author's Solution 2 (Long break + CSV logging) {"display-mode":"form"}
import tkinter as tk
from datetime import datetime, date
import csv

class PomodoroPro:
    def __init__(self, root):
        self.root = root
        root.title("Timeboxed Task Tracker Pro")

        # State
        self.running = False
        self.paused = False
        self.mode = "Focus"  # Focus / Break / LongBreak
        self.remaining = 0
        self.completed = 0
        self.sessions_until_long = 4
        self.long_break_min = 15
        self.tick_id = None
        self.session_start_dt = None

        # UI variables
        self.focus_var = tk.StringVar(value="25")
        self.break_var = tk.StringVar(value="5")
        self.long_var = tk.StringVar(value="15")
        self.nsessions_var = tk.StringVar(value="4")
        self.task_var = tk.StringVar(value="")
        self.log_var = tk.BooleanVar(value=False)

        # Layout
        row = 0
        tk.Label(root, text="Focus (min)").grid(row=row, column=0, padx=5, pady=3)
        tk.Entry(root, textvariable=self.focus_var, width=6).grid(row=row, column=1)
        tk.Label(root, text="Break (min)").grid(row=row, column=2, padx=5)
        tk.Entry(root, textvariable=self.break_var, width=6).grid(row=row, column=3)
        row += 1
        tk.Label(root, text="Long break (min)").grid(row=row, column=0, padx=5)
        tk.Entry(root, textvariable=self.long_var, width=6).grid(row=row, column=1)
        tk.Label(root, text="Sessions per long break").grid(row=row, column=2, padx=5)
        tk.Entry(root, textvariable=self.nsessions_var, width=6).grid(row=row, column=3)
        row += 1
        tk.Label(root, text="Task (optional)").grid(row=row, column=0, padx=5)
        tk.Entry(root, textvariable=self.task_var, width=28).grid(row=row, column=1, columnspan=3, sticky="we", padx=5)
        row += 1
        tk.Checkbutton(root, text="CSV logging", variable=self.log_var).grid(row=row, column=0, columnspan=4, sticky="w", padx=5)
        row += 1

        self.mode_lbl = tk.Label(root, text="Mode: Focus", font=("Arial", 12))
        self.mode_lbl.grid(row=row, column=0, columnspan=4, pady=(6,0))
        row += 1
        self.timer_lbl = tk.Label(root, text="00:00", font=("Arial", 28, "bold"))
        self.timer_lbl.grid(row=row, column=0, columnspan=4, pady=6)
        row += 1
        self.summary_lbl = tk.Label(root, text="Completed sessions: 0")
        self.summary_lbl.grid(row=row, column=0, columnspan=4)
        row += 1

        btns = tk.Frame(root)
        btns.grid(row=row, column=0, columnspan=4, pady=8)
        tk.Button(btns, text="Start", command=self.start).grid(row=0, column=0, padx=5)
        tk.Button(btns, text="Pause", command=self.pause).grid(row=0, column=1, padx=5)
        tk.Button(btns, text="Resume", command=self.resume).grid(row=0, column=2, padx=5)
        tk.Button(btns, text="Reset", command=self.reset).grid(row=0, column=3, padx=5)
        tk.Button(btns, text="Skip", command=self.skip).grid(row=0, column=4, padx=5)

    def fmt(self, sec):
        m, s = divmod(int(sec), 60)
        return f"{m:02d}:{s:02d}"

    def get_int(self, var, default):
        try:
            return max(1, int(var.get()))
        except Exception:
            return default

    def start(self):
        if self.running:
            return
        self.running = True
        self.paused = False
        self.mode = "Focus"
        self.remaining = self.get_int(self.focus_var, 25) * 60
        self.session_start_dt = datetime.now()
        self.tick()

    def pause(self):
        if not self.running or self.paused:
            return
        self.paused = True
        if self.tick_id:
            self.root.after_cancel(self.tick_id)
            self.tick_id = None

    def resume(self):
        if not self.running or not self.paused:
            return
        self.paused = False
        self.tick()

    def reset(self):
        if self.tick_id:
            self.root.after_cancel(self.tick_id)
            self.tick_id = None
        self.running = False
        self.paused = False
        self.mode = "Focus"
        self.remaining = self.get_int(self.focus_var, 25) * 60
        self.update_ui()

    def skip(self):
        if self.mode == "Focus":
            self.completed += 1
            self.switch_after_focus()
        elif self.mode in ("Break", "LongBreak"):
            self.mode = "Focus"
            self.remaining = self.get_int(self.focus_var, 25) * 60
        self.update_ui()
        if self.running and not self.paused:
            self.tick()

    def switch_after_focus(self):
        # Decide between short or long break
        try:
            need = self.get_int(self.nsessions_var, 4)
        except Exception:
            need = 4
        self.sessions_until_long -= 1
        if self.sessions_until_long <= 0:
            self.mode = "LongBreak"
            self.remaining = self.get_int(self.long_var, 15) * 60
            self.sessions_until_long = need
        else:
            self.mode = "Break"
            self.remaining = self.get_int(self.break_var, 5) * 60

    def tick(self):
        self.update_ui()
        if not self.running or self.paused:
            return
        if self.remaining <= 0:
            try:
                self.root.bell()
            except Exception:
                pass
            if self.mode == "Focus":
                self.completed += 1
                # Optional CSV logging after each completed focus
                if self.log_var.get():
                    self.log_focus_session()
                self.switch_after_focus()
            else:
                # break finished -> back to focus
                self.mode = "Focus"
                self.remaining = self.get_int(self.focus_var, 25) * 60
        else:
            self.remaining -= 1
        self.tick_id = self.root.after(1000, self.tick)

    def log_focus_session(self):
        task = self.task_var.get().strip() or "(untitled)"
        focus_min = self.get_int(self.focus_var, 25)
        with open("pomodoro_sessions.csv", "a", newline="") as f:
            w = csv.writer(f)
            w.writerow([date.today().isoformat(), task, focus_min])

    def update_ui(self):
        self.mode_lbl.config(text=f"Mode: {self.mode}")
        self.timer_lbl.config(text=self.fmt(self.remaining))
        self.summary_lbl.config(text=f"Completed sessions: {self.completed}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PomodoroPro(root)
    root.mainloop()

# ============================================================
# SMART CPU SCHEDULING SIMULATOR 
# ============================================================

import tkinter as tk
from tkinter import ttk, messagebox
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import copy

BG        = "#0F1624"
CARD      = "#1A2338"
ACCENT    = "#00D4FF"
SUCCESS   = "#10B981"
WARNING   = "#F59E0B"
DANGER    = "#EF4444"
PURPLE    = "#7C3AED"
TEXT      = "#F1F5F9"
SUBTEXT   = "#94A3B8"
BORDER    = "#2D3F5C"
TABLE_HDR = "#1E3A5F"
TABLE_R1  = "#1A2338"
TABLE_R2  = "#16202E"

ALGO_COLORS = {"FCFS": "#00D4FF","SJF": "#10B981","Priority": "#F59E0B","Round Robin": "#7C3AED"}
ALGO_BG     = {"FCFS": "#0E3A4A","SJF": "#0A3328","Priority": "#3D2E0A","Round Robin": "#2D1B5E"}

# ── Algorithms ───────────────────────────────────────────────

def fcfs(processes):
    procs = copy.deepcopy(processes)
    procs.sort(key=lambda x: x["arrival"])
    time, result, gantt = 0, [], []
    for p in procs:
        if time < p["arrival"]: time = p["arrival"]
        s = time; c = s + p["burst"]
        gantt.append((p["pid"], s, c))
        result.append({"pid":p["pid"],"arrival":p["arrival"],"burst":p["burst"],
                        "priority":p["priority"],"waiting":s-p["arrival"],
                        "turnaround":c-p["arrival"],"completion":c})
        time = c
    return result, gantt

def sjf(processes):
    procs = copy.deepcopy(processes)
    time, done, rem, gantt = 0, [], procs[:], []
    while rem:
        ready = [p for p in rem if p["arrival"] <= time]
        if not ready: time += 1; continue
        p = min(ready, key=lambda x: x["burst"])
        s = time; c = s + p["burst"]
        gantt.append((p["pid"], s, c))
        done.append({"pid":p["pid"],"arrival":p["arrival"],"burst":p["burst"],
                     "priority":p["priority"],"waiting":s-p["arrival"],
                     "turnaround":c-p["arrival"],"completion":c})
        time = c; rem.remove(p)
    return done, gantt

def priority_scheduling(processes):
    procs = copy.deepcopy(processes)
    time, done, rem, gantt = 0, [], procs[:], []
    while rem:
        ready = [p for p in rem if p["arrival"] <= time]
        if not ready: time += 1; continue
        p = min(ready, key=lambda x: x["priority"])
        s = time; c = s + p["burst"]
        gantt.append((p["pid"], s, c))
        done.append({"pid":p["pid"],"arrival":p["arrival"],"burst":p["burst"],
                     "priority":p["priority"],"waiting":s-p["arrival"],
                     "turnaround":c-p["arrival"],"completion":c})
        time = c; rem.remove(p)
    return done, gantt

def round_robin(processes, quantum):
    procs = copy.deepcopy(processes)
    for p in procs: p["rem"] = p["burst"]
    procs.sort(key=lambda x: x["arrival"])
    queue, time, result, gantt, rem = [], 0, [], [], procs[:]
    while rem or queue:
        for p in [x for x in rem if x["arrival"] <= time]:
            queue.append(p); rem.remove(p)
        if not queue: time += 1; continue
        cur = queue.pop(0)
        ex = min(cur["rem"], quantum)
        s = time; time += ex; cur["rem"] -= ex
        gantt.append((cur["pid"], s, time))
        for p in [x for x in rem if x["arrival"] <= time]:
            queue.append(p); rem.remove(p)
        if cur["rem"] > 0:
            queue.append(cur)
        else:
            c = time
            result.append({"pid":cur["pid"],"arrival":cur["arrival"],"burst":cur["burst"],
                           "priority":cur["priority"],"waiting":c-cur["arrival"]-cur["burst"],
                           "turnaround":c-cur["arrival"],"completion":c})
    return result, gantt

def recommend(processes, quantum):
    scores = {}
    for name, fn in [("FCFS", fcfs), ("SJF", sjf), ("Priority", priority_scheduling)]:
        try:
            r, _ = fn(processes)
            scores[name] = sum(p["waiting"] for p in r) / len(r)
        except: pass
    try:
        r, _ = round_robin(processes, quantum)
        scores["Round Robin"] = sum(p["waiting"] for p in r) / len(r)
    except: pass
    best = min(scores, key=scores.get) if scores else "N/A"
    return best, scores

def draw_gantt(gantt, algo):
    palette = ["#00D4FF","#10B981","#F59E0B","#7C3AED","#EF4444","#EC4899","#06B6D4","#84CC16"]
    pid_color, idx = {}, 0
    for (pid,_,__) in gantt:
        if pid not in pid_color:
            pid_color[pid] = palette[idx % len(palette)]; idx += 1
    fig, ax = plt.subplots(figsize=(14, 3.5))
    fig.patch.set_facecolor("#0F1624"); ax.set_facecolor("#1A2338")
    for (pid, s, e) in gantt:
        ax.barh(0, e-s, left=s, height=0.5, color=pid_color[pid], edgecolor="#0F1624", linewidth=1.5)
        ax.text((s+e)/2, 0, str(pid), ha="center", va="center", fontsize=9, fontweight="bold", color="white")
    all_t = sorted(set([s for _,s,_ in gantt]+[e for _,_,e in gantt]))
    ax.set_xticks(all_t); ax.tick_params(colors="white")
    ax.set_yticks([]); ax.set_xlabel("Time", color="white")
    ax.set_title(f"Gantt Chart — {algo}", color="#00D4FF", fontsize=13, fontweight="bold")
    for sp in ax.spines.values(): sp.set_edgecolor("#2D3F5C")
    patches = [mpatches.Patch(color=c, label=str(p)) for p,c in pid_color.items()]
    ax.legend(handles=patches, loc="upper right", fontsize=8, facecolor="#1A2338",
              edgecolor="#2D3F5C", labelcolor="white")
    plt.tight_layout(); plt.show()

# ── Widgets ─────────────────────────────────────────────────

def mk_entry(parent, width=14):
    return tk.Entry(parent, width=width, font=("Courier New", 11),
                    bg="#0E1A2D", fg=TEXT, insertbackground=ACCENT,
                    relief="flat", bd=0, highlightthickness=2,
                    highlightcolor=ACCENT, highlightbackground=BORDER)

def mk_btn(parent, text, cmd, fg=ACCENT, bg="#0E3A4A", width=16):
    b = tk.Button(parent, text=text, command=cmd,
                  font=("Courier New", 10, "bold"), fg=fg, bg=bg,
                  activeforeground="white", activebackground=fg,
                  relief="flat", bd=0, cursor="hand2", width=width, pady=8)
    b.bind("<Enter>", lambda e: b.config(bg=fg, fg="white"))
    b.bind("<Leave>", lambda e: b.config(bg=bg, fg=fg))
    return b

# ── App ─────────────────────────────────────────────────────

class SchedulerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart CPU Scheduling Simulator")
        self.root.geometry("1300x840")
        self.root.configure(bg=BG)
        self.root.resizable(True, True)
        self.processes, self.gantt_data = [], []
        self.algo_var = tk.StringVar(value="FCFS")
        self._build()

    def _build(self):
        r = self.root
        # Title
        tf = tk.Frame(r, bg=CARD, pady=20)
        tf.pack(fill="x")
        tk.Label(tf, text="⚙  SMART CPU SCHEDULING SIMULATOR",
                 font=("Courier New", 22, "bold"), fg=ACCENT, bg=CARD).pack()
        tk.Label(tf, text="Operating Systems Project  |  Simulate, Compare & Visualize Scheduling Algorithms",
                 font=("Courier New", 10), fg=SUBTEXT, bg=CARD).pack(pady=(4,0))
        tk.Frame(tf, bg=ACCENT, height=3).pack(fill="x", pady=(12,0))

        body = tk.Frame(r, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=12)

        left = tk.Frame(body, bg=BG, width=400)
        left.pack(side="left", fill="y", padx=(0,14))
        left.pack_propagate(False)

        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        self._left(left)
        self._right(right)

    def _section(self, parent, title, color):
        f = tk.Frame(parent, bg=CARD)
        f.pack(fill="x", pady=(0,12))
        tk.Label(f, text=title, font=("Courier New", 11, "bold"),
                 fg=color, bg=CARD, pady=10).pack(anchor="w", padx=14)
        tk.Frame(f, bg=color, height=2).pack(fill="x", padx=14)
        return f

    def _left(self, p):
        # ── 1. Algorithm ──────────────────────
        s1 = self._section(p, "①  SELECT ALGORITHM", ACCENT)
        algos = [("FCFS","First Come First Serve"),("SJF","Shortest Job First"),
                 ("Priority","Priority Scheduling"),("Round Robin","Round Robin (needs Quantum)")]
        for key, label in algos:
            c = ALGO_COLORS[key]; bg = ALGO_BG[key]
            row = tk.Frame(s1, bg=bg, cursor="hand2")
            row.pack(fill="x", padx=12, pady=4)
            rb = tk.Radiobutton(row, variable=self.algo_var, value=key,
                                bg=bg, activebackground=c, selectcolor=c,
                                bd=0, relief="flat", cursor="hand2")
            rb.pack(side="left", padx=(8,4), pady=8)
            info = tk.Frame(row, bg=bg)
            info.pack(side="left", fill="x", expand=True, padx=4, pady=6)
            tk.Label(info, text=key, font=("Courier New", 11, "bold"),
                     fg=c, bg=bg).pack(anchor="w")
            tk.Label(info, text=label, font=("Courier New", 9),
                     fg=SUBTEXT, bg=bg).pack(anchor="w")
            # clicking the row selects the radio
            for w in (row, info): w.bind("<Button-1>", lambda e, k=key: self.algo_var.set(k))

        qrow = tk.Frame(s1, bg=CARD)
        qrow.pack(fill="x", padx=14, pady=(8,12))
        tk.Label(qrow, text="Time Quantum:", font=("Courier New", 10),
                 fg=SUBTEXT, bg=CARD).pack(side="left")
        self.q_entry = mk_entry(qrow, width=6)
        self.q_entry.insert(0, "2")
        self.q_entry.pack(side="left", padx=8)

        # ── 2. Add Process ────────────────────
        s2 = self._section(p, "②  ADD PROCESS", SUCCESS)
        grid = tk.Frame(s2, bg=CARD)
        grid.pack(fill="x", padx=14, pady=10)
        fields = [("Process ID","pid"),("Arrival Time","arrival"),
                  ("Burst Time","burst"),("Priority","priority")]
        self.entries = {}
        for i, (lbl, key) in enumerate(fields):
            c = i % 2 * 2; rn = i // 2 * 2
            tk.Label(grid, text=lbl, font=("Courier New", 9), fg=SUBTEXT, bg=CARD
                     ).grid(row=rn, column=c, sticky="w", pady=(6,0), padx=4)
            e = mk_entry(grid, width=14)
            e.grid(row=rn+1, column=c, sticky="ew", padx=4, pady=(2,4))
            self.entries[key] = e

        br = tk.Frame(s2, bg=CARD)
        br.pack(fill="x", padx=14, pady=(0,12))
        mk_btn(br, "＋  Add Process", self.add_process, SUCCESS, "#0A3328", 17).pack(side="left", padx=(0,6))
        mk_btn(br, "✕  Clear All",   self.clear_all,   DANGER,  "#3D1010", 12).pack(side="left")

        # ── 3. Run ────────────────────────────
        s3 = self._section(p, "③  RUN & VISUALIZE", WARNING)
        rr = tk.Frame(s3, bg=CARD)
        rr.pack(fill="x", padx=14, pady=12)
        mk_btn(rr, "▶  Run Algorithm", self.run_selected, WARNING, "#3D2E0A", 17).pack(side="left", padx=(0,6))
        mk_btn(rr, "📊 Gantt",         self.show_chart,  ACCENT,  "#0E3A4A", 10).pack(side="left", padx=(0,6))
        mk_btn(rr, "🤖 Smart Pick",    self.smart_rec,   DANGER,  "#3D1010", 12).pack(side="left")

    def _right(self, p):
        # style
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("T.Treeview", background=TABLE_R1, foreground=TEXT,
                        fieldbackground=TABLE_R1, rowheight=28,
                        font=("Courier New", 10))
        style.configure("T.Treeview.Heading", background=TABLE_HDR, foreground=ACCENT,
                        font=("Courier New", 10, "bold"), relief="flat")
        style.map("T.Treeview", background=[("selected", PURPLE)], foreground=[("selected","white")])

        # Added processes
        s1 = tk.Frame(p, bg=CARD)
        s1.pack(fill="x", pady=(0,10))
        tk.Label(s1, text="ADDED PROCESSES", font=("Courier New", 10, "bold"),
                 fg=ACCENT, bg=CARD, pady=8).pack(anchor="w", padx=14)
        tk.Frame(s1, bg=ACCENT, height=2).pack(fill="x", padx=14)
        self.proc_list = ttk.Treeview(s1, columns=("PID","Arrival","Burst","Priority"),
                                      show="headings", height=4, style="T.Treeview")
        for col, w in [("PID",90),("Arrival",130),("Burst",130),("Priority",130)]:
            self.proc_list.heading(col, text=col)
            self.proc_list.column(col, width=w, anchor="center")
        self.proc_list.pack(fill="x", padx=14, pady=(8,12))

        # Result
        s2 = tk.Frame(p, bg=CARD)
        s2.pack(fill="both", expand=True, pady=(0,10))
        hdr = tk.Frame(s2, bg=CARD)
        hdr.pack(fill="x", padx=14, pady=(8,0))
        tk.Label(hdr, text="SCHEDULING RESULT", font=("Courier New",10,"bold"),
                 fg=WARNING, bg=CARD).pack(side="left")
        self.badge = tk.Label(hdr, text="", font=("Courier New",9,"bold"),
                              fg=BG, bg=WARNING, padx=10, pady=2)
        self.badge.pack(side="left", padx=10)
        tk.Frame(s2, bg=WARNING, height=2).pack(fill="x", padx=14)

        cols = ("PID","Arrival","Burst","Priority","Waiting","Turnaround","Completion")
        self.tree = ttk.Treeview(s2, columns=cols, show="headings",
                                 height=9, style="T.Treeview")
        for col in cols:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=14, pady=(8,8))

        # Stats bar
        sb = tk.Frame(p, bg=CARD, pady=14)
        sb.pack(fill="x")
        self.wt_lbl  = tk.Label(sb, text="Avg Waiting Time: —",
                                font=("Courier New",11,"bold"), fg=ACCENT, bg=CARD)
        self.wt_lbl.pack(side="left", padx=20)
        tk.Frame(sb, bg=BORDER, width=2, height=28).pack(side="left")
        self.tat_lbl = tk.Label(sb, text="Avg Turnaround Time: —",
                                font=("Courier New",11,"bold"), fg=SUCCESS, bg=CARD)
        self.tat_lbl.pack(side="left", padx=20)
        tk.Frame(sb, bg=BORDER, width=2, height=28).pack(side="left")
        self.rec_lbl = tk.Label(sb, text="🤖 Best Algorithm: —",
                                font=("Courier New",11,"bold"), fg=DANGER, bg=CARD)
        self.rec_lbl.pack(side="left", padx=20)

    # ── Actions ─────────────────────────────────────────────

    def add_process(self):
        try:
            pid = self.entries["pid"].get().strip()
            if not pid:
                messagebox.showerror("Invalid Input", "Process ID cannot be empty."); return

            # Allow blank Arrival → default 0
            at_raw = self.entries["arrival"].get().strip()
            at = int(at_raw) if at_raw else 0

            # Burst is required
            bt_raw = self.entries["burst"].get().strip()
            if not bt_raw:
                messagebox.showerror("Invalid Input", "Burst Time cannot be empty."); return
            bt = int(bt_raw)

            # Allow blank Priority → default 0
            pr_raw = self.entries["priority"].get().strip()
            pr = int(pr_raw) if pr_raw else 0

            if bt <= 0:
                messagebox.showerror("Invalid Input", "Burst Time must be > 0."); return
            if at < 0:
                messagebox.showerror("Invalid Input", "Arrival Time must be >= 0."); return
            if any(p["pid"] == pid for p in self.processes):
                messagebox.showerror("Duplicate PID", f"'{pid}' already exists."); return

            self.processes.append({"pid": pid, "arrival": at, "burst": bt, "priority": pr})
            self.proc_list.insert("", "end", values=(pid, at, bt, pr))
            for k in self.entries:
                self.entries[k].delete(0, tk.END)

        except ValueError:
            messagebox.showerror("Invalid Input", "Arrival, Burst, and Priority must be whole numbers.")

    def clear_all(self):
        self.processes.clear(); self.gantt_data.clear()
        for w in (self.proc_list, self.tree):
            for i in w.get_children(): w.delete(i)
        self.wt_lbl.config(text="Avg Waiting Time: —")
        self.tat_lbl.config(text="Avg Turnaround Time: —")
        self.rec_lbl.config(text="🤖 Best Algorithm: —")
        self.badge.config(text="")

    def _no_procs(self):
        if not self.processes:
            messagebox.showerror("No Processes","Add at least one process first."); return True
        return False

    def display(self, result, gantt, name):
        self.gantt_data = gantt
        for i in self.tree.get_children(): self.tree.delete(i)
        tw = tt = 0
        for i,r in enumerate(result):
            self.tree.insert("","end", values=(r["pid"],r["arrival"],r["burst"],r["priority"],
                                               r["waiting"],r["turnaround"],r["completion"]),
                             tags=("e" if i%2==0 else "o",))
            tw += r["waiting"]; tt += r["turnaround"]
        self.tree.tag_configure("e", background=TABLE_R1)
        self.tree.tag_configure("o", background=TABLE_R2)
        n = len(result)
        self.wt_lbl.config(text=f"Avg Waiting Time: {tw/n:.2f}")
        self.tat_lbl.config(text=f"Avg Turnaround Time: {tt/n:.2f}")
        color = ALGO_COLORS.get(name, WARNING)
        self.badge.config(text=f"  {name}  ", bg=color, fg=BG)

    def run_selected(self):
        if self._no_procs(): return
        algo = self.algo_var.get()
        try:
            if algo == "FCFS":
                self.display(*fcfs(self.processes), "FCFS")
            elif algo == "SJF":
                self.display(*sjf(self.processes), "SJF")
            elif algo == "Priority":
                self.display(*priority_scheduling(self.processes), "Priority")
            elif algo == "Round Robin":
                q = int(self.q_entry.get())
                if q <= 0: raise ValueError
                self.display(*round_robin(self.processes, q), "Round Robin")
        except ValueError:
            messagebox.showerror("Error","Enter a valid Time Quantum (positive integer).")

    def show_chart(self):
        if not self.gantt_data:
            messagebox.showerror("No Data","Run an algorithm first."); return
        draw_gantt(self.gantt_data, self.algo_var.get())

    def smart_rec(self):
        if self._no_procs(): return
        try: q = int(self.q_entry.get())
        except: q = 2
        best, scores = recommend(self.processes, q)
        self.rec_lbl.config(text=f"🤖 Best Algorithm: {best}")
        detail = "\n".join(f"  {k:<14}  Avg WT = {v:.2f}" for k,v in sorted(scores.items(), key=lambda x:x[1]))
        messagebox.showinfo("🤖 Smart Recommendation",
                            f"Best Algorithm: {best}\n\nRanked by Avg Waiting Time:\n\n{detail}")

if __name__ == "__main__":
    root = tk.Tk()
    SchedulerApp(root)
    root.mainloop()
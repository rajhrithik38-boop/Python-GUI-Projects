import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime

# ─── Data ────────────────────────────────────────────────────────────────────
QUESTIONS = [
    {"q": "What does HTML stand for?", "opts": ["Hyper Text Markup Language", "High Tech Modern Language", "Hyper Transfer Markup Language", "Home Tool Markup Language"], "ans": 0, "cat": "Web"},
    {"q": "Which planet is known as the Red Planet?", "opts": ["Venus", "Mars", "Jupiter", "Saturn"], "ans": 1, "cat": "Science"},
    {"q": "What is the largest ocean on Earth?", "opts": ["Atlantic", "Indian", "Arctic", "Pacific"], "ans": 3, "cat": "Geography"},
    {"q": "Who painted the Mona Lisa?", "opts": ["Michelangelo", "Leonardo da Vinci", "Raphael", "Donatello"], "ans": 1, "cat": "Art"},
    {"q": "What is the chemical symbol for gold?", "opts": ["Go", "Gd", "Au", "Ag"], "ans": 2, "cat": "Science"},
    {"q": "Which language has the most native speakers?", "opts": ["English", "Spanish", "Hindi", "Mandarin Chinese"], "ans": 3, "cat": "Language"},
    {"q": "What year did the Titanic sink?", "opts": ["1905", "1912", "1920", "1898"], "ans": 1, "cat": "History"},
    {"q": "What is the smallest prime number?", "opts": ["0", "1", "2", "3"], "ans": 2, "cat": "Math"},
    {"q": "Which country hosted the 2016 Summer Olympics?", "opts": ["China", "UK", "Brazil", "Japan"], "ans": 2, "cat": "Sports"},
    {"q": "What is the powerhouse of the cell?", "opts": ["Nucleus", "Ribosome", "Mitochondria", "Golgi apparatus"], "ans": 2, "cat": "Science"},
    {"q": "Who wrote 'Romeo and Juliet'?", "opts": ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"], "ans": 1, "cat": "Literature"},
    {"q": "What is the capital of Australia?", "opts": ["Sydney", "Melbourne", "Canberra", "Perth"], "ans": 2, "cat": "Geography"},
    {"q": "How many bones are in the adult human body?", "opts": ["186", "206", "216", "256"], "ans": 1, "cat": "Science"},
    {"q": "Which element has the atomic number 1?", "opts": ["Helium", "Oxygen", "Carbon", "Hydrogen"], "ans": 3, "cat": "Science"},
    {"q": "What is the longest river in the world?", "opts": ["Amazon", "Nile", "Yangtze", "Mississippi"], "ans": 1, "cat": "Geography"},
    {"q": "In which year did World War II end?", "opts": ["1943", "1944", "1945", "1946"], "ans": 2, "cat": "History"},
    {"q": "What does CSS stand for?", "opts": ["Creative Style Sheets", "Cascading Style Sheets", "Computer Style Sheets", "Colorful Style Sheets"], "ans": 1, "cat": "Web"},
    {"q": "Which gas do plants absorb from the atmosphere?", "opts": ["Oxygen", "Nitrogen", "Carbon Dioxide", "Hydrogen"], "ans": 2, "cat": "Science"},
    {"q": "Who developed the theory of relativity?", "opts": ["Isaac Newton", "Albert Einstein", "Galileo Galilei", "Nikola Tesla"], "ans": 1, "cat": "Science"},
    {"q": "What is the square root of 144?", "opts": ["10", "11", "12", "14"], "ans": 2, "cat": "Math"},
    {"q": "Which continent is the Sahara Desert in?", "opts": ["Asia", "Africa", "South America", "Australia"], "ans": 1, "cat": "Geography"},
    {"q": "What programming language is the 'language of the web'?", "opts": ["Python", "Java", "JavaScript", "C++"], "ans": 2, "cat": "Web"},
    {"q": "How many planets are in our solar system?", "opts": ["7", "8", "9", "10"], "ans": 1, "cat": "Science"},
    {"q": "Who was the first person to walk on the Moon?", "opts": ["Buzz Aldrin", "Yuri Gagarin", "Neil Armstrong", "Michael Collins"], "ans": 2, "cat": "History"},
    {"q": "What is the hardest natural substance on Earth?", "opts": ["Gold", "Iron", "Diamond", "Platinum"], "ans": 2, "cat": "Science"},
    {"q": "Which organ pumps blood throughout the body?", "opts": ["Brain", "Liver", "Lungs", "Heart"], "ans": 3, "cat": "Science"},
    {"q": "What is the capital of Japan?", "opts": ["Osaka", "Kyoto", "Tokyo", "Hiroshima"], "ans": 2, "cat": "Geography"},
    {"q": "What does 'URL' stand for?", "opts": ["Uniform Resource Locator", "Universal Reference Link", "Unified Resource Language", "Universal Resource Locator"], "ans": 0, "cat": "Web"},
    {"q": "Which scientist discovered gravity?", "opts": ["Albert Einstein", "Isaac Newton", "Galileo Galilei", "Stephen Hawking"], "ans": 1, "cat": "Science"},
    {"q": "What is the boiling point of water in Celsius?", "opts": ["90°C", "95°C", "100°C", "110°C"], "ans": 2, "cat": "Science"},
]

DATA_FILE = os.path.join(os.path.expanduser("~"), ".quizmaster_data.json")

# ─── Theme colors ────────────────────────────────────────────────────────────
THEMES = {
    "light": {
        "bg": "#F5F5F7", "card": "#FFFFFF", "fg": "#1D1D1F", "fg2": "#86868B",
        "primary": "#0A84FF", "primary_fg": "#FFFFFF", "accent": "#FF9F0A",
        "success": "#30D158", "error": "#FF453A", "border": "#D2D2D7",
        "secondary": "#E8E8ED", "hover": "#D1D1D6",
    },
    "dark": {
        "bg": "#1C1C1E", "card": "#2C2C2E", "fg": "#F5F5F7", "fg2": "#98989D",
        "primary": "#0A84FF", "primary_fg": "#FFFFFF", "accent": "#FF9F0A",
        "success": "#30D158", "error": "#FF453A", "border": "#3A3A3C",
        "secondary": "#3A3A3C", "hover": "#48484A",
    },
}


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return []


def save_data(entries):
    with open(DATA_FILE, "w") as f:
        json.dump(entries, f)


# ─── App ─────────────────────────────────────────────────────────────────────
class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("QuizMaster")
        self.geometry("520x680")
        self.minsize(480, 600)
        self.resizable(True, True)

        self.theme_name = "dark"
        self.t = THEMES[self.theme_name]
        self.leaderboard = load_data()
        self.player_name = ""
        self.current_q = 0
        self.score = 0
        self.start_time = 0
        self.timer_id = None
        self.elapsed = 0
        self.selected = None
        self.option_btns = []

        self.configure(bg=self.t["bg"])
        self.show_home()

    def apply_theme(self):
        self.t = THEMES[self.theme_name]
        self.configure(bg=self.t["bg"])

    def clear(self):
        if self.timer_id:
            self.after_cancel(self.timer_id)
            self.timer_id = None
        for w in self.winfo_children():
            w.destroy()

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.apply_theme()
        self.show_home()

    # ── Header with theme toggle ──────────────────────────────────────────
    def make_header(self, parent):
        hdr = tk.Frame(parent, bg=self.t["bg"])
        hdr.pack(fill="x", padx=24, pady=(16, 0))
        icon = "☀️" if self.theme_name == "dark" else "🌙"
        btn = tk.Button(hdr, text=icon, font=("Segoe UI Emoji", 14), bg=self.t["secondary"],
                        fg=self.t["fg"], bd=0, padx=8, pady=2, cursor="hand2",
                        activebackground=self.t["hover"], command=self.toggle_theme)
        btn.pack(side="right")

    # ── HOME ──────────────────────────────────────────────────────────────
    def show_home(self):
        self.clear()
        self.make_header(self)

        center = tk.Frame(self, bg=self.t["bg"])
        center.pack(expand=True, fill="both")

        # Logo
        tk.Label(center, text="🧠", font=("Segoe UI Emoji", 52), bg=self.t["bg"]).pack(pady=(20, 4))
        tk.Label(center, text="QuizMaster", font=("Helvetica", 28, "bold"),
                 fg=self.t["fg"], bg=self.t["bg"]).pack()
        tk.Label(center, text="Test your knowledge · 30 questions",
                 font=("Helvetica", 12), fg=self.t["fg2"], bg=self.t["bg"]).pack(pady=(2, 20))

        # Name entry
        frm = tk.Frame(center, bg=self.t["bg"])
        frm.pack(pady=(0, 8))
        tk.Label(frm, text="Your Name", font=("Helvetica", 10, "bold"),
                 fg=self.t["fg"], bg=self.t["bg"]).pack(anchor="w", padx=4)
        self.name_entry = tk.Entry(frm, font=("Helvetica", 13), width=28,
                                   bg=self.t["card"], fg=self.t["fg"],
                                   insertbackground=self.t["fg"],
                                   bd=0, highlightthickness=2,
                                   highlightcolor=self.t["primary"],
                                   highlightbackground=self.t["border"])
        self.name_entry.pack(ipady=8, pady=4)
        self.name_entry.bind("<Return>", lambda e: self.start_quiz())

        # Start button
        start_btn = tk.Button(center, text="▶  Start Quiz", font=("Helvetica", 13, "bold"),
                              bg=self.t["primary"], fg=self.t["primary_fg"],
                              activebackground=self.t["primary"], activeforeground=self.t["primary_fg"],
                              bd=0, padx=30, pady=10, cursor="hand2", command=self.start_quiz)
        start_btn.pack(pady=8)
        self._round_btn(start_btn)

        # Bottom buttons
        row = tk.Frame(center, bg=self.t["bg"])
        row.pack(pady=10)
        for txt, cmd in [("🏆 Leaderboard", self.show_leaderboard), ("📜 History", self.show_history)]:
            b = tk.Button(row, text=txt, font=("Helvetica", 11), bg=self.t["card"],
                          fg=self.t["fg"], bd=0, padx=16, pady=8, cursor="hand2",
                          activebackground=self.t["hover"], command=cmd,
                          highlightthickness=1, highlightbackground=self.t["border"])
            b.pack(side="left", padx=6)

    def _round_btn(self, btn):
        btn.configure(relief="flat", overrelief="flat")

    def start_quiz(self):
        name = self.name_entry.get().strip()
        if not name:
            messagebox.showwarning("Name Required", "Please enter your name to start.")
            return
        self.player_name = name
        self.current_q = 0
        self.score = 0
        self.elapsed = 0
        self.start_time = datetime.now()
        self.show_question()

    # ── QUIZ ──────────────────────────────────────────────────────────────
    def show_question(self):
        self.clear()
        self.selected = None
        q = QUESTIONS[self.current_q]
        t = self.t

        main = tk.Frame(self, bg=t["bg"])
        main.pack(expand=True, fill="both", padx=24, pady=16)

        # Top bar
        top = tk.Frame(main, bg=t["bg"])
        top.pack(fill="x")
        tk.Label(top, text=self.player_name, font=("Helvetica", 11, "bold"),
                 fg=t["fg"], bg=t["bg"]).pack(side="left")

        right = tk.Frame(top, bg=t["bg"])
        right.pack(side="right")
        tk.Label(right, text=f"Score: {self.score}/{len(QUESTIONS)}", font=("Helvetica", 11, "bold"),
                 fg=t["accent"], bg=t["bg"]).pack(side="left", padx=(0, 12))
        self.timer_label = tk.Label(right, text="00:00", font=("Courier", 11),
                                    fg=t["fg2"], bg=t["bg"])
        self.timer_label.pack(side="left")
        self._tick()

        # Progress bar
        prog_frame = tk.Frame(main, bg=t["secondary"], height=6)
        prog_frame.pack(fill="x", pady=(10, 4))
        prog_frame.pack_propagate(False)
        pct = self.current_q / len(QUESTIONS)
        bar = tk.Frame(prog_frame, bg=t["primary"], width=int(pct * 472))
        bar.place(x=0, y=0, relheight=1)

        info_row = tk.Frame(main, bg=t["bg"])
        info_row.pack(fill="x", pady=(0, 10))
        tk.Label(info_row, text=f"Question {self.current_q + 1} of {len(QUESTIONS)}",
                 font=("Helvetica", 10), fg=t["fg2"], bg=t["bg"]).pack(side="left")
        tk.Label(info_row, text=q["cat"], font=("Helvetica", 9, "bold"),
                 fg=t["primary"], bg=t["secondary"], padx=8, pady=2).pack(side="right")

        # Question card
        qcard = tk.Frame(main, bg=t["card"], highlightthickness=1, highlightbackground=t["border"])
        qcard.pack(fill="x", pady=(0, 14), ipady=14)
        tk.Label(qcard, text=q["q"], font=("Helvetica", 14, "bold"), fg=t["fg"],
                 bg=t["card"], wraplength=430, justify="left").pack(padx=16, pady=10)

        # Options
        labels = ["A", "B", "C", "D"]
        self.option_btns = []
        for i, opt in enumerate(q["opts"]):
            f = tk.Frame(main, bg=t["card"], highlightthickness=2, highlightbackground=t["border"], cursor="hand2")
            f.pack(fill="x", pady=3, ipady=6)
            inner = tk.Frame(f, bg=t["card"])
            inner.pack(fill="x", padx=10, pady=4)
            lbl_box = tk.Label(inner, text=labels[i], font=("Helvetica", 10, "bold"),
                               fg=t["fg"], bg=t["secondary"], width=3, height=1)
            lbl_box.pack(side="left", padx=(0, 10))
            lbl_text = tk.Label(inner, text=opt, font=("Helvetica", 12), fg=t["fg"],
                                bg=t["card"], anchor="w", wraplength=360, justify="left")
            lbl_text.pack(side="left", fill="x")
            self.option_btns.append((f, lbl_box, lbl_text))
            for widget in (f, inner, lbl_box, lbl_text):
                widget.bind("<Button-1>", lambda e, idx=i: self.select_answer(idx))

    def _tick(self):
        self.elapsed = int((datetime.now() - self.start_time).total_seconds())
        m, s = divmod(self.elapsed, 60)
        self.timer_label.config(text=f"{m:02d}:{s:02d}")
        self.timer_id = self.after(1000, self._tick)

    def select_answer(self, idx):
        if self.selected is not None:
            return
        self.selected = idx
        q = QUESTIONS[self.current_q]
        t = self.t
        correct = q["ans"]

        if idx == correct:
            self.score += 1

        for i, (f, lbl_box, lbl_text) in enumerate(self.option_btns):
            if i == correct:
                f.configure(highlightbackground=t["success"])
                lbl_box.configure(bg=t["success"], fg="#fff")
            elif i == idx and idx != correct:
                f.configure(highlightbackground=t["error"])
                lbl_box.configure(bg=t["error"], fg="#fff")
            else:
                f.configure(highlightbackground=t["border"])
                for w in (f, lbl_box, lbl_text):
                    w.configure(cursor="")

        self.after(1000, self.next_question)

    def next_question(self):
        self.current_q += 1
        if self.current_q < len(QUESTIONS):
            self.show_question()
        else:
            total_time = int((datetime.now() - self.start_time).total_seconds())
            entry = {
                "name": self.player_name,
                "score": self.score,
                "total": len(QUESTIONS),
                "time": total_time,
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
            self.leaderboard.append(entry)
            self.leaderboard.sort(key=lambda x: x["score"], reverse=True)
            self.leaderboard = self.leaderboard[:50]
            save_data(self.leaderboard)
            self.show_result(entry)

    # ── RESULT ────────────────────────────────────────────────────────────
    def show_result(self, entry):
        self.clear()
        t = self.t
        pct = round(entry["score"] / entry["total"] * 100)
        m, s = divmod(entry["time"], 60)

        if pct >= 90: emoji, msg = "🏆", "Outstanding!"
        elif pct >= 70: emoji, msg = "🎉", "Great job!"
        elif pct >= 50: emoji, msg = "👍", "Not bad!"
        else: emoji, msg = "📚", "Keep learning!"

        center = tk.Frame(self, bg=t["bg"])
        center.pack(expand=True)

        tk.Label(center, text=emoji, font=("Segoe UI Emoji", 48), bg=t["bg"]).pack(pady=(10, 4))
        tk.Label(center, text=msg, font=("Helvetica", 26, "bold"), fg=t["fg"], bg=t["bg"]).pack()
        tk.Label(center, text=f"Well played, {entry['name']}!",
                 font=("Helvetica", 12), fg=t["fg2"], bg=t["bg"]).pack(pady=(2, 16))

        card = tk.Frame(center, bg=t["card"], highlightthickness=1, highlightbackground=t["border"])
        card.pack(padx=40, pady=8, ipadx=20, ipady=14)
        tk.Label(card, text=f"{pct}%", font=("Helvetica", 36, "bold"),
                 fg=t["primary"], bg=t["card"]).pack(pady=(8, 10))

        stats = tk.Frame(card, bg=t["card"])
        stats.pack()
        for label, val, color in [("Correct", str(entry["score"]), t["success"]),
                                   ("Wrong", str(entry["total"] - entry["score"]), t["error"]),
                                   ("Time", f"{m}m {s}s", t["fg"])]:
            col = tk.Frame(stats, bg=t["card"])
            col.pack(side="left", padx=16)
            tk.Label(col, text=val, font=("Helvetica", 20, "bold"),
                     fg=color, bg=t["card"]).pack()
            tk.Label(col, text=label, font=("Helvetica", 9),
                     fg=t["fg2"], bg=t["card"]).pack()

        row = tk.Frame(center, bg=t["bg"])
        row.pack(pady=16)
        tk.Button(row, text="🔄 Play Again", font=("Helvetica", 12, "bold"),
                  bg=t["primary"], fg=t["primary_fg"], bd=0, padx=20, pady=8,
                  cursor="hand2", command=self.restart_quiz).pack(side="left", padx=6)
        tk.Button(row, text="🏠 Home", font=("Helvetica", 12, "bold"),
                  bg=t["card"], fg=t["fg"], bd=0, padx=20, pady=8,
                  cursor="hand2", highlightthickness=1, highlightbackground=t["border"],
                  command=self.show_home).pack(side="left", padx=6)

    def restart_quiz(self):
        self.current_q = 0
        self.score = 0
        self.elapsed = 0
        self.start_time = datetime.now()
        self.show_question()

    # ── LEADERBOARD ───────────────────────────────────────────────────────
    def show_leaderboard(self):
        self.clear()
        t = self.t
        self.make_header(self)

        hdr = tk.Frame(self, bg=t["bg"])
        hdr.pack(fill="x", padx=24, pady=(8, 12))
        tk.Button(hdr, text="← Back", font=("Helvetica", 11), bg=t["secondary"],
                  fg=t["fg"], bd=0, padx=10, pady=4, cursor="hand2",
                  command=self.show_home).pack(side="left")
        tk.Label(hdr, text="🏆 Leaderboard", font=("Helvetica", 20, "bold"),
                 fg=t["fg"], bg=t["bg"]).pack(side="left", padx=12)

        container = tk.Frame(self, bg=t["bg"])
        container.pack(fill="both", expand=True, padx=24)

        canvas = tk.Canvas(container, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=t["bg"])

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=472)
        canvas.configure(yscrollcommand=scrollbar.set)

        if not self.leaderboard:
            tk.Label(scroll_frame, text="No scores yet. Be the first to play!",
                     font=("Helvetica", 12), fg=t["fg2"], bg=t["bg"]).pack(pady=40)
        else:
            medals = ["🥇", "🥈", "🥉"]
            for i, e in enumerate(self.leaderboard):
                row = tk.Frame(scroll_frame, bg=t["card"], highlightthickness=1,
                               highlightbackground=t["border"])
                row.pack(fill="x", pady=2, ipady=6)
                rank = medals[i] if i < 3 else f" {i+1}"
                tk.Label(row, text=rank, font=("Segoe UI Emoji", 14), bg=t["card"],
                         width=3).pack(side="left", padx=(8, 4))
                info = tk.Frame(row, bg=t["card"])
                info.pack(side="left", fill="x", expand=True)
                tk.Label(info, text=e["name"], font=("Helvetica", 12, "bold"),
                         fg=t["fg"], bg=t["card"], anchor="w").pack(anchor="w")
                tk.Label(info, text=e["date"], font=("Helvetica", 9),
                         fg=t["fg2"], bg=t["card"], anchor="w").pack(anchor="w")
                pct = round(e["score"] / e["total"] * 100)
                sc = tk.Frame(row, bg=t["card"])
                sc.pack(side="right", padx=12)
                tk.Label(sc, text=f"{e['score']}/{e['total']}", font=("Courier", 12, "bold"),
                         fg=t["primary"], bg=t["card"]).pack()
                tk.Label(sc, text=f"{pct}%", font=("Helvetica", 9),
                         fg=t["fg2"], bg=t["card"]).pack()

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    # ── HISTORY ───────────────────────────────────────────────────────────
    def show_history(self):
        self.clear()
        t = self.t
        self.make_header(self)

        hdr = tk.Frame(self, bg=t["bg"])
        hdr.pack(fill="x", padx=24, pady=(8, 12))
        tk.Button(hdr, text="← Back", font=("Helvetica", 11), bg=t["secondary"],
                  fg=t["fg"], bd=0, padx=10, pady=4, cursor="hand2",
                  command=self.show_home).pack(side="left")
        tk.Label(hdr, text="📜 History", font=("Helvetica", 20, "bold"),
                 fg=t["fg"], bg=t["bg"]).pack(side="left", padx=12)
        if self.leaderboard:
            tk.Button(hdr, text="🗑 Clear", font=("Helvetica", 10),
                      fg=t["error"], bg=t["bg"], bd=0, cursor="hand2",
                      command=self.clear_history).pack(side="right")

        container = tk.Frame(self, bg=t["bg"])
        container.pack(fill="both", expand=True, padx=24)

        canvas = tk.Canvas(container, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scroll_frame = tk.Frame(canvas, bg=t["bg"])

        scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll_frame, anchor="nw", width=472)
        canvas.configure(yscrollcommand=scrollbar.set)

        if not self.leaderboard:
            tk.Label(scroll_frame, text="No quiz history yet.",
                     font=("Helvetica", 12), fg=t["fg2"], bg=t["bg"]).pack(pady=40)
        else:
            for e in self.leaderboard:
                card = tk.Frame(scroll_frame, bg=t["card"], highlightthickness=1,
                                highlightbackground=t["border"])
                card.pack(fill="x", pady=2, ipady=6)
                top_row = tk.Frame(card, bg=t["card"])
                top_row.pack(fill="x", padx=12, pady=(6, 2))
                tk.Label(top_row, text=e["name"], font=("Helvetica", 12, "bold"),
                         fg=t["fg"], bg=t["card"]).pack(side="left")
                tk.Label(top_row, text=e["date"], font=("Helvetica", 9),
                         fg=t["fg2"], bg=t["card"]).pack(side="right")
                pct = round(e["score"] / e["total"] * 100)
                m, s = divmod(e["time"], 60)
                stats_row = tk.Frame(card, bg=t["card"])
                stats_row.pack(fill="x", padx=12, pady=(0, 2))
                tk.Label(stats_row, text=f"{e['score']}/{e['total']}", font=("Courier", 11, "bold"),
                         fg=t["primary"], bg=t["card"]).pack(side="left")
                tk.Label(stats_row, text=f"{pct}%", font=("Helvetica", 10),
                         fg=t["fg2"], bg=t["card"]).pack(side="left", padx=8)
                tk.Label(stats_row, text=f"{m}m {s}s", font=("Helvetica", 10),
                         fg=t["fg2"], bg=t["card"]).pack(side="left")
                # Mini progress bar
                bar_bg = tk.Frame(card, bg=t["secondary"], height=4)
                bar_bg.pack(fill="x", padx=12, pady=(2, 6))
                bar_bg.update_idletasks()
                bar = tk.Frame(bar_bg, bg=t["primary"], height=4)
                bar.place(x=0, y=0, relwidth=pct / 100, relheight=1)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def clear_history(self):
        if messagebox.askyesno("Clear History", "Delete all quiz history?"):
            self.leaderboard = []
            save_data([])
            self.show_history()


if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()

"""
Library Book Management System – Professional Tkinter GUI
Features: Add/remove books, issue/return, fine calculation, payment tracking, file-based storage.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime, timedelta

DATA_FILE = os.path.join(os.path.expanduser("~"), ".library_data.json")
FINE_PER_DAY = 2.0  # Rs per day late
LOAN_DAYS = 14

# ─── Theme ───────────────────────────────────────────────────────────────────
THEMES = {
    "dark": {
        "bg": "#0D1B2A", "bg2": "#1B2838", "card": "#1B2D45", "card2": "#24385B",
        "fg": "#E0E8F0", "fg2": "#8899AA", "fg3": "#5C7080",
        "primary": "#3B82F6", "primary2": "#2563EB", "primary_fg": "#FFFFFF",
        "accent": "#F59E0B", "success": "#10B981", "error": "#EF4444",
        "border": "#2A3F55", "warning": "#F97316", "hover": "#243B55",
        "entry_bg": "#162233", "stripe": "#1E3250",
    },
    "light": {
        "bg": "#F0F4F8", "bg2": "#E2E8F0", "card": "#FFFFFF", "card2": "#F7FAFC",
        "fg": "#1A202C", "fg2": "#4A5568", "fg3": "#A0AEC0",
        "primary": "#3B82F6", "primary2": "#2563EB", "primary_fg": "#FFFFFF",
        "accent": "#D97706", "success": "#059669", "error": "#DC2626",
        "border": "#CBD5E0", "warning": "#EA580C", "hover": "#E2E8F0",
        "entry_bg": "#FFFFFF", "stripe": "#F7FAFC",
    },
}


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE) as f:
            return json.load(f)
    return {"books": {}, "issued": [], "payments": [], "students": {}}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def calc_fine(due_date_str):
    due = datetime.strptime(due_date_str, "%Y-%m-%d")
    today = datetime.now()
    if today > due:
        days_late = (today - due).days
        return days_late, round(days_late * FINE_PER_DAY, 2)
    return 0, 0.0


class LibraryApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("📚 Library Management System")
        self.geometry("960x680")
        self.minsize(900, 620)
        self.theme_name = "dark"
        self.t = THEMES[self.theme_name]
        self.data = load_data()
        self.configure(bg=self.t["bg"])
        self.current_tab = "dashboard"
        self.build_ui()

    def apply_theme(self):
        self.t = THEMES[self.theme_name]
        self.configure(bg=self.t["bg"])

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.apply_theme()
        self.build_ui()

    def save(self):
        save_data(self.data)

    # ── UI Builder ────────────────────────────────────────────────────────
    def build_ui(self):
        for w in self.winfo_children():
            w.destroy()
        t = self.t

        # Sidebar
        sidebar = tk.Frame(self, bg=t["bg2"], width=200)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="📚", font=("Segoe UI Emoji", 32), bg=t["bg2"]).pack(pady=(20, 0))
        tk.Label(sidebar, text="LibraryMS", font=("Helvetica", 16, "bold"),
                 fg=t["primary"], bg=t["bg2"]).pack(pady=(0, 4))
        tk.Label(sidebar, text="Management System", font=("Helvetica", 9),
                 fg=t["fg3"], bg=t["bg2"]).pack(pady=(0, 20))

        tabs = [
            ("📊", "Dashboard", "dashboard"),
            ("📖", "Books", "books"),
            ("🔄", "Issue / Return", "issue"),
            ("💰", "Fines & Pay", "fines"),
            ("👥", "Students", "students"),
        ]
        for icon, label, key in tabs:
            active = self.current_tab == key
            bg = t["primary"] if active else t["bg2"]
            fg = t["primary_fg"] if active else t["fg2"]
            btn = tk.Button(sidebar, text=f"  {icon}  {label}", font=("Helvetica", 11, "bold" if active else "normal"),
                            bg=bg, fg=fg, bd=0, anchor="w", padx=16, pady=10, cursor="hand2",
                            activebackground=t["primary2"] if active else t["hover"],
                            activeforeground=fg,
                            command=lambda k=key: self.switch_tab(k))
            btn.pack(fill="x", padx=8, pady=1)

        # Theme toggle at bottom
        tk.Frame(sidebar, bg=t["bg2"]).pack(expand=True, fill="both")
        icon = "☀️" if self.theme_name == "dark" else "🌙"
        tk.Button(sidebar, text=f"{icon} Toggle Theme", font=("Helvetica", 10),
                  bg=t["bg2"], fg=t["fg3"], bd=0, cursor="hand2", pady=8,
                  activebackground=t["hover"], command=self.toggle_theme).pack(fill="x", padx=8, pady=(0, 12))

        # Main content
        self.main = tk.Frame(self, bg=t["bg"])
        self.main.pack(side="right", fill="both", expand=True)

        getattr(self, f"show_{self.current_tab}")()

    def switch_tab(self, tab):
        self.current_tab = tab
        self.build_ui()

    def _card(self, parent, **kw):
        t = self.t
        f = tk.Frame(parent, bg=t["card"], highlightthickness=1, highlightbackground=t["border"], **kw)
        return f

    def _entry(self, parent, **kw):
        t = self.t
        return tk.Entry(parent, font=("Helvetica", 12), bg=t["entry_bg"], fg=t["fg"],
                        insertbackground=t["fg"], bd=0, highlightthickness=2,
                        highlightbackground=t["border"], highlightcolor=t["primary"], **kw)

    def _btn(self, parent, text, color, command, **kw):
        t = self.t
        bg = t.get(color, color)
        return tk.Button(parent, text=text, font=("Helvetica", 11, "bold"), bg=bg,
                         fg=t["primary_fg"], bd=0, padx=16, pady=8, cursor="hand2",
                         activebackground=bg, command=command, **kw)

    def _header(self, parent, text):
        t = self.t
        tk.Label(parent, text=text, font=("Helvetica", 20, "bold"),
                 fg=t["fg"], bg=t["bg"]).pack(anchor="w", padx=24, pady=(20, 12))

    # ── Dashboard ─────────────────────────────────────────────────────────
    def show_dashboard(self):
        t = self.t
        self._header(self.main, "📊 Dashboard")

        total_books = sum(b.get("qty", 1) for b in self.data["books"].values())
        issued = len([i for i in self.data["issued"] if i["status"] == "issued"])
        overdue = len([i for i in self.data["issued"] if i["status"] == "issued" and calc_fine(i["due_date"])[0] > 0])
        total_fines = sum(p["amount"] for p in self.data["payments"])

        stats_frame = tk.Frame(self.main, bg=t["bg"])
        stats_frame.pack(fill="x", padx=24, pady=(0, 12))

        stats = [
            ("📚", "Total Books", str(total_books), "primary"),
            ("📤", "Issued", str(issued), "accent"),
            ("⚠️", "Overdue", str(overdue), "error"),
            ("💰", "Fines Collected", f"₹{total_fines:.0f}", "success"),
        ]
        for i, (icon, label, val, color) in enumerate(stats):
            card = self._card(stats_frame)
            card.grid(row=0, column=i, padx=6, pady=4, sticky="nsew", ipadx=12, ipady=12)
            stats_frame.columnconfigure(i, weight=1)
            tk.Label(card, text=icon, font=("Segoe UI Emoji", 22), bg=t["card"]).pack(anchor="w", padx=12, pady=(8, 0))
            tk.Label(card, text=val, font=("Helvetica", 24, "bold"),
                     fg=t[color], bg=t["card"]).pack(anchor="w", padx=12)
            tk.Label(card, text=label, font=("Helvetica", 10),
                     fg=t["fg2"], bg=t["card"]).pack(anchor="w", padx=12, pady=(0, 8))

        # Recent activity
        card = self._card(self.main)
        card.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        tk.Label(card, text="Recent Activity", font=("Helvetica", 14, "bold"),
                 fg=t["fg"], bg=t["card"]).pack(anchor="w", padx=16, pady=(12, 8))

        recent = sorted(self.data["issued"], key=lambda x: x.get("issue_date", ""), reverse=True)[:8]
        if not recent:
            tk.Label(card, text="No activity yet. Start by adding books!", font=("Helvetica", 12),
                     fg=t["fg3"], bg=t["card"]).pack(pady=30)
        else:
            for i, rec in enumerate(recent):
                bg = t["card"] if i % 2 == 0 else t["stripe"]
                row = tk.Frame(card, bg=bg)
                row.pack(fill="x", padx=12, pady=1)
                status_icon = "📤" if rec["status"] == "issued" else "📥"
                days_late, fine = calc_fine(rec["due_date"]) if rec["status"] == "issued" else (0, 0)
                fine_text = f"  ⚠️ ₹{fine}" if fine > 0 else ""
                tk.Label(row, text=f"  {status_icon}  {rec['student_name']}  →  {rec['book_title']}  |  Due: {rec['due_date']}{fine_text}",
                         font=("Helvetica", 11), fg=t["fg"], bg=bg, anchor="w").pack(fill="x", pady=4, padx=4)

    # ── Books ─────────────────────────────────────────────────────────────
    def show_books(self):
        t = self.t
        self._header(self.main, "📖 Manage Books")

        form_card = self._card(self.main)
        form_card.pack(fill="x", padx=24, pady=(0, 12))
        form = tk.Frame(form_card, bg=t["card"])
        form.pack(fill="x", padx=16, pady=12)

        fields = [("Book ID", 10), ("Title", 22), ("Author", 18), ("Qty", 5)]
        self.book_entries = {}
        for i, (label, w) in enumerate(fields):
            tk.Label(form, text=label, font=("Helvetica", 10, "bold"),
                     fg=t["fg2"], bg=t["card"]).grid(row=0, column=i, padx=4, sticky="w")
            e = self._entry(form, width=w)
            e.grid(row=1, column=i, padx=4, ipady=6)
            self.book_entries[label] = e

        btn_frame = tk.Frame(form, bg=t["card"])
        btn_frame.grid(row=1, column=len(fields), padx=8)
        self._btn(btn_frame, "➕ Add", "success", self.add_book).pack(side="left", padx=2)
        self._btn(btn_frame, "🗑 Remove", "error", self.remove_book).pack(side="left", padx=2)

        # Book list
        list_card = self._card(self.main)
        list_card.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        cols = ("ID", "Title", "Author", "Qty", "Available")
        tree_frame = tk.Frame(list_card, bg=t["card"])
        tree_frame.pack(fill="both", expand=True, padx=8, pady=8)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Custom.Treeview", background=t["card"], foreground=t["fg"],
                        fieldbackground=t["card"], borderwidth=0, font=("Helvetica", 11))
        style.configure("Custom.Treeview.Heading", background=t["bg2"], foreground=t["fg"],
                        font=("Helvetica", 10, "bold"), borderwidth=0)
        style.map("Custom.Treeview", background=[("selected", t["primary"])])

        self.book_tree = ttk.Treeview(tree_frame, columns=cols, show="headings", style="Custom.Treeview", height=10)
        for c in cols:
            self.book_tree.heading(c, text=c)
            self.book_tree.column(c, width=120 if c == "Title" else 80, anchor="center" if c != "Title" else "w")
        self.book_tree.column("Title", width=200)
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.book_tree.yview)
        self.book_tree.configure(yscrollcommand=vsb.set)
        self.book_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")
        self.refresh_books()

    def refresh_books(self):
        if not hasattr(self, "book_tree"):
            return
        self.book_tree.delete(*self.book_tree.get_children())
        issued_counts = {}
        for rec in self.data["issued"]:
            if rec["status"] == "issued":
                issued_counts[rec["book_id"]] = issued_counts.get(rec["book_id"], 0) + 1
        for bid, b in self.data["books"].items():
            avail = b.get("qty", 1) - issued_counts.get(bid, 0)
            self.book_tree.insert("", "end", values=(bid, b["title"], b["author"], b["qty"], max(avail, 0)))

    def add_book(self):
        bid = self.book_entries["Book ID"].get().strip()
        title = self.book_entries["Title"].get().strip()
        author = self.book_entries["Author"].get().strip()
        qty = self.book_entries["Qty"].get().strip()
        if not all([bid, title, author, qty]):
            messagebox.showwarning("Missing Fields", "Please fill all fields.")
            return
        try:
            qty = int(qty)
        except ValueError:
            messagebox.showwarning("Invalid", "Quantity must be a number.")
            return
        if bid in self.data["books"]:
            self.data["books"][bid]["qty"] += qty
        else:
            self.data["books"][bid] = {"title": title, "author": author, "qty": qty}
        self.save()
        for e in self.book_entries.values():
            e.delete(0, "end")
        self.refresh_books()
        messagebox.showinfo("Success", f"Book '{title}' added!")

    def remove_book(self):
        sel = self.book_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a book to remove.")
            return
        bid = self.book_tree.item(sel[0])["values"][0]
        if messagebox.askyesno("Confirm", f"Remove book ID '{bid}'?"):
            self.data["books"].pop(str(bid), None)
            self.save()
            self.refresh_books()

    # ── Issue / Return ────────────────────────────────────────────────────
    def show_issue(self):
        t = self.t
        self._header(self.main, "🔄 Issue & Return Books")

        # Issue section
        issue_card = self._card(self.main)
        issue_card.pack(fill="x", padx=24, pady=(0, 12))
        tk.Label(issue_card, text="📤 Issue a Book", font=("Helvetica", 13, "bold"),
                 fg=t["fg"], bg=t["card"]).pack(anchor="w", padx=16, pady=(12, 6))
        form = tk.Frame(issue_card, bg=t["card"])
        form.pack(fill="x", padx=16, pady=(0, 12))

        self.issue_entries = {}
        for i, (label, w) in enumerate([("Student ID", 12), ("Student Name", 18), ("Book ID", 12)]):
            tk.Label(form, text=label, font=("Helvetica", 10, "bold"),
                     fg=t["fg2"], bg=t["card"]).grid(row=0, column=i, padx=4, sticky="w")
            e = self._entry(form, width=w)
            e.grid(row=1, column=i, padx=4, ipady=6)
            self.issue_entries[label] = e

        # Date fields row
        date_form = tk.Frame(issue_card, bg=t["card"])
        date_form.pack(fill="x", padx=16, pady=(4, 12))

        today_str = datetime.now().strftime("%Y-%m-%d")
        due_str = (datetime.now() + timedelta(days=LOAN_DAYS)).strftime("%Y-%m-%d")

        tk.Label(date_form, text="📅 Issue Date", font=("Helvetica", 10, "bold"),
                 fg=t["fg2"], bg=t["card"]).grid(row=0, column=0, padx=4, sticky="w")
        self.issue_date_entry = self._entry(date_form, width=14)
        self.issue_date_entry.insert(0, today_str)
        self.issue_date_entry.grid(row=1, column=0, padx=4, ipady=6)

        tk.Label(date_form, text="📅 Due Date (Return By)", font=("Helvetica", 10, "bold"),
                 fg=t["fg2"], bg=t["card"]).grid(row=0, column=1, padx=4, sticky="w")
        self.due_date_entry = self._entry(date_form, width=14)
        self.due_date_entry.insert(0, due_str)
        self.due_date_entry.grid(row=1, column=1, padx=4, ipady=6)

        tk.Label(date_form, text="(YYYY-MM-DD)", font=("Helvetica", 9),
                 fg=t["fg3"], bg=t["card"]).grid(row=1, column=2, padx=4)

        self._btn(date_form, "📤 Issue Book", "primary", self.issue_book).grid(row=1, column=3, padx=8)

        # Return section
        ret_card = self._card(self.main)
        ret_card.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        tk.Label(ret_card, text="📥 Return a Book", font=("Helvetica", 13, "bold"),
                 fg=t["fg"], bg=t["card"]).pack(anchor="w", padx=16, pady=(12, 6))

        cols = ("Student", "Book", "Issue Date", "Due Date", "Status", "Fine")
        tree_frame = tk.Frame(ret_card, bg=t["card"])
        tree_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        self.issue_tree = ttk.Treeview(tree_frame, columns=cols, show="headings", style="Custom.Treeview", height=8)
        for c in cols:
            self.issue_tree.heading(c, text=c)
            self.issue_tree.column(c, width=100, anchor="center")
        self.issue_tree.column("Book", width=160, anchor="w")
        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.issue_tree.yview)
        self.issue_tree.configure(yscrollcommand=vsb.set)
        self.issue_tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        btn_row = tk.Frame(ret_card, bg=t["card"])
        btn_row.pack(pady=(0, 12))
        self._btn(btn_row, "📥 Return Selected", "success", self.return_book).pack(side="left", padx=4)
        self._btn(btn_row, "💰 Pay Fine", "accent", self.pay_fine_direct).pack(side="left", padx=4)

        self.refresh_issued()

    def refresh_issued(self):
        if not hasattr(self, "issue_tree"):
            return
        self.issue_tree.delete(*self.issue_tree.get_children())
        for i, rec in enumerate(self.data["issued"]):
            if rec["status"] == "issued":
                days_late, fine = calc_fine(rec["due_date"])
                fine_str = f"₹{fine}" if fine > 0 else "—"
                self.issue_tree.insert("", "end", iid=str(i),
                    values=(rec["student_name"], rec["book_title"], rec["issue_date"], rec["due_date"], "Issued", fine_str))

    def issue_book(self):
        sid = self.issue_entries["Student ID"].get().strip()
        sname = self.issue_entries["Student Name"].get().strip()
        bid = self.issue_entries["Book ID"].get().strip()
        if not all([sid, sname, bid]):
            messagebox.showwarning("Missing", "Fill all fields.")
            return
        if bid not in self.data["books"]:
            messagebox.showerror("Error", f"Book ID '{bid}' not found.")
            return
        # Check availability
        issued_count = sum(1 for r in self.data["issued"] if r["book_id"] == bid and r["status"] == "issued")
        if issued_count >= self.data["books"][bid]["qty"]:
            messagebox.showerror("Unavailable", "No copies available.")
            return

        issue_date_str = self.issue_date_entry.get().strip()
        due_date_str = self.due_date_entry.get().strip()
        try:
            datetime.strptime(issue_date_str, "%Y-%m-%d")
            datetime.strptime(due_date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showerror("Invalid Date", "Dates must be in YYYY-MM-DD format.")
            return
        if due_date_str <= issue_date_str:
            messagebox.showerror("Invalid Date", "Due date must be after issue date.")
            return
        rec = {
            "student_id": sid, "student_name": sname,
            "book_id": bid, "book_title": self.data["books"][bid]["title"],
            "issue_date": issue_date_str,
            "due_date": due_date_str,
            "status": "issued",
        }
        self.data["issued"].append(rec)
        self.data["students"][sid] = {"name": sname}
        self.save()
        for e in self.issue_entries.values():
            e.delete(0, "end")
        self.issue_date_entry.delete(0, "end")
        self.issue_date_entry.insert(0, datetime.now().strftime("%Y-%m-%d"))
        self.due_date_entry.delete(0, "end")
        self.due_date_entry.insert(0, (datetime.now() + timedelta(days=LOAN_DAYS)).strftime("%Y-%m-%d"))
        self.refresh_issued()
        messagebox.showinfo("Issued", f"'{rec['book_title']}' issued to {sname}. Due: {rec['due_date']}")

    def return_book(self):
        sel = self.issue_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select a record to return.")
            return
        idx = int(sel[0])
        rec = self.data["issued"][idx]
        days_late, fine = calc_fine(rec["due_date"])

        if fine > 0:
            if not messagebox.askyesno("Late Return",
                    f"Book is {days_late} days overdue.\nFine: ₹{fine}\n\nProceed to payment?"):
                return
            self.show_payment_dialog(idx, rec, days_late, fine)
        else:
            rec["status"] = "returned"
            rec["return_date"] = datetime.now().strftime("%Y-%m-%d")
            self.save()
            self.refresh_issued()
            messagebox.showinfo("Returned", f"'{rec['book_title']}' returned on time!")

    def pay_fine_direct(self):
        sel = self.issue_tree.selection()
        if not sel:
            messagebox.showwarning("Select", "Select an issued record to pay fine.")
            return
        idx = int(sel[0])
        rec = self.data["issued"][idx]
        days_late, fine = calc_fine(rec["due_date"])
        if fine <= 0:
            messagebox.showinfo("No Fine", "This book is not overdue. No fine to pay.")
            return
        self.show_payment_dialog(idx, rec, days_late, fine)

    def show_payment_dialog(self, idx, rec, days_late, fine):
        t = self.t
        dlg = tk.Toplevel(self)
        dlg.title("💰 Fine Payment")
        dlg.geometry("420x520")
        dlg.configure(bg=t["bg"])
        dlg.transient(self)
        dlg.grab_set()

        tk.Label(dlg, text="💰", font=("Segoe UI Emoji", 36), bg=t["bg"]).pack(pady=(20, 4))
        tk.Label(dlg, text="Fine Payment Required", font=("Helvetica", 18, "bold"),
                 fg=t["fg"], bg=t["bg"]).pack()

        card = self._card(dlg)
        card.pack(fill="x", padx=24, pady=16, ipady=12)

        details = [
            ("Student", rec["student_name"]),
            ("Book", rec["book_title"]),
            ("Due Date", rec["due_date"]),
            ("Days Late", str(days_late)),
            ("Rate", f"₹{FINE_PER_DAY}/day"),
        ]
        for label, val in details:
            row = tk.Frame(card, bg=t["card"])
            row.pack(fill="x", padx=16, pady=2)
            tk.Label(row, text=label, font=("Helvetica", 11), fg=t["fg2"], bg=t["card"], width=12, anchor="w").pack(side="left")
            tk.Label(row, text=val, font=("Helvetica", 11, "bold"), fg=t["fg"], bg=t["card"]).pack(side="left")

        sep = tk.Frame(card, bg=t["border"], height=1)
        sep.pack(fill="x", padx=16, pady=8)

        total_row = tk.Frame(card, bg=t["card"])
        total_row.pack(fill="x", padx=16)
        tk.Label(total_row, text="Total Fine", font=("Helvetica", 14, "bold"),
                 fg=t["fg"], bg=t["card"]).pack(side="left")
        tk.Label(total_row, text=f"₹{fine}", font=("Helvetica", 22, "bold"),
                 fg=t["error"], bg=t["card"]).pack(side="right")

        # Payment method
        tk.Label(dlg, text="Payment Method", font=("Helvetica", 12, "bold"),
                 fg=t["fg"], bg=t["bg"]).pack(anchor="w", padx=28, pady=(8, 4))
        pay_var = tk.StringVar(value="cash")
        methods = [("💵  Cash", "cash"), ("💳  Card", "card"), ("📱  UPI", "upi")]
        for txt, val in methods:
            rb = tk.Radiobutton(dlg, text=txt, variable=pay_var, value=val,
                                font=("Helvetica", 12), bg=t["bg"], fg=t["fg"],
                                selectcolor=t["card"], activebackground=t["bg"],
                                activeforeground=t["fg"])
            rb.pack(anchor="w", padx=36)

        def process_payment():
            payment = {
                "student_id": rec["student_id"], "student_name": rec["student_name"],
                "book_title": rec["book_title"], "amount": fine,
                "method": pay_var.get(), "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "days_late": days_late,
            }
            self.data["payments"].append(payment)
            rec["status"] = "returned"
            rec["return_date"] = datetime.now().strftime("%Y-%m-%d")
            rec["fine_paid"] = fine
            self.save()
            dlg.destroy()
            self.refresh_issued()
            messagebox.showinfo("Payment Successful",
                f"✅ ₹{fine} paid via {pay_var.get().upper()}.\n'{rec['book_title']}' has been returned.")

        btn_row = tk.Frame(dlg, bg=t["bg"])
        btn_row.pack(pady=16)
        self._btn(btn_row, "💳 Pay Fine", "primary", process_payment).pack(side="left", padx=6, ipadx=16)
        self._btn(btn_row, "❌ Cancel", "error", dlg.destroy).pack(side="left", padx=6, ipadx=16)

    # ── Fines & Payments ──────────────────────────────────────────────────
    def show_fines(self):
        t = self.t
        self._header(self.main, "💰 Fines & Payment History")

        # Outstanding fines
        outstanding_card = self._card(self.main)
        outstanding_card.pack(fill="x", padx=24, pady=(0, 12))
        tk.Label(outstanding_card, text="⚠️ Outstanding Fines", font=("Helvetica", 13, "bold"),
                 fg=t["warning"], bg=t["card"]).pack(anchor="w", padx=16, pady=(12, 6))

        has_fines = False
        for i, rec in enumerate(self.data["issued"]):
            if rec["status"] == "issued":
                days_late, fine = calc_fine(rec["due_date"])
                if fine > 0:
                    has_fines = True
                    row = tk.Frame(outstanding_card, bg=t["card"])
                    row.pack(fill="x", padx=16, pady=2)
                    tk.Label(row, text=f"⚠️ {rec['student_name']} — {rec['book_title']} — {days_late} days late — ₹{fine}",
                             font=("Helvetica", 11), fg=t["error"], bg=t["card"], anchor="w").pack(side="left", fill="x")
        if not has_fines:
            tk.Label(outstanding_card, text="No outstanding fines! 🎉", font=("Helvetica", 12),
                     fg=t["success"], bg=t["card"]).pack(pady=12)

        tk.Frame(outstanding_card, bg=t["card"], height=8).pack()

        # Payment history
        pay_card = self._card(self.main)
        pay_card.pack(fill="both", expand=True, padx=24, pady=(0, 20))
        tk.Label(pay_card, text="📋 Payment History", font=("Helvetica", 13, "bold"),
                 fg=t["fg"], bg=t["card"]).pack(anchor="w", padx=16, pady=(12, 6))

        cols = ("Date", "Student", "Book", "Days Late", "Amount", "Method")
        tree_frame = tk.Frame(pay_card, bg=t["card"])
        tree_frame.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        pay_tree = ttk.Treeview(tree_frame, columns=cols, show="headings", style="Custom.Treeview", height=10)
        for c in cols:
            pay_tree.heading(c, text=c)
            pay_tree.column(c, width=100, anchor="center")
        pay_tree.column("Book", width=160, anchor="w")
        pay_tree.pack(fill="both", expand=True)

        total = 0
        for p in reversed(self.data["payments"]):
            pay_tree.insert("", "end", values=(
                p["date"], p["student_name"], p["book_title"],
                p["days_late"], f"₹{p['amount']}", p["method"].upper()))
            total += p["amount"]

        tk.Label(pay_card, text=f"Total Collected: ₹{total:.0f}", font=("Helvetica", 13, "bold"),
                 fg=t["success"], bg=t["card"]).pack(pady=(0, 12))

    # ── Students ──────────────────────────────────────────────────────────
    def show_students(self):
        t = self.t
        self._header(self.main, "👥 Students")

        card = self._card(self.main)
        card.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        # Build student summary
        student_data = {}
        for rec in self.data["issued"]:
            sid = rec["student_id"]
            if sid not in student_data:
                student_data[sid] = {"name": rec["student_name"], "issued": 0, "returned": 0, "fines": 0}
            if rec["status"] == "issued":
                student_data[sid]["issued"] += 1
            else:
                student_data[sid]["returned"] += 1
            student_data[sid]["fines"] += rec.get("fine_paid", 0)

        cols = ("Student ID", "Name", "Currently Issued", "Returned", "Fines Paid")
        tree_frame = tk.Frame(card, bg=t["card"])
        tree_frame.pack(fill="both", expand=True, padx=8, pady=8)

        stu_tree = ttk.Treeview(tree_frame, columns=cols, show="headings", style="Custom.Treeview", height=14)
        for c in cols:
            stu_tree.heading(c, text=c)
            stu_tree.column(c, width=120, anchor="center")
        stu_tree.column("Name", width=180, anchor="w")
        stu_tree.pack(fill="both", expand=True)

        if not student_data:
            tk.Label(card, text="No students registered yet.", font=("Helvetica", 12),
                     fg=t["fg3"], bg=t["card"]).pack(pady=20)
        else:
            for sid, s in student_data.items():
                stu_tree.insert("", "end", values=(sid, s["name"], s["issued"], s["returned"], f"₹{s['fines']:.0f}"))


if __name__ == "__main__":
    app = LibraryApp()
    app.mainloop()

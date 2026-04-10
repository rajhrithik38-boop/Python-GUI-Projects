import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime
import matplotlib.pyplot as plt

class ExpenseTrackerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Tamizhan Skills - Expense Tracker")
        self.root.geometry("500x650")
        self.root.configure(bg="#2c3e50") # Modern dark background
        
        self.filename = "expenses.csv"
        self.setup_file()

        # --- UI Styling ---
        self.font_title = ("Helvetica", 20, "bold")
        self.font_label = ("Helvetica", 12)
        self.font_entry = ("Helvetica", 12)
        
        # --- UI Components ---
        self.create_widgets()

    def setup_file(self):
        """Create the CSV file with headers if it doesn't exist."""
        if not os.path.exists(self.filename):
            with open(self.filename, mode='w', newline='') as file:
                writer = csv.writer(file)
                writer.writerow(["Date", "Category", "Amount", "Description"])

    def create_widgets(self):
        # Header
        header = tk.Label(self.root, text="💸 Expense Tracker", font=self.font_title, bg="#2c3e50", fg="#f1c40f", pady=20)
        header.pack()

        # Input Frame
        frame_input = tk.Frame(self.root, bg="#34495e", padx=20, pady=20, relief=tk.RIDGE, bd=2)
        frame_input.pack(pady=10, fill="x", padx=30)

        # Date
        tk.Label(frame_input, text="Date (YYYY-MM-DD):", font=self.font_label, bg="#34495e", fg="#ecf0f1").grid(row=0, column=0, sticky="w", pady=5)
        self.date_var = tk.StringVar(value=datetime.now().strftime("%Y-%m-%d"))
        tk.Entry(frame_input, textvariable=self.date_var, font=self.font_entry, width=20).grid(row=0, column=1, pady=5)

        # Category
        tk.Label(frame_input, text="Category:", font=self.font_label, bg="#34495e", fg="#ecf0f1").grid(row=1, column=0, sticky="w", pady=5)
        self.categories = ["Food", "Transport", "Utilities", "Entertainment", "Education", "Healthcare", "Other"]
        self.category_var = tk.StringVar()
        self.category_dropdown = ttk.Combobox(frame_input, textvariable=self.category_var, values=self.categories, font=self.font_entry, width=18, state="readonly")
        self.category_dropdown.current(0)
        self.category_dropdown.grid(row=1, column=1, pady=5)

        # Amount
        tk.Label(frame_input, text="Amount (₹):", font=self.font_label, bg="#34495e", fg="#ecf0f1").grid(row=2, column=0, sticky="w", pady=5)
        self.amount_var = tk.StringVar()
        tk.Entry(frame_input, textvariable=self.amount_var, font=self.font_entry, width=20).grid(row=2, column=1, pady=5)

        # Description
        tk.Label(frame_input, text="Description:", font=self.font_label, bg="#34495e", fg="#ecf0f1").grid(row=3, column=0, sticky="w", pady=5)
        self.desc_var = tk.StringVar()
        tk.Entry(frame_input, textvariable=self.desc_var, font=self.font_entry, width=20).grid(row=3, column=1, pady=5)

        # Add Button
        btn_add = tk.Button(frame_input, text="Add Expense", font=("Helvetica", 12, "bold"), bg="#27ae60", fg="white", activebackground="#2ecc71", command=self.add_expense)
        btn_add.grid(row=4, column=0, columnspan=2, pady=15, ipadx=50)

        # Actions Frame (Reports & Charts)
        frame_actions = tk.Frame(self.root, bg="#2c3e50", pady=10)
        frame_actions.pack(fill="x", padx=30)

        tk.Label(frame_actions, text="Monthly Reports & Analytics", font=("Helvetica", 14, "bold"), bg="#2c3e50", fg="#ecf0f1").pack(pady=10)

        btn_totals = tk.Button(frame_actions, text="Show Monthly Totals", font=self.font_label, bg="#2980b9", fg="white", width=25, command=self.show_totals)
        btn_totals.pack(pady=5)

        btn_pie = tk.Button(frame_actions, text="Plot Pie Chart", font=self.font_label, bg="#8e44ad", fg="white", width=25, command=self.plot_pie)
        btn_pie.pack(pady=5)

        btn_bar = tk.Button(frame_actions, text="Plot Bar Chart", font=self.font_label, bg="#d35400", fg="white", width=25, command=self.plot_bar)
        btn_bar.pack(pady=5)

        # Footer
        footer = tk.Label(self.root, text="Built for Tamizhan Skills | @tamizhanskills", font=("Helvetica", 9), bg="#2c3e50", fg="#7f8c8d")
        footer.pack(side="bottom", pady=10)

    def add_expense(self):
        """Save the entered expense to the CSV file."""
        date = self.date_var.get().strip()
        category = self.category_var.get()
        amount = self.amount_var.get().strip()
        desc = self.desc_var.get().strip()

        # Validation
        if not date or not amount:
            messagebox.showerror("Input Error", "Date and Amount are required fields.")
            return
        try:
            amount = float(amount)
        except ValueError:
            messagebox.showerror("Input Error", "Amount must be a valid number.")
            return

        # Save to CSV
        with open(self.filename, mode='a', newline='') as file:
            writer = csv.writer(file)
            writer.writerow([date, category, amount, desc])
        
        messagebox.showinfo("Success", f"Expense of ₹{amount} added under {category}.")
        self.amount_var.set("")
        self.desc_var.set("")

    def get_current_month_data(self):
        """Read CSV and aggregate expenses by category for the current month."""
        current_month = datetime.now().strftime("%Y-%m")
        category_totals = {}

        if not os.path.exists(self.filename):
            return category_totals

        with open(self.filename, mode='r') as file:
            reader = csv.reader(file)
            next(reader, None) # Skip header
            for row in reader:
                if len(row) == 4:
                    date, category, amount, _ = row
                    # Filter by current YYYY-MM
                    if date.startswith(current_month):
                        try:
                            category_totals[category] = category_totals.get(category, 0) + float(amount)
                        except ValueError:
                            pass
        return category_totals

    def show_totals(self):
        """Display a summary window of monthly expenses."""
        data = self.get_current_month_data()
        if not data:
            messagebox.showinfo("Monthly Totals", "No expenses recorded for this month yet.")
            return

        report = "Current Month Expenses:\n\n"
        total = 0
        for cat, amt in data.items():
            report += f"{cat}: ₹{amt:.2f}\n"
            total += amt
        
        report += f"\nTotal: ₹{total:.2f}"
        messagebox.showinfo("Monthly Totals", report)

    def plot_pie(self):
        """Generate a pie chart using matplotlib."""
        data = self.get_current_month_data()
        if not data:
            messagebox.showwarning("No Data", "Add some expenses this month to generate a chart.")
            return

        labels = list(data.keys())
        sizes = list(data.values())

        plt.figure(figsize=(7, 5))
        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=140, colors=plt.cm.Paired.colors)
        plt.title(f"Expense Breakdown - {datetime.now().strftime('%B %Y')}")
        plt.axis('equal') # Equal aspect ratio ensures that pie is drawn as a circle.
        plt.show()

    def plot_bar(self):
        """Generate a bar chart using matplotlib."""
        data = self.get_current_month_data()
        if not data:
            messagebox.showwarning("No Data", "Add some expenses this month to generate a chart.")
            return

        categories = list(data.keys())
        amounts = list(data.values())

        plt.figure(figsize=(8, 5))
        plt.bar(categories, amounts, color=['#3498db', '#e74c3c', '#2ecc71', '#f1c40f', '#9b59b6', '#34495e', '#e67e22'])
        plt.xlabel('Categories')
        plt.ylabel('Amount (₹)')
        plt.title(f"Expenses by Category - {datetime.now().strftime('%B %Y')}")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

if __name__ == "__main__":
    root = tk.Tk()
    app = ExpenseTrackerApp(root)
    root.mainloop()

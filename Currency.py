import customtkinter as ctk
import requests
from tkinter import messagebox
from PIL import Image
import os
import io

# 1. Automatically fetch a beautiful background image if you don't have one
BG_IMAGE_FILE = "finance_bg.jpg"
if not os.path.exists(BG_IMAGE_FILE):
    print("Downloading background image for the first time...")
    try:
        # A dark, elegant finance/currency abstract image
        img_url = "https://images.unsplash.com/photo-1640161704729-cbe966a08476?q=80&w=1200&auto=format&fit=crop"
        response = requests.get(img_url, timeout=10)
        with open(BG_IMAGE_FILE, "wb") as f:
            f.write(response.content)
    except Exception as e:
        print("Could not download background image. Running without it.")

API_KEY = "a9694d800bff07b5e8cb8275"

ctk.set_appearance_mode("dark")
app = ctk.CTk()
app.title("Global Currency Converter")
app.geometry("800x550") 
app.resizable(False, False) # Lock window size to keep the background perfectly framed

currencies = ["USD", "INR", "EUR", "GBP", "JPY", "AUD", "CAD", "CHF", "CNY", "AED"]

def convert_currency(event=None):
    try:
        amount_text = amount_entry.get().strip()
        if not amount_text:
            return
            
        amount = float(amount_text)
        from_curr = from_currency_var.get()
        to_curr = to_currency_var.get()

        url = f"https://v6.exchangerate-api.com/v6/{API_KEY}/latest/{from_curr}"
        response = requests.get(url, timeout=10)
        data = response.json()

        if data.get("result") != "success":
            messagebox.showerror("API Error", "Could not fetch data. Check your API Key.")
            return

        rate = data["conversion_rates"][to_curr]
        result = amount * rate

        # Update the UI
        result_title.configure(text=f"Current Rate: 1 {from_curr} = {rate:.4f} {to_curr}")
        result_label.configure(text=f"{result:,.2f} {to_curr}")
        result_path.configure(text=f"{amount:,.2f} {from_curr}")

    except ValueError:
        messagebox.showerror("Error", "Please enter a valid number.")
    except KeyError:
        messagebox.showerror("Error", "Invalid currency selected.")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to fetch exchange rate\n{e}")

# --- Background Setup ---
try:
    bg_image = ctk.CTkImage(Image.open(BG_IMAGE_FILE), size=(800, 550))
    bg_label = ctk.CTkLabel(app, image=bg_image, text="")
    bg_label.place(relx=0.5, rely=0.5, anchor="center")
except FileNotFoundError:
    app.configure(fg_color="#0f0f0f") # Fallback color

# --- Main Foreground Card ---
# This creates a dark, slightly transparent looking "card" over the background
main_card = ctk.CTkFrame(app, width=450, height=450, corner_radius=20, fg_color="#181825", border_width=1, border_color="#313244")
main_card.place(relx=0.5, rely=0.5, anchor="center")
main_card.pack_propagate(False)

# Titles
ctk.CTkLabel(main_card, text="Currency Exchange", font=("Helvetica", 26, "bold"), text_color="white").pack(pady=(30, 5))
ctk.CTkLabel(main_card, text="Live international rates", font=("Helvetica", 14), text_color="#A6ADC8").pack(pady=(0, 25))

# Amount Entry 
amount_entry = ctk.CTkEntry(main_card, 
    placeholder_text="Enter Amount...", 
    width=320, height=45, 
    corner_radius=8, 
    fg_color="#11111B", 
    border_color="#45475A",
    text_color="white",
    font=("Helvetica", 16))
amount_entry.pack(pady=(0, 20))
amount_entry.bind("<Return>", convert_currency)

# Dropdowns Frame 
dropdown_frame = ctk.CTkFrame(main_card, fg_color="transparent")
dropdown_frame.pack(pady=(0, 25))

# From Currency
from_currency_var = ctk.StringVar(value="USD")
ctk.CTkOptionMenu(dropdown_frame, 
    values=currencies, variable=from_currency_var, 
    width=140, height=40, corner_radius=8, 
    fg_color="#313244", button_color="#45475A", button_hover_color="#585B70").pack(side="left", padx=(0, 40))

# To Currency
to_currency_var = ctk.StringVar(value="INR")
ctk.CTkOptionMenu(dropdown_frame, 
    values=currencies, variable=to_currency_var, 
    width=140, height=40, corner_radius=8, 
    fg_color="#313244", button_color="#45475A", button_hover_color="#585B70").pack(side="left")

# Convert Button (Using a prominent Emerald Green accent)
ctk.CTkButton(main_card, text="Calculate Conversion", command=convert_currency, 
    width=320, height=45, corner_radius=8, 
    fg_color="#10B981", hover_color="#059669", text_color="white", font=("Helvetica", 16, "bold")).pack(pady=(0, 25))

# Results Section
result_path = ctk.CTkLabel(main_card, text="", font=("Helvetica", 16), text_color="#A6ADC8")
result_path.pack(pady=(0, 0))

result_label = ctk.CTkLabel(main_card, text="--", font=("Helvetica", 36, "bold"), text_color="#F9E2AF")
result_label.pack(pady=(0, 5))

result_title = ctk.CTkLabel(main_card, text="", font=("Helvetica", 12), text_color="#89B4FA")
result_title.pack()

app.mainloop()

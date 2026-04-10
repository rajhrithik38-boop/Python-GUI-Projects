"""
WeatherVista – A professional weather forecast app built with tkinter.
Uses Open-Meteo API (free, no API key needed).
Requires: pip install requests pillow
"""

import tkinter as tk
from tkinter import ttk, messagebox
import threading
import json
import math
from datetime import datetime, timedelta
from urllib.request import urlopen, Request
from urllib.parse import quote

# ─── Theme System ────────────────────────────────────────────────────────────
THEMES = {
    "dark": {
        "bg": "#0F1923", "bg2": "#1A2735", "card": "#1E3044", "card2": "#243B53",
        "fg": "#F0F4F8", "fg2": "#9FB3C8", "fg3": "#627D98",
        "primary": "#4FC3F7", "primary2": "#0288D1", "accent": "#FFB74D",
        "success": "#66BB6A", "error": "#EF5350", "border": "#2D4A5E",
        "glass": "#1A273580", "gradient1": "#0F1923", "gradient2": "#1A2735",
        "temp_hot": "#FF7043", "temp_warm": "#FFB74D", "temp_cool": "#4FC3F7",
        "temp_cold": "#42A5F5",
    },
    "light": {
        "bg": "#E8F0FE", "bg2": "#D4E4F7", "card": "#FFFFFF", "card2": "#F0F7FF",
        "fg": "#1A2735", "fg2": "#546E7A", "fg3": "#90A4AE",
        "primary": "#0288D1", "primary2": "#01579B", "accent": "#FF9800",
        "success": "#43A047", "error": "#E53935", "border": "#B0C4DE",
        "glass": "#FFFFFF80", "gradient1": "#E8F0FE", "gradient2": "#D4E4F7",
        "temp_hot": "#E64A19", "temp_warm": "#EF6C00", "temp_cool": "#0277BD",
        "temp_cold": "#01579B",
    },
}

# ─── Weather icons (emoji) ───────────────────────────────────────────────────
WMO_ICONS = {
    0: ("☀️", "Clear sky"), 1: ("🌤️", "Mainly clear"), 2: ("⛅", "Partly cloudy"),
    3: ("☁️", "Overcast"), 45: ("🌫️", "Foggy"), 48: ("🌫️", "Icy fog"),
    51: ("🌦️", "Light drizzle"), 53: ("🌦️", "Drizzle"), 55: ("🌧️", "Dense drizzle"),
    56: ("🌧️", "Freezing drizzle"), 57: ("🌧️", "Heavy freezing drizzle"),
    61: ("🌧️", "Slight rain"), 63: ("🌧️", "Moderate rain"), 65: ("🌧️", "Heavy rain"),
    66: ("🌧️", "Freezing rain"), 67: ("🌧️", "Heavy freezing rain"),
    71: ("🌨️", "Slight snow"), 73: ("🌨️", "Moderate snow"), 75: ("❄️", "Heavy snow"),
    77: ("🌨️", "Snow grains"), 80: ("🌦️", "Slight showers"), 81: ("🌧️", "Moderate showers"),
    82: ("⛈️", "Violent showers"), 85: ("🌨️", "Snow showers"), 86: ("❄️", "Heavy snow showers"),
    95: ("⛈️", "Thunderstorm"), 96: ("⛈️", "Thunderstorm + hail"), 99: ("⛈️", "Severe thunderstorm"),
}

WIND_DIRS = ["N", "NNE", "NE", "ENE", "E", "ESE", "SE", "SSE",
             "S", "SSW", "SW", "WSW", "W", "WNW", "NW", "NNW"]


def wind_direction(deg):
    return WIND_DIRS[round(deg / 22.5) % 16]


def get_icon(code):
    return WMO_ICONS.get(code, ("🌡️", "Unknown"))


def fetch_json(url):
    req = Request(url, headers={"User-Agent": "WeatherVista/1.0"})
    with urlopen(req, timeout=10) as resp:
        return json.loads(resp.read().decode())


def geocode(city):
    url = f"https://geocoding-api.open-meteo.com/v1/search?name={quote(city)}&count=5&language=en"
    data = fetch_json(url)
    return data.get("results", [])


def get_weather(lat, lon):
    url = (
        f"https://api.open-meteo.com/v1/forecast?"
        f"latitude={lat}&longitude={lon}"
        f"&current=temperature_2m,relative_humidity_2m,apparent_temperature,"
        f"weather_code,wind_speed_10m,wind_direction_10m,pressure_msl,uv_index"
        f"&hourly=temperature_2m,weather_code,precipitation_probability,wind_speed_10m"
        f"&daily=weather_code,temperature_2m_max,temperature_2m_min,sunrise,sunset,"
        f"precipitation_sum,precipitation_probability_max,wind_speed_10m_max,uv_index_max"
        f"&timezone=auto&forecast_days=7"
    )
    return fetch_json(url)


# ─── Animated Canvas Widgets ─────────────────────────────────────────────────
class AnimatedCanvas(tk.Canvas):
    """Base for animated weather backgrounds."""
    def __init__(self, parent, t, weather_code=0, **kw):
        super().__init__(parent, highlightthickness=0, **kw)
        self.t = t
        self.weather_code = weather_code
        self.particles = []
        self.frame = 0
        self.init_particles()
        self.animate()

    def init_particles(self):
        w, h = 520, 200
        code = self.weather_code
        if code in (61, 63, 65, 66, 67, 80, 81, 82):  # Rain
            self.particles = [{"x": i * 20 + 10, "y": (i * 37) % h, "speed": 4 + (i % 3) * 2, "len": 8 + (i % 4) * 3} for i in range(25)]
        elif code in (71, 73, 75, 77, 85, 86):  # Snow
            self.particles = [{"x": i * 25, "y": (i * 41) % h, "speed": 1 + (i % 3), "size": 2 + (i % 3), "drift": (i % 5 - 2) * 0.5} for i in range(20)]
        elif code in (0, 1):  # Sunny - rays
            self.particles = [{"angle": i * 30, "speed": 0.3} for i in range(12)]
        elif code in (2, 3):  # Cloudy
            self.particles = [{"x": i * 120, "y": 30 + (i % 3) * 25, "speed": 0.3 + (i % 3) * 0.1} for i in range(5)]

    def animate(self):
        self.delete("anim")
        w = self.winfo_width() or 520
        h = self.winfo_height() or 200
        code = self.weather_code
        self.frame += 1

        if code in (61, 63, 65, 66, 67, 80, 81, 82):  # Rain
            for p in self.particles:
                p["y"] = (p["y"] + p["speed"]) % h
                x, y = p["x"] % w, p["y"]
                self.create_line(x, y, x - 1, y + p["len"], fill=self.t["primary"], width=1, tags="anim")

        elif code in (71, 73, 75, 77, 85, 86):  # Snow
            for p in self.particles:
                p["y"] = (p["y"] + p["speed"]) % h
                p["x"] = (p["x"] + p["drift"] + math.sin(self.frame * 0.05 + p["size"]) * 0.5) % w
                self.create_oval(p["x"] - p["size"], p["y"] - p["size"],
                                 p["x"] + p["size"], p["y"] + p["size"],
                                 fill="#FFFFFF", outline="", tags="anim")

        elif code in (0, 1):  # Sun rays
            cx, cy = w - 80, 60
            for p in self.particles:
                angle = math.radians(p["angle"] + self.frame * p["speed"])
                r1, r2 = 30, 50 + math.sin(self.frame * 0.05 + p["angle"]) * 10
                x1 = cx + r1 * math.cos(angle)
                y1 = cy + r1 * math.sin(angle)
                x2 = cx + r2 * math.cos(angle)
                y2 = cy + r2 * math.sin(angle)
                self.create_line(x1, y1, x2, y2, fill=self.t["accent"], width=2, tags="anim")

        elif code in (2, 3):  # Floating clouds
            for p in self.particles:
                p["x"] = (p["x"] + p["speed"]) % (w + 100)
                x, y = p["x"] - 50, p["y"]
                self.create_oval(x, y, x + 60, y + 25, fill=self.t["fg3"], outline="", tags="anim")
                self.create_oval(x + 15, y - 10, x + 50, y + 15, fill=self.t["fg3"], outline="", tags="anim")

        self.after(50, self.animate)


# ─── Main App ────────────────────────────────────────────────────────────────
class WeatherApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("WeatherVista")
        self.geometry("560x820")
        self.minsize(520, 750)
        self.theme_name = "dark"
        self.t = THEMES[self.theme_name]
        self.configure(bg=self.t["bg"])
        self.weather_data = None
        self.city_name = ""
        self.country = ""
        self.search_results = []
        self.show_search_view()

    def apply_theme(self):
        self.t = THEMES[self.theme_name]
        self.configure(bg=self.t["bg"])

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        self.apply_theme()
        if self.weather_data:
            self.show_weather_view()
        else:
            self.show_search_view()

    def clear(self):
        for w in self.winfo_children():
            w.destroy()

    def make_topbar(self, parent, show_back=False):
        bar = tk.Frame(parent, bg=self.t["bg"])
        bar.pack(fill="x", padx=16, pady=(10, 0))
        if show_back:
            tk.Button(bar, text="← Search", font=("Helvetica", 10), bg=self.t["card"],
                      fg=self.t["fg"], bd=0, padx=10, pady=4, cursor="hand2",
                      activebackground=self.t["card2"], command=self.show_search_view).pack(side="left")
        tk.Label(bar, text="WeatherVista", font=("Helvetica", 14, "bold"),
                 fg=self.t["primary"], bg=self.t["bg"]).pack(side="left", padx=8)
        icon = "☀️" if self.theme_name == "dark" else "🌙"
        tk.Button(bar, text=icon, font=("Segoe UI Emoji", 14), bg=self.t["card"],
                  fg=self.t["fg"], bd=0, padx=8, pady=2, cursor="hand2",
                  activebackground=self.t["card2"], command=self.toggle_theme).pack(side="right")

    # ── Search View ───────────────────────────────────────────────────────
    def show_search_view(self):
        self.clear()
        t = self.t
        self.make_topbar(self)

        center = tk.Frame(self, bg=t["bg"])
        center.pack(expand=True, fill="both")

        tk.Label(center, text="🌍", font=("Segoe UI Emoji", 56), bg=t["bg"]).pack(pady=(30, 4))
        tk.Label(center, text="Weather Forecast", font=("Helvetica", 28, "bold"),
                 fg=t["fg"], bg=t["bg"]).pack()
        tk.Label(center, text="Search any city for a 7-day forecast",
                 font=("Helvetica", 12), fg=t["fg2"], bg=t["bg"]).pack(pady=(2, 24))

        search_frame = tk.Frame(center, bg=t["bg"])
        search_frame.pack(padx=40)

        entry_frame = tk.Frame(search_frame, bg=t["card"], highlightthickness=2,
                               highlightbackground=t["border"], highlightcolor=t["primary"])
        entry_frame.pack(fill="x")

        tk.Label(entry_frame, text="🔍", font=("Segoe UI Emoji", 14),
                 bg=t["card"], fg=t["fg3"]).pack(side="left", padx=(12, 4))
        self.search_entry = tk.Entry(entry_frame, font=("Helvetica", 14), width=30,
                                     bg=t["card"], fg=t["fg"], insertbackground=t["fg"],
                                     bd=0, highlightthickness=0)
        self.search_entry.pack(side="left", ipady=10, padx=4, fill="x", expand=True)
        self.search_entry.bind("<Return>", lambda e: self.do_search())
        self.search_entry.focus()

        tk.Button(entry_frame, text="Search", font=("Helvetica", 11, "bold"),
                  bg=t["primary"], fg=t["bg"], bd=0, padx=16, pady=6, cursor="hand2",
                  activebackground=t["primary2"], command=self.do_search).pack(side="right", padx=6, pady=6)

        self.results_frame = tk.Frame(center, bg=t["bg"])
        self.results_frame.pack(fill="x", padx=40, pady=12)

        self.status_label = tk.Label(center, text="", font=("Helvetica", 11),
                                     fg=t["fg2"], bg=t["bg"])
        self.status_label.pack()

        # Popular cities
        tk.Label(center, text="Popular Cities", font=("Helvetica", 11, "bold"),
                 fg=t["fg3"], bg=t["bg"]).pack(pady=(20, 8))
        pop_frame = tk.Frame(center, bg=t["bg"])
        pop_frame.pack()
        for city in ["London", "New York", "Tokyo", "Paris", "Sydney", "Dubai"]:
            b = tk.Button(pop_frame, text=city, font=("Helvetica", 10),
                          bg=t["card"], fg=t["fg2"], bd=0, padx=12, pady=6, cursor="hand2",
                          activebackground=t["card2"],
                          highlightthickness=1, highlightbackground=t["border"],
                          command=lambda c=city: self.quick_search(c))
            b.pack(side="left", padx=3, pady=2)

    def quick_search(self, city):
        self.search_entry.delete(0, "end")
        self.search_entry.insert(0, city)
        self.do_search()

    def do_search(self):
        query = self.search_entry.get().strip()
        if not query:
            return
        self.status_label.config(text="Searching...")
        for w in self.results_frame.winfo_children():
            w.destroy()
        threading.Thread(target=self._search_thread, args=(query,), daemon=True).start()

    def _search_thread(self, query):
        try:
            results = geocode(query)
            self.after(0, lambda: self._show_results(results))
        except Exception as e:
            self.after(0, lambda: self.status_label.config(text=f"Error: {e}"))

    def _show_results(self, results):
        self.status_label.config(text="")
        for w in self.results_frame.winfo_children():
            w.destroy()
        if not results:
            self.status_label.config(text="No cities found. Try another search.")
            return
        t = self.t
        for r in results[:5]:
            name = r.get("name", "")
            country = r.get("country", "")
            admin = r.get("admin1", "")
            label = f"📍 {name}, {admin}, {country}" if admin else f"📍 {name}, {country}"
            btn = tk.Button(self.results_frame, text=label, font=("Helvetica", 12),
                            bg=t["card"], fg=t["fg"], bd=0, padx=14, pady=8, anchor="w",
                            cursor="hand2", activebackground=t["card2"],
                            highlightthickness=1, highlightbackground=t["border"],
                            command=lambda res=r: self.select_city(res))
            btn.pack(fill="x", pady=2)

    def select_city(self, result):
        self.city_name = result["name"]
        self.country = result.get("country", "")
        lat, lon = result["latitude"], result["longitude"]
        self.status_label.config(text="Loading weather data...")
        threading.Thread(target=self._weather_thread, args=(lat, lon), daemon=True).start()

    def _weather_thread(self, lat, lon):
        try:
            data = get_weather(lat, lon)
            self.after(0, lambda: self._on_weather(data))
        except Exception as e:
            self.after(0, lambda: self.status_label.config(text=f"Error: {e}"))

    def _on_weather(self, data):
        self.weather_data = data
        self.show_weather_view()

    # ── Weather View ──────────────────────────────────────────────────────
    def show_weather_view(self):
        self.clear()
        t = self.t
        d = self.weather_data
        cur = d["current"]
        daily = d["daily"]
        hourly = d["hourly"]

        self.make_topbar(self, show_back=True)

        # Scrollable container
        container = tk.Frame(self, bg=t["bg"])
        container.pack(fill="both", expand=True)
        canvas = tk.Canvas(container, bg=t["bg"], highlightthickness=0)
        vsb = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        scroll = tk.Frame(canvas, bg=t["bg"])
        scroll.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scroll, anchor="nw")
        canvas.configure(yscrollcommand=vsb.set)

        # Mouse wheel scrolling
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)
        canvas.bind_all("<Button-4>", lambda e: canvas.yview_scroll(-3, "units"))
        canvas.bind_all("<Button-5>", lambda e: canvas.yview_scroll(3, "units"))

        def update_scroll_width(event):
            canvas.itemconfig(canvas.find_withtag("all")[0], width=event.width)
        canvas.bind("<Configure>", update_scroll_width)

        canvas.pack(side="left", fill="both", expand=True)
        vsb.pack(side="right", fill="y")

        weather_code = cur.get("weather_code", 0)
        icon_emoji, desc = get_icon(weather_code)

        # ── Current Weather Hero ──
        hero = tk.Frame(scroll, bg=t["card"], highlightthickness=0)
        hero.pack(fill="x", padx=16, pady=(10, 8))

        # Animated background
        anim_canvas = AnimatedCanvas(hero, t, weather_code, bg=t["card"], height=180)
        anim_canvas.pack(fill="x")

        # Overlay info on canvas
        anim_canvas.create_text(20, 20, text=f"📍 {self.city_name}, {self.country}",
                                font=("Helvetica", 13), fill=t["fg2"], anchor="nw")
        temp = cur.get("temperature_2m", 0)
        anim_canvas.create_text(20, 50, text=f"{temp:.0f}°",
                                font=("Helvetica", 56, "bold"), fill=t["fg"], anchor="nw")
        anim_canvas.create_text(20, 125, text=f"{icon_emoji} {desc}",
                                font=("Segoe UI Emoji", 16), fill=t["fg2"], anchor="nw")
        feels = cur.get("apparent_temperature", temp)
        anim_canvas.create_text(20, 155, text=f"Feels like {feels:.0f}°",
                                font=("Helvetica", 11), fill=t["fg3"], anchor="nw")

        now = datetime.now()
        anim_canvas.create_text(490, 20, text=now.strftime("%A, %b %d  %H:%M"),
                                font=("Helvetica", 11), fill=t["fg3"], anchor="ne")
        anim_canvas.create_text(490, 80, text=icon_emoji,
                                font=("Segoe UI Emoji", 48), anchor="ne")

        # ── Weather Details Grid ──
        details_frame = tk.Frame(scroll, bg=t["bg"])
        details_frame.pack(fill="x", padx=16, pady=(0, 8))

        details = [
            ("💧", "Humidity", f"{cur.get('relative_humidity_2m', 0)}%"),
            ("💨", "Wind", f"{cur.get('wind_speed_10m', 0):.0f} km/h {wind_direction(cur.get('wind_direction_10m', 0))}"),
            ("🌡️", "Pressure", f"{cur.get('pressure_msl', 0):.0f} hPa"),
            ("☀️", "UV Index", f"{cur.get('uv_index', 0):.1f}"),
            ("🌅", "Sunrise", self._parse_time(daily.get("sunrise", [""])[0])),
            ("🌇", "Sunset", self._parse_time(daily.get("sunset", [""])[0])),
        ]

        for i, (icon, label, value) in enumerate(details):
            row, col = divmod(i, 3)
            card = tk.Frame(details_frame, bg=t["card"], highlightthickness=1,
                            highlightbackground=t["border"])
            card.grid(row=row, column=col, padx=3, pady=3, sticky="nsew", ipadx=6, ipady=8)
            details_frame.columnconfigure(col, weight=1)
            tk.Label(card, text=icon, font=("Segoe UI Emoji", 16), bg=t["card"]).pack()
            tk.Label(card, text=label, font=("Helvetica", 9), fg=t["fg3"], bg=t["card"]).pack()
            tk.Label(card, text=value, font=("Helvetica", 11, "bold"), fg=t["fg"], bg=t["card"]).pack()

        # ── Hourly Forecast (next 24h) ──
        tk.Label(scroll, text="Hourly Forecast", font=("Helvetica", 14, "bold"),
                 fg=t["fg"], bg=t["bg"], anchor="w").pack(fill="x", padx=20, pady=(8, 4))

        hourly_outer = tk.Frame(scroll, bg=t["bg"])
        hourly_outer.pack(fill="x", padx=16, pady=(0, 8))
        h_canvas = tk.Canvas(hourly_outer, bg=t["card"], height=110, highlightthickness=1,
                             highlightbackground=t["border"])
        h_scroll = tk.Scrollbar(hourly_outer, orient="horizontal", command=h_canvas.xview)
        h_inner = tk.Frame(h_canvas, bg=t["card"])
        h_inner.bind("<Configure>", lambda e: h_canvas.configure(scrollregion=h_canvas.bbox("all")))
        h_canvas.create_window((0, 0), window=h_inner, anchor="nw")
        h_canvas.configure(xscrollcommand=h_scroll.set)
        h_canvas.pack(fill="x")
        h_scroll.pack(fill="x")

        now_hour = now.hour
        for i in range(24):
            idx = now_hour + i
            if idx >= len(hourly["time"]):
                break
            htime = hourly["time"][idx]
            htemp = hourly["temperature_2m"][idx]
            hcode = hourly["weather_code"][idx]
            hrain = hourly.get("precipitation_probability", [0] * 200)[idx]
            hicon, _ = get_icon(hcode)

            col = tk.Frame(h_inner, bg=t["card"], padx=8, pady=6)
            col.pack(side="left")
            hour_str = datetime.fromisoformat(htime).strftime("%H:%M") if i > 0 else "Now"
            tk.Label(col, text=hour_str, font=("Helvetica", 9), fg=t["fg3"], bg=t["card"]).pack()
            tk.Label(col, text=hicon, font=("Segoe UI Emoji", 18), bg=t["card"]).pack()
            tk.Label(col, text=f"{htemp:.0f}°", font=("Helvetica", 12, "bold"),
                     fg=t["fg"], bg=t["card"]).pack()
            if hrain and hrain > 0:
                tk.Label(col, text=f"💧{hrain}%", font=("Helvetica", 8),
                         fg=t["primary"], bg=t["card"]).pack()

        # ── 7-Day Forecast ──
        tk.Label(scroll, text="7-Day Forecast", font=("Helvetica", 14, "bold"),
                 fg=t["fg"], bg=t["bg"], anchor="w").pack(fill="x", padx=20, pady=(8, 4))

        days_frame = tk.Frame(scroll, bg=t["bg"])
        days_frame.pack(fill="x", padx=16, pady=(0, 12))

        temp_maxes = daily["temperature_2m_max"]
        temp_mins = daily["temperature_2m_min"]
        global_max = max(temp_maxes)
        global_min = min(temp_mins)
        temp_range = global_max - global_min if global_max != global_min else 1

        for i in range(7):
            date_str = daily["time"][i]
            dt = datetime.fromisoformat(date_str)
            day_name = "Today" if i == 0 else ("Tomorrow" if i == 1 else dt.strftime("%A"))
            date_label = dt.strftime("%b %d")
            code = daily["weather_code"][i]
            d_icon, d_desc = get_icon(code)
            t_max = temp_maxes[i]
            t_min = temp_mins[i]
            rain = daily.get("precipitation_probability_max", [0] * 7)[i] or 0
            precip = daily.get("precipitation_sum", [0] * 7)[i] or 0
            wind = daily.get("wind_speed_10m_max", [0] * 7)[i] or 0
            uv = daily.get("uv_index_max", [0] * 7)[i] or 0

            card = tk.Frame(days_frame, bg=t["card"], highlightthickness=1,
                            highlightbackground=t["border"])
            card.pack(fill="x", pady=2, ipady=4)

            # Day info
            left = tk.Frame(card, bg=t["card"])
            left.pack(side="left", padx=(12, 0), pady=4)
            tk.Label(left, text=day_name, font=("Helvetica", 12, "bold"),
                     fg=t["fg"], bg=t["card"], width=10, anchor="w").pack(anchor="w")
            tk.Label(left, text=date_label, font=("Helvetica", 9),
                     fg=t["fg3"], bg=t["card"], anchor="w").pack(anchor="w")

            # Icon
            tk.Label(card, text=d_icon, font=("Segoe UI Emoji", 22),
                     bg=t["card"]).pack(side="left", padx=4)

            # Rain chance
            rain_frame = tk.Frame(card, bg=t["card"])
            rain_frame.pack(side="left", padx=4)
            if rain > 0:
                tk.Label(rain_frame, text=f"💧{rain}%", font=("Helvetica", 9),
                         fg=t["primary"], bg=t["card"]).pack()
            if precip > 0:
                tk.Label(rain_frame, text=f"{precip:.1f}mm", font=("Helvetica", 8),
                         fg=t["fg3"], bg=t["card"]).pack()

            # Temperature bar
            right = tk.Frame(card, bg=t["card"])
            right.pack(side="right", padx=12, pady=6)

            temp_row = tk.Frame(right, bg=t["card"])
            temp_row.pack()
            tk.Label(temp_row, text=f"{t_min:.0f}°", font=("Helvetica", 11),
                     fg=t["temp_cool"], bg=t["card"], width=4, anchor="e").pack(side="left")

            # Mini temp range bar
            bar_frame = tk.Frame(temp_row, bg=t["border"], width=80, height=6)
            bar_frame.pack(side="left", padx=6)
            bar_frame.pack_propagate(False)
            start_pct = (t_min - global_min) / temp_range
            end_pct = (t_max - global_min) / temp_range
            bar_w = int((end_pct - start_pct) * 80)
            bar_x = int(start_pct * 80)
            bar = tk.Frame(bar_frame, bg=t["accent"], height=6, width=max(bar_w, 4))
            bar.place(x=bar_x, y=0, height=6)

            tk.Label(temp_row, text=f"{t_max:.0f}°", font=("Helvetica", 11, "bold"),
                     fg=t["temp_warm"], bg=t["card"], width=4, anchor="w").pack(side="left")

            # Extra stats
            extras = tk.Frame(right, bg=t["card"])
            extras.pack()
            tk.Label(extras, text=f"💨{wind:.0f} ", font=("Helvetica", 8),
                     fg=t["fg3"], bg=t["card"]).pack(side="left")
            tk.Label(extras, text=f"UV {uv:.0f}", font=("Helvetica", 8),
                     fg=t["fg3"], bg=t["card"]).pack(side="left")

        # ── Footer ──
        tk.Label(scroll, text="Powered by Open-Meteo API · Free & Open Source",
                 font=("Helvetica", 9), fg=t["fg3"], bg=t["bg"]).pack(pady=(4, 16))

    def _parse_time(self, iso_str):
        if not iso_str:
            return "--"
        try:
            return datetime.fromisoformat(iso_str).strftime("%H:%M")
        except:
            return iso_str


if __name__ == "__main__":
    app = WeatherApp()
    app.mainloop()

"""
ظ…ظ†ط¸ظˆظ…ط© ط¥ط¯ط§ط±ط© ط¹ظ†ط§ط¨ط± ط§ظ„ط¯ط¬ط§ط¬ ط§ظ„ظ„ط§ط­ظ… â€” ط§ظ„ظ†ط³ط®ط© ط§ظ„ظ…ط·ظˆط±ط© 4.5
Poultry Farm Management System â€” Enhanced v4.5
SQLite + Tkinter/ttkbootstrap + Matplotlib â€” ظٹط¹ظ…ظ„ ط¹ظ„ظ‰ Windows ط¨ط¯ظˆظ† ط¥ظ†طھط±ظ†طھ
ط§ظ„طھط­ط¯ظٹط«: ط¥ط¹ط¯ط§ط¯ط§طھ ط´ط§ظ…ظ„ط© (ط¹ظ…ظ„ط©طŒ ط¹ظ†ظˆط§ظ†طŒ ظ‡ظˆط§طھظپ) ظˆط­ط°ظپ ط¹ظ†ط§ط¨ط± ظ…ط¨ط§ط´ط± ط¯ظٹظ†ط§ظ…ظٹظƒظٹ
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
import shutil
import textwrap
import hashlib
import subprocess
import urllib.parse
import urllib.request
from datetime import datetime, date, timedelta

# â”€â”€ ط¯ط¹ظ… ط§ظ„ظ…ط¸ظ‡ط± ط§ظ„ط¹طµط±ظٹ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
try:
    import ttkbootstrap as ttkb
    from ttkbootstrap.constants import *
    WindowBase = ttkb.Window
    ToplevelBase = ttkb.Toplevel
    HAS_TTKB = True
except ImportError:
    WindowBase = tk.Tk
    ToplevelBase = tk.Toplevel
    HAS_TTKB = False

# â”€â”€ ظ…ظƒظˆظ†ط§طھ ظˆط§ط¬ظ‡ط© ط°ظƒظٹط© طھط¯ط¹ظ… ط§ظ„طھظ†ط³ظٹظ‚ ط§ظ„ط­ط¯ظٹط« ظˆط§ظ„ظˆط¶ط¹ ط§ظ„ظ„ظٹظ„ظٹ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
class UIFrame(ttkb.Frame if HAS_TTKB else tk.Frame):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'pady', 'padx', 'relief', 'bd', 'highlightbackground', 'highlightthickness']: kwargs.pop(k, None)
        super().__init__(master, **kwargs)

class UILabel(ttkb.Label if HAS_TTKB else tk.Label):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'activebackground', 'activeforeground', 'relief', 'bd', 'padx', 'pady']: kwargs.pop(k, None)
        super().__init__(master, **kwargs)

class UIButton(ttkb.Button if HAS_TTKB else tk.Button):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'activebackground', 'activeforeground', 'relief', 'bd', 'font', 'padx', 'pady']: kwargs.pop(k, None)
            txt = kwargs.get('text', '')
            if 'ط­ط°ظپ' in txt or 'ًں—‘' in txt: kwargs.setdefault('bootstyle', 'danger')
            elif 'ط¥ظ„ط؛ط§ط،' in txt: kwargs.setdefault('bootstyle', 'secondary')
            elif 'ط­ظپط¸' in txt or 'ط¥ط¶ط§ظپط©' in txt or 'â‍•' in txt: kwargs.setdefault('bootstyle', 'success')
            elif 'طھط¹ط¯ظٹظ„' in txt or 'âœڈï¸ڈ' in txt: kwargs.setdefault('bootstyle', 'warning')
            elif 'PDF' in txt: kwargs.setdefault('bootstyle', 'info')
            else: kwargs.setdefault('bootstyle', 'primary')
        super().__init__(master, **kwargs)

class UIEntry(ttkb.Entry if HAS_TTKB else tk.Entry):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'insertbackground', 'relief', 'bd', 'highlightthickness', 'highlightbackground', 'padx', 'pady']: kwargs.pop(k, None)
        super().__init__(master, **kwargs)

class UILabelFrame(ttkb.Labelframe if HAS_TTKB else tk.LabelFrame):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'pady', 'padx', 'relief', 'bd', 'font', 'labelanchor']: kwargs.pop(k, None)
            kwargs.setdefault('bootstyle', 'primary')
        super().__init__(master, **kwargs)

# â”€â”€ ط¯ط¹ظ… ط§ظ„ط±ط³ظˆظ… ط§ظ„ط¨ظٹط§ظ†ظٹط© ظˆظ…ظƒطھط¨ط§طھ ط§ظ„طھطµط¯ظٹط± â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    matplotlib.rc('font', family='Arial')
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

try:
    from fpdf import FPDF
    HAS_FPDF = True
except ImportError:
    HAS_FPDF = False
"""
ظ…ظ†ط¸ظˆظ…ط© ط¥ط¯ط§ط±ط© ط¹ظ†ط§ط¨ط± ط§ظ„ط¯ط¬ط§ط¬ ط§ظ„ظ„ط§ط­ظ… â€” ط§ظ„ظ†ط³ط®ط© ط§ظ„ظ…ط·ظˆط±ط© 4.5
Poultry Farm Management System â€” Enhanced v4.5
SQLite + Tkinter/ttkbootstrap + Matplotlib â€” ظٹط¹ظ…ظ„ ط¹ظ„ظ‰ Windows ط¨ط¯ظˆظ† ط¥ظ†طھط±ظ†طھ
ط§ظ„طھط­ط¯ظٹط«: ط¥ط¹ط¯ط§ط¯ط§طھ ط´ط§ظ…ظ„ط© (ط¹ظ…ظ„ط©طŒ ط¹ظ†ظˆط§ظ†طŒ ظ‡ظˆط§طھظپ) ظˆط­ط°ظپ ط¹ظ†ط§ط¨ط± ظ…ط¨ط§ط´ط± ط¯ظٹظ†ط§ظ…ظٹظƒظٹ
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
import shutil
import textwrap
import hashlib
import subprocess
import urllib.parse
import urllib.request
from datetime import datetime, date, timedelta

# â”€â”€ ط¯ط¹ظ… ط§ظ„ظ…ط¸ظ‡ط± ط§ظ„ط¹طµط±ظٹ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
try:
    import ttkbootstrap as ttkb
    from ttkbootstrap.constants import *
    WindowBase = ttkb.Window
    ToplevelBase = ttkb.Toplevel
    HAS_TTKB = True
except ImportError:
    WindowBase = tk.Tk
    ToplevelBase = tk.Toplevel
    HAS_TTKB = False

# â”€â”€ ظ…ظƒظˆظ†ط§طھ ظˆط§ط¬ظ‡ط© ط°ظƒظٹط© طھط¯ط¹ظ… ط§ظ„طھظ†ط³ظٹظ‚ ط§ظ„ط­ط¯ظٹط« ظˆط§ظ„ظˆط¶ط¹ ط§ظ„ظ„ظٹظ„ظٹ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
class UIFrame(ttkb.Frame if HAS_TTKB else tk.Frame):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'pady', 'padx', 'relief', 'bd', 'highlightbackground', 'highlightthickness']: kwargs.pop(k, None)
        super().__init__(master, **kwargs)

class UILabel(ttkb.Label if HAS_TTKB else tk.Label):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'activebackground', 'activeforeground', 'relief', 'bd', 'padx', 'pady']: kwargs.pop(k, None)
        super().__init__(master, **kwargs)

class UIButton(ttkb.Button if HAS_TTKB else tk.Button):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'activebackground', 'activeforeground', 'relief', 'bd', 'font', 'padx', 'pady']: kwargs.pop(k, None)
            txt = kwargs.get('text', '')
            if 'ط­ط°ظپ' in txt or 'ًں—‘' in txt: kwargs.setdefault('bootstyle', 'danger')
            elif 'ط¥ظ„ط؛ط§ط،' in txt: kwargs.setdefault('bootstyle', 'secondary')
            elif 'ط­ظپط¸' in txt or 'ط¥ط¶ط§ظپط©' in txt or 'â‍•' in txt: kwargs.setdefault('bootstyle', 'success')
            elif 'طھط¹ط¯ظٹظ„' in txt or 'âœڈï¸ڈ' in txt: kwargs.setdefault('bootstyle', 'warning')
            elif 'PDF' in txt: kwargs.setdefault('bootstyle', 'info')
            else: kwargs.setdefault('bootstyle', 'primary')
        super().__init__(master, **kwargs)

class UIEntry(ttkb.Entry if HAS_TTKB else tk.Entry):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'insertbackground', 'relief', 'bd', 'highlightthickness', 'highlightbackground', 'padx', 'pady']: kwargs.pop(k, None)
        super().__init__(master, **kwargs)

class UILabelFrame(ttkb.Labelframe if HAS_TTKB else tk.LabelFrame):
    def __init__(self, master=None, **kwargs):
        if HAS_TTKB:
            for k in ['bg', 'fg', 'pady', 'padx', 'relief', 'bd', 'font', 'labelanchor']: kwargs.pop(k, None)
            kwargs.setdefault('bootstyle', 'primary')
        super().__init__(master, **kwargs)

# â”€â”€ ط¯ط¹ظ… ط§ظ„ط±ط³ظˆظ… ط§ظ„ط¨ظٹط§ظ†ظٹط© ظˆظ…ظƒطھط¨ط§طھ ط§ظ„طھطµط¯ظٹط± â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
try:
    import matplotlib
    import matplotlib.pyplot as plt
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    from matplotlib.figure import Figure
    matplotlib.rc('font', family='Arial')
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

try:
    from fpdf import FPDF
    HAS_FPDF = True
except ImportError:
    HAS_FPDF = False

try:
    import arabic_reshaper
    from bidi.algorithm import get_display
    HAS_ARABIC = True
except ImportError:
    HAS_ARABIC = False

try:
    import openpyxl
    from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
    HAS_OPENPYXL = True
except ImportError:
    HAS_OPENPYXL = False

# â”€â”€ ط§ظ„ظ…ط³ط§ط± ط§ظ„ط±ط¦ظٹط³ظٹ ظ„ظ„طھط·ط¨ظٹظ‚ â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€â”€
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH  = os.path.join(BASE_DIR, "poultry_data.db")

# -- ألوان التطبيق --
CLR = {
    "bg":       "#f0f2f5",
    "header":   "#1F4E79",
    "nav":      "#2E75B6",
    "white":    "#ffffff",
    "profit":   "#27680a",
    "loss":     "#c00000",
    "warn":     "#bf9000",
    "profit_bg":"#e2efda",
    "loss_bg":  "#fce4d6",
    "warn_bg":  "#fff2cc",
    "info_bg":  "#dce6f1",
    "border":   "#c8d4e0",
    "text":     "#222222",
    "text2":    "#555555",
    "accent":   "#0070c0",
    "daily_bg": "#f0f7ff",
}

# -- Ross 308 --
# -- Ross 308 (Updated from Excel) --
ROSS_DAILY_T = {1: 31.0, 2: 31.0, 3: 31.0, 4: 30.0, 5: 30.0, 6: 30.0, 7: 29.0, 8: 29.0, 9: 29.0, 10: 28.0, 11: 28.0, 12: 28.0, 13: 27.0, 14: 27.0, 15: 27.0, 16: 26.0, 17: 26.0, 18: 26.0, 19: 25.0, 20: 25.0, 21: 25.0, 22: 24.0, 23: 24.0, 24: 24.0, 25: 23.0, 26: 23.0, 27: 23.0, 28: 22.0, 29: 22.0, 30: 22.0, 31: 21.0, 32: 21.0, 33: 21.0, 34: 21.0, 35: 21.0, 36: 20.0, 37: 20.0, 38: 20.0, 39: 20.0, 40: 20.0, 41: 20.0, 42: 20.0, 43: 20.0, 44: 20.0, 45: 20.0, 46: 20.0, 47: 20.0, 48: 20.0, 49: 20.0, 50: 20.0, 51: 20.0, 52: 20.0, 53: 20.0, 54: 20.0, 55: 20.0, 56: 20.0, 57: 20.0, 58: 20.0, 59: 20.0, 60: 20.0, 61: 20.0, 62: 20.0, 63: 20.0, 64: 20.0, 65: 20.0}
ROSS_DAILY_F = {1: 11.0, 2: 13.0, 3: 15.0, 4: 16.0, 5: 20.0, 6: 24.0, 7: 27.0, 8: 30.0, 9: 33.0, 10: 39.0, 11: 45.0, 12: 54.0, 13: 62.0, 14: 68.0, 15: 71.0, 16: 73.0, 17: 75.0, 18: 77.0, 19: 79.0, 20: 81.0, 21: 83.0, 22: 85.0, 23: 87.0, 24: 89.0, 25: 91.0, 26: 93.0, 27: 96.0, 28: 98.0, 29: 100.0, 30: 104.0, 31: 109.0, 32: 112.0, 33: 116.0, 34: 121.0, 35: 123.0, 36: 125.0, 37: 127.0, 38: 129.0, 39: 133.0, 40: 136.0, 41: 139.0, 42: 141.0, 43: 144.0, 44: 148.0, 45: 151.0, 46: 155.0, 47: 159.0, 48: 163.0, 49: 168.0, 50: 172.0, 51: 175.0, 52: 178.0, 53: 182.0, 54: 185.0, 55: 189.0, 56: 192.0, 57: 196.0, 58: 199.0, 59: 203.0, 60: 206.0, 61: 209.0, 62: 213.0, 63: 216.0, 64: 219.0, 65: 222.0}
ROSS_DAILY_W = {1: 20.0, 2: 25.0, 3: 32.0, 4: 38.0, 5: 43.0, 6: 48.0, 7: 53.0, 8: 62.0, 9: 72.0, 10: 86.0, 11: 99.0, 12: 108.0, 13: 114.0, 14: 119.0, 15: 120.0, 16: 124.0, 17: 127.0, 18: 130.0, 19: 133.0, 20: 133.0, 21: 136.0, 22: 140.0, 23: 143.0, 24: 146.0, 25: 149.0, 26: 154.0, 27: 157.0, 28: 160.0, 29: 167.0, 30: 175.0, 31: 183.0, 32: 187.0, 33: 195.0, 34: 198.0, 35: 212.0, 36: 222.0, 37: 232.0, 38: 240.0, 39: 245.0, 40: 255.0, 41: 267.0, 42: 278.0, 43: 282.0, 44: 290.0, 45: 298.0, 46: 312.0, 47: 323.0, 48: 334.0, 49: 342.0, 50: 350.0, 51: 358.0, 52: 366.0, 53: 374.0, 54: 382.0, 55: 390.0, 56: 398.0, 57: 406.0, 58: 414.0, 59: 422.0, 60: 430.0, 61: 438.0, 62: 446.0, 63: 454.0, 64: 462.0, 65: 470.0}
ROSS_DAILY_M = {d: m for d, m in zip(range(1, 66), [0.15, 0.14, 0.13, 0.12, 0.12, 0.11, 0.1, 0.1, 0.09, 0.09, 0.09, 0.09, 0.08, 0.08, 0.08, 0.07, 0.07, 0.07, 0.07, 0.06, 0.06, 0.06, 0.06, 0.06, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05, 0.05])}

FT_TITLE  = ("Arial", 14, "bold")
FT_HEADER = ("Arial", 12, "bold")
FT_BODY   = ("Arial", 11)
FT_SMALL  = ("Arial", 10)
FT_TINY   = ("Arial", 9)

import re as _re

def bind_numeric_entry(entry, allow_float=True, allow_negative=False):
    pattern = r"^-?\d*(\.\d*)?$" if allow_float else r"^-?\d*$"
    if not allow_negative:
        pattern = pattern.replace("-?", "")
    regex = _re.compile(pattern)
    def _validate(proposed):
        if proposed == "": return True
        if allow_float and proposed == ".": return True
        return bool(regex.fullmatch(proposed))
    entry.configure(validate="key", validatecommand=(entry.register(_validate), "%P"))

def bind_date_entry(entry):
    regex = _re.compile(r"^\d{0,4}(-\d{0,2}(-\d{0,2})?)?$")
    def _validate(proposed):
        if proposed == "": return True
        return bool(regex.fullmatch(proposed))
    entry.configure(validate="key", validatecommand=(entry.register(_validate), "%P"))

def center_window(win):
    win.update_idletasks()
    width = win.winfo_width()
    height = win.winfo_height()
    x = (win.winfo_screenwidth() // 2) - (width // 2)
    y = (win.winfo_screenheight() // 2) - (height // 2)
    win.geometry(f'{width}x{height}+{x}+{y}')

def parse_iso_date(value, field_name="التاريخ"):
    value = (value or "").strip()
    if not value:
        raise ValueError(f"{field_name} مطلوب")
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError as exc:
        raise ValueError(f"{field_name} يجب أن يكون بصيغة YYYY-MM-DD") from exc

def fmt_num(n, dec=0):
    try:
        n = float(n) if n else 0
        return f"{int(n):,}" if dec == 0 else f"{n:,.{dec}f}"
    except: return "—"

# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
# ظ…ط¯ظٹط± ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ
# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
class DBManager:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._init_db()

    def get_conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA journal_mode=WAL")
        return conn

    def execute_script(self, script):
        with self.get_conn() as conn:
            conn.executescript(script)

    def fetch_all(self, query, params=()):
        with self.get_conn() as conn:
            rows = conn.execute(query, params).fetchall()
            return [dict(row) for row in rows]

    def fetch_one(self, query, params=()):
        with self.get_conn() as conn:
            row = conn.execute(query, params).fetchone()
            return dict(row) if row else None

    def execute(self, query, params=()):
        with self.get_conn() as conn:
            cursor = conn.execute(query, params)
            conn.commit()
            return cursor.lastrowid

    def get_setting(self, key, default=""):
        row = self.fetch_one("SELECT value FROM system_settings WHERE key=?", (key,))
        return row["value"] if row else default

    def set_setting(self, key, value):
        self.execute(""" INSERT INTO system_settings (key, value) 
            VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value=excluded.value
        """, (key, value))

    def _init_db(self):
        self.execute_script(""" PRAGMA journal_mode=WAL;

        CREATE TABLE IF NOT EXISTS system_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        );

        CREATE TABLE IF NOT EXISTS warehouses (
            id    INTEGER PRIMARY KEY AUTOINCREMENT,
            name  TEXT NOT NULL UNIQUE,
            notes TEXT DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS batches (
            id             INTEGER PRIMARY KEY AUTOINCREMENT,
            warehouse_id   INTEGER NOT NULL REFERENCES warehouses(id),
            batch_num      TEXT    DEFAULT '',
            date_in        TEXT    NOT NULL,
            date_out       TEXT    NOT NULL,
            days           INTEGER DEFAULT 0,
            chicks         INTEGER NOT NULL,
            chick_price    REAL    DEFAULT 0,
            chick_val      REAL    DEFAULT 0,
            feed_qty       REAL    DEFAULT 0,
            feed_val       REAL    DEFAULT 0,
            feed_trans     REAL    DEFAULT 0,
            sawdust_qty    REAL    DEFAULT 0,
            sawdust_val    REAL    DEFAULT 0,
            water_val      REAL    DEFAULT 0,
            gas_qty        REAL    DEFAULT 0,
            gas_val        REAL    DEFAULT 0,
            drugs_val      REAL    DEFAULT 0,
            wh_expenses    REAL    DEFAULT 0,
            house_exp      REAL    DEFAULT 0,
            breeders_pay   REAL    DEFAULT 0,
            qat_pay        REAL    DEFAULT 0,
            rent_val       REAL    DEFAULT 0,
            light_val      REAL    DEFAULT 0,
            sup_wh_pay     REAL    DEFAULT 0,
            sup_co_pay     REAL    DEFAULT 0,
            sup_sale_pay   REAL    DEFAULT 0,
            admin_val      REAL    DEFAULT 0,
            vaccine_pay    REAL    DEFAULT 0,
            delivery_val   REAL    DEFAULT 0,
            mixing_val     REAL    DEFAULT 0,
            wash_val       REAL    DEFAULT 0,
            other_costs    REAL    DEFAULT 0,
            total_cost     REAL    DEFAULT 0,
            cust_qty       INTEGER DEFAULT 0,
            cust_val       REAL    DEFAULT 0,
            mkt_qty        INTEGER DEFAULT 0,
            mkt_val        REAL    DEFAULT 0,
            offal_val      REAL    DEFAULT 0,
            feed_sale      REAL    DEFAULT 0,
            feed_trans_r   REAL    DEFAULT 0,
            drug_return    REAL    DEFAULT 0,
            gas_return     REAL    DEFAULT 0,
            total_rev      REAL    DEFAULT 0,
            total_sold     INTEGER DEFAULT 0,
            total_dead     INTEGER DEFAULT 0,
            mort_rate      REAL    DEFAULT 0,
            avg_weight     REAL    DEFAULT 0,
            fcr            REAL    DEFAULT 0,
            avg_price      REAL    DEFAULT 0,
            net_result     REAL    DEFAULT 0,
            share_pct      REAL    DEFAULT 65,
            share_val      REAL    DEFAULT 0,
            notes          TEXT    DEFAULT '',
            created_at     TEXT,
            consumed_birds INTEGER DEFAULT 0,
            partner_name   TEXT    DEFAULT '',
            feed_sale_qty  REAL    DEFAULT 0,
            feed_trans_r_qty REAL  DEFAULT 0,
            feed_rem_qty   REAL    DEFAULT 0,
            feed_rem_val   REAL    DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS daily_records (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id    INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            rec_date    TEXT    NOT NULL,
            day_num     INTEGER DEFAULT 0,
            temperature REAL    DEFAULT 0,
            dead_count  INTEGER DEFAULT 0,
            feed_kg     REAL    DEFAULT 0,
            water_ltr   REAL    DEFAULT 0,
            notes       TEXT    DEFAULT '',
            UNIQUE(batch_id, rec_date)
        );

        CREATE TABLE IF NOT EXISTS farm_sales (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id  INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            sale_date TEXT    DEFAULT '',
            sale_type TEXT    DEFAULT 'ط¢ط¬ظ„',
            customer  TEXT,
            qty       INTEGER DEFAULT 0,
            price     REAL    DEFAULT 0,
            total_val REAL    DEFAULT 0,
            inv_num   TEXT    DEFAULT '',
            deliv_num TEXT    DEFAULT ''
        );

        CREATE TABLE IF NOT EXISTS market_sales (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id  INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            sale_date TEXT    DEFAULT '',
            office    TEXT,
            qty_sent  INTEGER DEFAULT 0,
            deaths    INTEGER DEFAULT 0,
            qty_sold  INTEGER DEFAULT 0,
            net_val   REAL    DEFAULT 0,
            inv_num   TEXT
        );

        CREATE TABLE IF NOT EXISTS batch_standards (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id    INTEGER NOT NULL UNIQUE REFERENCES batches(id) ON DELETE CASCADE,
            target_fcr  REAL DEFAULT 1.8,
            mort_w1 REAL DEFAULT 0.15, mort_w2 REAL DEFAULT 0.08, mort_w3 REAL DEFAULT 0.06,
            mort_w4 REAL DEFAULT 0.05, mort_w5 REAL DEFAULT 0.05, mort_w6 REAL DEFAULT 0.05,
            mort_w7 REAL DEFAULT 0.05, mort_w8 REAL DEFAULT 0.05,
            feed_w1 REAL DEFAULT 20,  feed_w2 REAL DEFAULT 45,  feed_w3 REAL DEFAULT 80,
            feed_w4 REAL DEFAULT 115, feed_w5 REAL DEFAULT 145, feed_w6 REAL DEFAULT 165,
            feed_w7 REAL DEFAULT 175, feed_w8 REAL DEFAULT 180
        );

        CREATE TABLE IF NOT EXISTS batch_daily_standards (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id    INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            day_num     INTEGER NOT NULL,
            mort_std    REAL DEFAULT 0.05,
            feed_std    REAL DEFAULT 100,
            UNIQUE(batch_id, day_num)
        );

        CREATE TABLE IF NOT EXISTS cost_types (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            code       TEXT    NOT NULL UNIQUE,
            name_ar    TEXT    NOT NULL,
            category   TEXT    DEFAULT 'ط£ط®ط±ظ‰',
            has_qty    INTEGER DEFAULT 0,
            unit       TEXT,
            sort_order INTEGER DEFAULT 99,
            is_active  INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS batch_costs (
            id           INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id     INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            cost_type_id INTEGER NOT NULL REFERENCES cost_types(id),
            qty          REAL    DEFAULT 0,
            amount       REAL    DEFAULT 0,
            notes        TEXT    DEFAULT '',
            UNIQUE(batch_id, cost_type_id)
        );

        CREATE TABLE IF NOT EXISTS revenue_types (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            code       TEXT    NOT NULL UNIQUE,
            name_ar    TEXT    NOT NULL,
            category   TEXT    DEFAULT 'ظ…ط¨ظٹط¹ط§طھ',
            has_qty    INTEGER DEFAULT 0,
            unit       TEXT,
            sort_order INTEGER DEFAULT 99,
            is_active  INTEGER DEFAULT 1
        );

        CREATE TABLE IF NOT EXISTS batch_revenues (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            batch_id        INTEGER NOT NULL REFERENCES batches(id) ON DELETE CASCADE,
            revenue_type_id INTEGER NOT NULL REFERENCES revenue_types(id),
            qty             REAL    DEFAULT 0,
            amount          REAL    DEFAULT 0,
            notes           TEXT    DEFAULT '',
            UNIQUE(batch_id, revenue_type_id)
        );
        """)

        for col_name, col_type in [
            ("fcr",              "REAL DEFAULT 0"),
            ("avg_weight",       "REAL DEFAULT 0"),
            ("batch_num",        "TEXT DEFAULT ''"),
            ("consumed_birds",   "INTEGER DEFAULT 0"),
            ("partner_name",     "TEXT DEFAULT ''"),
            ("feed_sale_qty",    "REAL DEFAULT 0"),
            ("feed_trans_r_qty", "REAL DEFAULT 0"),
            ("feed_rem_qty",     "REAL DEFAULT 0"),
            ("feed_rem_val",     "REAL DEFAULT 0"),
        ]:
            try: self.execute(f"ALTER TABLE batches ADD COLUMN {col_name} {col_type}")
            except: pass

        try: self.execute("ALTER TABLE farm_sales ADD COLUMN sale_type TEXT DEFAULT 'ط¢ط¬ظ„'")
        except: pass
        try: self.execute("ALTER TABLE farm_sales ADD COLUMN sale_date TEXT DEFAULT ''")
        except: pass
        try: self.execute("ALTER TABLE farm_sales ADD COLUMN inv_num TEXT DEFAULT ''")
        except: pass
        try: self.execute("ALTER TABLE farm_sales ADD COLUMN deliv_num TEXT DEFAULT ''")
        except: pass
        try: self.execute("ALTER TABLE market_sales ADD COLUMN sale_date TEXT DEFAULT ''")
        except: pass
        try: self.execute("ALTER TABLE batches ADD COLUMN fiscal_year INTEGER DEFAULT 0")
        except: pass
        try: self.execute("ALTER TABLE warehouses ADD COLUMN capacity INTEGER DEFAULT 0")
        except: pass
        try: self.execute("ALTER TABLE warehouses ADD COLUMN location TEXT DEFAULT ''")
        except: pass
        try: self.execute("ALTER TABLE daily_records ADD COLUMN temperature REAL DEFAULT 0")
        except: pass
        try: self.execute("ALTER TABLE daily_records ADD COLUMN water_ltr REAL DEFAULT 0")
        except: pass

        self._seed_cost_types()
        self._seed_revenue_types()
        self._create_views()

    def _seed_cost_types(self):
        defaults = [
            ("chick_val",    "ط§ظ„ظƒطھط§ظƒظٹطھ",        "ظ…ظˆط§ط¯",   1, "ط­ط¨ط©",      1),
            ("feed_val",     "ط§ظ„ط¹ظ„ظپ",            "ظ…ظˆط§ط¯",   1, "ط·ظ†",       2),
            ("feed_trans",   "ط£ط¬ظˆط± ظ†ظ‚ظ„ ط¹ظ„ظپ",     "ظ†ظ‚ظ„",    0, None,       3),
            ("sawdust_val",  "ط§ظ„ظ†ط´ط§ط±ط©",          "ظ…ظˆط§ط¯",   1, "ظ…آ³",       4),
            ("water_val",    "ط§ظ„ظ…ط§ط،",            "ظ…ط±ط§ظپظ‚",  0, None,       5),
            ("gas_val",      "ط§ظ„ط؛ط§ط²",            "ظ…ط±ط§ظپظ‚",  1, "ط£ط³ط·ظˆط§ظ†ط©",  6),
            ("drugs_val",    "ط¹ظ„ط§ط¬ط§طھ ظˆط£ط¯ظˆظٹط©",    "طµط­ط©",    0, None,       7),
            ("wh_expenses",  "ظ…طµط§ط±ظٹظپ ط¹ظ†ط¨ط±",      "طھط´ط؛ظٹظ„",  0, None,       8),
            ("house_exp",    "ظ…طµط§ط±ظٹظپ ط¨ظٹطھ",       "طھط´ط؛ظٹظ„",  0, None,       9),
            ("breeders_pay", "ط£ط¬ظˆط± ظ…ط±ط¨ظٹظٹظ†",      "ط±ظˆط§طھط¨",  0, None,      10),
            ("qat_pay",      "ظ‚ط§طھ ظ…ط±ط¨ظٹظٹظ†",       "ط±ظˆط§طھط¨",  0, None,      11),
            ("rent_val",     "ط¥ظٹط¬ط§ط± ط¹ظ†ط¨ط±",       "ط¹ظ‚ط§ط±ط§طھ", 0, None,      12),
            ("light_val",    "ط¥ط¶ط§ط،ط© ظˆظƒظ‡ط±ط¨ط§ط،",    "ظ…ط±ط§ظپظ‚",  0, None,      13),
            ("sup_wh_pay",   "ظ…ط´ط±ظپ ط¹ظ†ط¨ط±",        "ط¥ط´ط±ط§ظپ",  0, None,      14),
            ("sup_co_pay",   "ظ…ط´ط±ظپ ط´ط±ظƒط©",        "ط¥ط´ط±ط§ظپ",  0, None,      15),
            ("sup_sale_pay", "ظ…ط´ط±ظپ ط¨ظٹط¹",         "ط¥ط´ط±ط§ظپ",  0, None,      16),
            ("admin_val",    "ط¥ط¯ط§ط±ط© ظˆط­ط³ط§ط¨ط§طھ",    "ط¥ط¯ط§ط±ط©",  0, None,      17),
            ("vaccine_pay",  "ط£ط¬ظˆط± ظ„ظ‚ط§ط­ط§طھ",      "طµط­ط©",    0, None,      18),
            ("delivery_val", "طھظˆطµظٹظ„ ط®ط¯ظ…ط§طھ",      "ط£ط®ط±ظ‰",   0, None,      19),
            ("mixing_val",   "ط­ظ…ط§ظ„ط© ظˆط®ظ„ط·",       "ط£ط®ط±ظ‰",   0, None,      20),
            ("wash_val",     "طھط؛ط³ظٹظ„ ط¹ظ†ط¨ط±",       "ط£ط®ط±ظ‰",   0, None,      21),
            ("other_costs",  "ظ…طµط§ط±ظٹظپ ط£ط®ط±ظ‰",      "ط£ط®ط±ظ‰",   0, None,      22),
        ]
        with self.get_conn() as conn:
            conn.executemany(""" INSERT OR IGNORE INTO cost_types
                    (code, name_ar, category, has_qty, unit, sort_order)
                VALUES (?, ?, ?, ?, ?, ?)
            """, defaults)
            conn.commit()

    def _seed_revenue_types(self):
        defaults = [
            ("offal_val",    "ظ…ط¨ظٹط¹ط§طھ ط°ط¨ظٹظ„",     "ظ…ط¨ظٹط¹ط§طھ",  0, None,  1),
            ("feed_sale",    "ظ…ط¨ظٹط¹ط§طھ ط¹ظ„ظپ",       "ظ…ط¨ظٹط¹ط§طھ",  1, "ظƒظٹط³",  2),
            ("feed_trans_r", "ط¹ظ„ظپ ظ…ظ†ظ‚ظˆظ„ ظ„ط¹ظ†ط§ط¨ط±", "طھط­ظˆظٹظ„",   1, "ظƒظٹط³",  3),
            ("feed_rem_val", "ط¹ظ„ظپ ظ…طھط¨ظ‚ظٹ",        "ظ…ط®ط²ظˆظ†",   1, "ظƒظٹط³",  4),
            ("drug_return",  "ظ…ط±طھط¬ط¹ ط¹ظ„ط§ط¬ط§طھ",     "ظ…ط±طھط¬ط¹ط§طھ", 0, None,  5),
            ("gas_return",   "ظ†ظ‚ظ„ ط؛ط§ط²/ظ†ط´ط§ط±ط©",    "ظ…ط±طھط¬ط¹ط§طھ", 0, None,  6),
        ]
        with self.get_conn() as conn:
            conn.executemany(""" INSERT OR IGNORE INTO revenue_types
                    (code, name_ar, category, has_qty, unit, sort_order)
                VALUES (?, ?, ?, ?, ?, ?)
            """, defaults)
            conn.commit()

    def _create_views(self):
        self.execute_script(""" DROP VIEW IF EXISTS v_batches;
        CREATE VIEW v_batches AS
            SELECT b.*, w.name AS warehouse_name,
                   COALESCE(b.fiscal_year, CAST(strftime('%Y', b.date_in) AS INTEGER)) AS fy
            FROM   batches b
            JOIN   warehouses w ON b.warehouse_id = w.id;

        DROP VIEW IF EXISTS v_batch_costs_summary;
        CREATE VIEW v_batch_costs_summary AS
            SELECT bc.batch_id, ct.code, ct.name_ar, ct.category,
                   ct.has_qty, ct.unit, bc.qty, bc.amount, ct.sort_order
            FROM   batch_costs bc
            JOIN   cost_types ct ON bc.cost_type_id = ct.id;

        DROP VIEW IF EXISTS v_batch_revenues_summary;
        CREATE VIEW v_batch_revenues_summary AS
            SELECT br.batch_id, rt.code, rt.name_ar, rt.category,
                   rt.has_qty, rt.unit, br.qty, br.amount, rt.sort_order
            FROM   batch_revenues br
            JOIN   revenue_types rt ON br.revenue_type_id = rt.id;
        """)

    def get_cost_types(self, active_only=True):
        q = "SELECT * FROM cost_types"
        if active_only: q += " WHERE is_active=1"
        return self.fetch_all(q + " ORDER BY sort_order")

    def get_revenue_types(self, active_only=True):
        q = "SELECT * FROM revenue_types"
        if active_only: q += " WHERE is_active=1"
        return self.fetch_all(q + " ORDER BY sort_order")

    def get_batch_costs(self, batch_id):
        rows = self.fetch_all(""" SELECT ct.code, ct.name_ar, ct.category, ct.has_qty, ct.unit,
                   COALESCE(bc.qty, 0) AS qty,
                   COALESCE(bc.amount, 0) AS amount
            FROM   cost_types ct
            LEFT JOIN batch_costs bc
                   ON bc.cost_type_id = ct.id AND bc.batch_id = ?
            WHERE  ct.is_active = 1
            ORDER BY ct.sort_order
        """, (batch_id,))
        return {r["code"]: dict(r) for r in rows}

    def get_batch_revenues(self, batch_id):
        rows = self.fetch_all(""" SELECT rt.code, rt.name_ar, rt.category, rt.has_qty, rt.unit,
                   COALESCE(br.qty, 0) AS qty,
                   COALESCE(br.amount, 0) AS amount
            FROM   revenue_types rt
            LEFT JOIN batch_revenues br
                   ON br.revenue_type_id = rt.id AND br.batch_id = ?
            WHERE  rt.is_active = 1
            ORDER BY rt.sort_order
        """, (batch_id,))
        return {r["code"]: dict(r) for r in rows}

    def save_batch_costs(self, batch_id, costs_dict, conn=None):
        owns_conn = conn is None
        if owns_conn:
            with self.get_conn() as local_conn:
                self.save_batch_costs(batch_id, costs_dict, conn=local_conn)
                local_conn.commit()
            return

        for code, data in costs_dict.items():
            amount = float(data.get("amount") or 0)
            qty    = float(data.get("qty") or 0)
            ct = conn.execute("SELECT id FROM cost_types WHERE code=?", (code,)).fetchone()
            if not ct: continue
            if amount == 0 and qty == 0:
                conn.execute("DELETE FROM batch_costs WHERE batch_id=? AND cost_type_id=?", (batch_id, ct["id"]))
            else:
                conn.execute(""" INSERT INTO batch_costs (batch_id, cost_type_id, qty, amount)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(batch_id, cost_type_id)
                    DO UPDATE SET qty=excluded.qty, amount=excluded.amount
                """, (batch_id, ct["id"], qty, amount))

    def save_batch_revenues(self, batch_id, revenues_dict, conn=None):
        owns_conn = conn is None
        if owns_conn:
            with self.get_conn() as local_conn:
                self.save_batch_revenues(batch_id, revenues_dict, conn=local_conn)
                local_conn.commit()
            return

        for code, data in revenues_dict.items():
            amount = float(data.get("amount") or 0)
            qty    = float(data.get("qty") or 0)
            rt = conn.execute("SELECT id FROM revenue_types WHERE code=?", (code,)).fetchone()
            if not rt: continue
            if amount == 0 and qty == 0:
                conn.execute("DELETE FROM batch_revenues WHERE batch_id=? AND revenue_type_id=?", (batch_id, rt["id"]))
            else:
                conn.execute(""" INSERT INTO batch_revenues (batch_id, revenue_type_id, qty, amount)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT(batch_id, revenue_type_id)
                    DO UPDATE SET qty=excluded.qty, amount=excluded.amount
                """, (batch_id, rt["id"], qty, amount))

    def add_cost_type(self, code, name_ar, category="ط£ط®ط±ظ‰", has_qty=False, unit=None):
        max_sort = self.fetch_one("SELECT COALESCE(MAX(sort_order),0)+1 AS s FROM cost_types")["s"]
        return self.execute(""" INSERT OR IGNORE INTO cost_types
                (code, name_ar, category, has_qty, unit, sort_order)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (code, name_ar, category, int(has_qty), unit, max_sort))

    def add_revenue_type(self, code, name_ar, category="ظ…ط¨ظٹط¹ط§طھ", has_qty=False, unit=None):
        max_sort = self.fetch_one("SELECT COALESCE(MAX(sort_order),0)+1 AS s FROM revenue_types")["s"]
        return self.execute(""" INSERT OR IGNORE INTO revenue_types
                (code, name_ar, category, has_qty, unit, sort_order)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (code, name_ar, category, int(has_qty), unit, max_sort))

db = DBManager(DB_PATH)

# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
# ظ†ط¸ط§ظ… ط§ظ„ط­ظ…ط§ظٹط© ظˆط§ظ„طھظپط¹ظٹظ„ (Licensing System)
# â•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گâ•گ
SECRET_SALT = "POULTRY_PROTECTION_2026_V1"

class LicenseManager:
    @staticmethod
    def get_hwid():
        """ط§ط³طھط®ط±ط§ط¬ ظ…ط¹ط±ظپ ظپط±ظٹط¯ ظ„ظ„ط¬ظ‡ط§ط² ط¨ظ†ط§ط،ظ‹ ط¹ظ„ظ‰ ط§ظ„ظ…ط¹ط§ظ„ط¬ ظˆط§ظ„ظ‚ط±طµ ط§ظ„طµظ„ط¨"""
        try:
            # ظ…ط­ط§ظˆظ„ط© ط¬ظ„ط¨ ط§ظ„ط±ظ‚ظ… ط§ظ„طھط³ظ„ط³ظ„ظٹ ظ„ظ„ظ…ط¹ط§ظ„ط¬
            cpu = subprocess.check_output("wmic cpu get processorid", shell=True).decode().split('\n')[1].strip()
            # ظ…ط­ط§ظˆظ„ط© ط¬ظ„ط¨ ط§ظ„ط±ظ‚ظ… ط§ظ„طھط³ظ„ط³ظ„ظٹ ظ„ظ„ظˆط­ط© ط§ظ„ط£ظ… ط£ظˆ ط§ظ„ظ‚ط±طµ
            board = subprocess.check_output("wmic baseboard get serialnumber", shell=True).decode().split('\n')[1].strip()
            if not board: # fallback to disk
                 board = subprocess.check_output("wmic diskdrive get serialnumber", shell=True).decode().split('\n')[1].strip()
            
            raw_id = f"{cpu}-{board}"
            return hashlib.sha256(raw_id.encode()).hexdigest()[:16].upper()
        except:
            # ظپظٹ ط­ط§ظ„ ط§ظ„ظپط´ظ„ ظ†ط³طھط®ط¯ظ… ط§ط³ظ… ط§ظ„ظ…ط³طھط®ط¯ظ… ظˆط§ط³ظ… ط§ظ„ط¬ظ‡ط§ط² ظƒط¨ط¯ظٹظ„ ط¶ط¹ظٹظپ
            alt_id = f"{os.getlogin()}-{os.getenv('COMPUTERNAME')}"
            return hashlib.sha256(alt_id.encode()).hexdigest()[:16].upper()

    @staticmethod
    def generate_key(hwid):
        """طھظˆظ„ظٹط¯ ظƒظˆط¯ ط§ظ„طھظپط¹ظٹظ„ ط¨ظ†ط§ط،ظ‹ ط¹ظ„ظ‰ ظ‡ظˆظٹط© ط§ظ„ط¬ظ‡ط§ط² ظˆط§ظ„ظ…ظپطھط§ط­ ط§ظ„ط³ط±ظٹ"""
        return hashlib.sha256((hwid + SECRET_SALT).encode()).hexdigest()[:12].upper()

    @staticmethod
    def check_license():
        """ط§ظ„طھط­ظ‚ظ‚ ظ…ظ† ط­ط§ظ„ط© ط§ظ„طھط±ط®ظٹطµ (ظپطھط±ط© طھط¬ط±ظٹط¨ظٹط© ط£ظˆ طھظپط¹ظٹظ„)"""
        # 1. ط§ظ„طھظپط¹ظٹظ„ ط§ظ„ظƒط§ظ…ظ„
        stored_key = db.get_setting("activation_key", "")
        hwid = LicenseManager.get_hwid()
        expected_key = LicenseManager.generate_key(hwid)
        
        if stored_key == expected_key:
            # طھط­ظ‚ظ‚ ظ…ظ† طھط§ط±ظٹط® ط§ظ„ط§ظ†طھظ‡ط§ط، (ط³ظ†ط© ظˆط§ط­ط¯ط©)
            activation_date_str = db.get_setting("activation_date", "")
            if activation_date_str:
                act_date = datetime.strptime(activation_date_str, "%Y-%m-%d").date()
                if date.today() <= act_date + timedelta(days=365):
                    return "ACTIVE", None
                else:
                    return "EXPIRED", hwid
            return "ACTIVE", None # ط¥ط°ط§ ظ„ظ… ظٹظˆط¬ط¯ طھط§ط±ظٹط®طŒ ظ†ط¹طھط¨ط±ظ‡ ظ…ظپط¹ظ„ط§ظ‹ ظ„ظ„ط£ظ…ط§ظ† (ط£ظˆ ظٹظ…ظƒظ† طھط¹ظٹظٹظ†ظ‡ ط§ظ„ط¢ظ†)

        # 2. ظپطھط±ط© ط§ظ„طھط¬ط±ط¨ط© (ط£ط³ط¨ظˆط¹ ظˆط§ط­ط¯)
        install_date_str = db.get_setting("install_date", "")
        if not install_date_str:
            install_date_str = date.today().isoformat()
            db.set_setting("install_date", install_date_str)
        
        install_date = datetime.strptime(install_date_str, "%Y-%m-%d").date()
        days_passed = (date.today() - install_date).days
        
        if days_passed <= 7:
            return "TRIAL", 7 - days_passed
        
        return "REQUIRED", hwid

class ActivationWindow(ToplevelBase):
    def __init__(self, master, hwid, status="REQUIRED"):
        super().__init__(master)
        self.title("طھظ†ط´ظٹط· ط§ظ„ظ†ط³ط®ط© - ظ†ط¸ط§ظ… ط¥ط¯ط§ط±ط© ط§ظ„ط¯ظˆط§ط¬ظ†")
        self.geometry("500x400")
        center_window(self)
        self.hwid = hwid
        self.status = status
        self.success = False
        self.grab_set()
        self._build()

    def _build(self):
        # Header
        hdr = UIFrame(self, bg=CLR["header"], pady=15)
        hdr.pack(fill="x")
        title = "ط·ظ„ط¨ طھظپط¹ظٹظ„ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬" if self.status != "EXPIRED" else "ط§ظ†طھظ‡طھ طµظ„ط§ط­ظٹط© ط§ظ„ظ†ط³ط®ط©"
        UILabel(hdr, text=title, font=FT_TITLE, bg=CLR["header"], fg="white").pack()

        main = UIFrame(self, padding=20)
        main.pack(fill="both", expand=True)

        if self.status == "TRIAL":
            UILabel(main, text="ط§ظ†طھظ‡طھ ط§ظ„ظپطھط±ط© ط§ظ„طھط¬ط±ظٹط¨ظٹط© (7 ط£ظٹط§ظ…).", font=FT_BODY, fg=CLR["loss"]).pack(pady=5)
        elif self.status == "EXPIRED":
            UILabel(main, text="ط§ظ†طھظ‡ظ‰ طھط±ط®ظٹطµ ط§ظ„ط³ظ†ط© ط§ظ„ظˆط§ط­ط¯ط©. ظٹط±ط¬ظ‰ ط§ظ„طھط¬ط¯ظٹط¯.", font=FT_BODY, fg=CLR["loss"]).pack(pady=5)
        
        UILabel(main, text="ظٹط±ط¬ظ‰ ط¥ط±ط³ط§ظ„ ظƒظˆط¯ ط§ظ„ط¬ظ‡ط§ط² ظ„ظ„ظ…ط§ظ„ظƒ ظ„ظ„ط­طµظˆظ„ ط¹ظ„ظ‰ ط§ظ„طھظپط¹ظٹظ„:", font=FT_SMALL).pack(pady=(10,0))
        
        # HWID Display
        hwid_frame = UIFrame(main, relief="solid", borderwidth=1, padding=10)
        hwid_frame.pack(fill="x", pady=10)
        e_hwid = UIEntry(hwid_frame, font=("Courier", 12, "bold"), justify="center")
        e_hwid.insert(0, self.hwid)
        e_hwid.configure(state="readonly")
        e_hwid.pack(fill="x")

        # Key Entry
        UILabel(main, text="ط£ط¯ط®ظ„ ظƒظˆط¯ ط§ظ„طھظپط¹ظٹظ„ ظ‡ظ†ط§:", font=FT_HEADER).pack(pady=(15,0))
        self.v_key = tk.StringVar()
        self.e_key = UIEntry(main, textvariable=self.v_key, font=("Arial", 14), justify="center", width=20)
        self.e_key.pack(pady=10)
        self.e_key.focus_set()

        # Buttons
        btn_frm = UIFrame(main)
        btn_frm.pack(fill="x", pady=20)
        
        UIButton(btn_frm, text="âœ… طھظپط¹ظٹظ„ ط§ظ„ط¢ظ†", command=self._activate, bootstyle="success", width=15).pack(side="right", padx=5)
        UIButton(btn_frm, text="â‌Œ ط¥ط؛ظ„ط§ظ‚", command=self.destroy, bootstyle="secondary", width=10).pack(side="left", padx=5)

    def _activate(self):
        key = self.v_key.get().strip().upper()
        expected = LicenseManager.generate_key(self.hwid)
        
        if key == expected:
            db.set_setting("activation_key", key)
            db.set_setting("activation_date", date.today().isoformat())
            messagebox.showinfo("ظ†ط¬ط§ط­", "طھظ… طھظپط¹ظٹظ„ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬ ط¨ظ†ط¬ط§ط­ ظ„ظ…ط¯ط© ط³ظ†ط© ظƒط§ظ…ظ„ط©!\nظٹط±ط¬ظ‰ ط¥ط¹ط§ط¯ط© طھط´ط؛ظٹظ„ ط§ظ„ط¨ط±ظ†ط§ظ…ط¬.", parent=self)
            self.success = True
            self.destroy()
        else:
            messagebox.showerror("ط®ط·ط£", "ظƒظˆط¯ ط§ظ„طھظپط¹ظٹظ„ ط؛ظٹط± طµط­ظٹط­. ظٹط±ط¬ظ‰ ط§ظ„طھط£ظƒط¯ ظ…ظ† ط§ظ„ظƒظˆط¯ ظˆط§ظ„ظ…ط­ط§ظˆظ„ط© ظ…ط±ط© ط£ط®ط±ظ‰.", parent=self)

def check_and_run():
    # ط§ظ„طھط­ظ‚ظ‚ ظ…ظ† ط§ظ„طھط±ط®ظٹطµ ظ‚ط¨ظ„ ظپطھط­ ط§ظ„ظ†ط§ظپط°ط© ط§ظ„ط±ط¦ظٹط³ظٹط©
    status, val = LicenseManager.check_license()
    
    if status == "ACTIVE":
        # ط§ظ„ط¨ط±ظ†ط§ظ…ط¬ ظ…ظپط¹ظ‘ظ„طŒ ظ†ظپطھط­ ظ…ط¨ط§ط´ط±ط©
        app = MainWindow()
        app.mainloop()
    elif status == "TRIAL":
        # ظ„ط§ ظٹط²ط§ظ„ ظپظٹ ظپطھط±ط© ط§ظ„طھط¬ط±ط¨ط©
        res = messagebox.askyesno("ظپطھط±ط© طھط¬ط±ظٹط¨ظٹط©", f"ط£ظ†طھ طھط¹ظ…ظ„ ط­ط§ظ„ظٹط§ظ‹ ظپظٹ ط§ظ„ظپطھط±ط© ط§ظ„طھط¬ط±ظٹط¨ظٹط©. ظ…طھط¨ظ‚ظٹ ظ„ظƒ {val} ط£ظٹط§ظ….\nظ‡ظ„ طھط±ظٹط¯ ظ…طھط§ط¨ط¹ط© ط§ظ„ط¹ظ…ظ„ ط¨ط§ظ„ظ†ط³ط®ط© ط§ظ„طھط¬ط±ظٹط¨ظٹط©طں", icon='info')
        if res:
            app = MainWindow()
            app.mainloop()
        else:
            # ط¥ط°ط§ ط§ط®طھط§ط± ظ„ط§طŒ ظ†ظپطھط­ ظ„ظ‡ ظ†ط§ظپط°ط© ط§ظ„طھظپط¹ظٹظ„ ظ„ظٹط±ظ‰ ظƒظˆط¯ ط§ظ„ط¬ظ‡ط§ط²
            root = WindowBase()
            root.withdraw()
            win = ActivationWindow(root, LicenseManager.get_hwid(), status="TRIAL_REMAINING")
            root.wait_window(win)
            if win.success:
                app = MainWindow()
                app.mainloop()
            else:
                root.destroy()
    else:
        # ظ…ط·ظ„ظˆط¨ طھظپط¹ظٹظ„ (ط§ظ†طھظ‡طھ ط§ظ„طھط¬ط±ط¨ط© ط£ظˆ ط§ظ†طھظ‡طھ ط§ظ„ط³ظ†ط©)
        root = WindowBase()
        root.withdraw()
        win = ActivationWindow(root, LicenseManager.get_hwid(), status=status)
        root.wait_window(win)
        if win.success:
            # ط¨ط¯ظ„ط§ظ‹ ظ…ظ† ظپطھط­ MainWindow ظ…ط¨ط§ط´ط±ط©طŒ ط§ظ„ط£ظپط¶ظ„ ط·ظ„ط¨ ط¥ط¹ط§ط¯ط© ط§ظ„طھط´ط؛ظٹظ„ ظ„ظ„طھط£ظƒط¯ ظ…ظ† ط§ظ„ط­ط§ظ„ط©
            # ظˆظ„ظƒظ† ظ„طھط¬ط±ط¨ط© ظ…ط³طھط®ط¯ظ… ط£ظپط¶ظ„ ط³ظ†ظپطھط­ظ‡ط§
            app = MainWindow()
            app.mainloop()
        else:
            root.destroy()

def fmt_num(n, dec=0):
    try:
        n = float(n) if n else 0
        return f"{int(n):,}" if dec == 0 else f"{n:,.{dec}f}"
    except: return "â€”"

def tafqeet(n):
    """طھط­ظˆظٹظ„ ط±ظ‚ظ… طµط­ظٹط­ ط¥ظ„ظ‰ ظƒطھط§ط¨ط© ط¨ط§ظ„ط­ط±ظˆظپ ط§ظ„ط¹ط±ط¨ظٹط©"""
    n = int(abs(n))
    if n == 0: return "طµظپط±"
    ones = ["","ظˆط§ط­ط¯","ط§ط«ظ†ط§ظ†","ط«ظ„ط§ط«ط©","ط£ط±ط¨ط¹ط©","ط®ظ…ط³ط©","ط³طھط©","ط³ط¨ط¹ط©","ط«ظ…ط§ظ†ظٹط©","طھط³ط¹ط©",
            "ط¹ط´ط±ط©","ط£ط­ط¯ ط¹ط´ط±","ط§ط«ظ†ط§ ط¹ط´ط±","ط«ظ„ط§ط«ط© ط¹ط´ط±","ط£ط±ط¨ط¹ط© ط¹ط´ط±","ط®ظ…ط³ط© ط¹ط´ط±",
            "ط³طھط© ط¹ط´ط±","ط³ط¨ط¹ط© ط¹ط´ط±","ط«ظ…ط§ظ†ظٹط© ط¹ط´ط±","طھط³ط¹ط© ط¹ط´ط±"]
    tens  = ["","ط¹ط´ط±ط©","ط¹ط´ط±ظˆظ†","ط«ظ„ط§ط«ظˆظ†","ط£ط±ط¨ط¹ظˆظ†","ط®ظ…ط³ظˆظ†","ط³طھظˆظ†","ط³ط¨ط¹ظˆظ†","ط«ظ…ط§ظ†ظˆظ†","طھط³ط¹ظˆظ†"]
    hunds = ["","ظ…ط§ط¦ط©","ظ…ط¦طھط§ظ†","ط«ظ„ط§ط«ظ…ط§ط¦ط©","ط£ط±ط¨ط¹ظ…ط§ط¦ط©","ط®ظ…ط³ظ…ط§ط¦ط©","ط³طھظ…ط§ط¦ط©","ط³ط¨ط¹ظ…ط§ط¦ط©","ط«ظ…ط§ظ†ظ…ط§ط¦ط©","طھط³ط¹ظ…ط§ط¦ط©"]
    def _say(num):
        if num == 0: return ""
        if num < 20: return ones[num]
        if num < 100:
            t, o = divmod(num, 10)
            return tens[t] if o == 0 else ones[o] + " ظˆ" + tens[t]
        h, r = divmod(num, 100)
        return hunds[h] if r == 0 else hunds[h] + " ظˆ" + _say(r)
    parts = []
    billions, n  = divmod(n, 1_000_000_000)
    millions,  n = divmod(n, 1_000_000)
    thousands, n = divmod(n, 1_000)
    if billions:  parts.append(_say(billions)  + " ظ…ظ„ظٹط§ط±")
    if millions:  parts.append(_say(millions)  + " ظ…ظ„ظٹظˆظ†")
    if thousands: parts.append(_say(thousands) + " ط£ظ„ظپ")
    if n:         parts.append(_say(n))
    return " ظˆ".join(parts)


def lbl_entry(parent, text, row, col, width=16, readonly=False, colspan=1):
    UILabel(parent, text=text, font=FT_SMALL, bg=CLR["bg"], fg=CLR["text2"], anchor="e").grid(row=row, column=col, sticky="e", padx=(6,2), pady=8)
    v = tk.StringVar()
    state = "readonly" if readonly else "normal"
    bg = "#e9ecef" if readonly else CLR["white"]
    e = UIEntry(parent, textvariable=v, width=width, font=FT_BODY, state=state, bg=bg, relief="solid", highlightthickness=1, highlightbackground=CLR["border"])
    e.grid(row=row, column=col+1, sticky="ew", padx=(2,12), pady=8, columnspan=colspan)
    e.configure(justify="right")
    return v

def prepare_text(text):
    if not text: return ""
    if HAS_ARABIC: return get_display(arabic_reshaper.reshape(str(text)))
    return str(text)

def num_to_words_ar(n):
    """طھط­ظˆظٹظ„ ط§ظ„ط£ط±ظ‚ط§ظ… ط¥ظ„ظ‰ ظƒظ„ظ…ط§طھ ط¨ط§ظ„ظ„ط؛ط© ط§ظ„ط¹ط±ط¨ظٹط© (طھظپظ‚ظٹط· ظ…ط¨ط³ط·)"""
    if n == 0: return "طµظپط±"
    
    units = ["", "ظˆط§ط­ط¯", "ط§ط«ظ†ط§ظ†", "ط«ظ„ط§ط«ط©", "ط£ط±ط¨ط¹ط©", "ط®ظ…ط³ط©", "ط³طھط©", "ط³ط¨ط¹ط©", "ط«ظ…ط§ظ†ظٹط©", "طھط³ط¹ط©", "ط¹ط´ط±ط©",
             "ط£ط­ط¯ ط¹ط´ط±", "ط§ط«ظ†ط§ ط¹ط´ط±", "ط«ظ„ط§ط«ط© ط¹ط´ط±", "ط£ط±ط¨ط¹ط© ط¹ط´ط±", "ط®ظ…ط³ط© ط¹ط´ط±", "ط³طھط© ط¹ط´ط±", "ط³ط¨ط¹ط© ط¹ط´ط±", "ط«ظ…ط§ظ†ظٹط© ط¹ط´ط±", "طھط³ط¹ط© ط¹ط´ط±"]
    tens = ["", "", "ط¹ط´ط±ظˆظ†", "ط«ظ„ط§ط«ظˆظ†", "ط£ط±ط¨ط¹ظˆظ†", "ط®ظ…ط³ظˆظ†", "ط³طھظˆظ†", "ط³ط¨ط¹ظˆظ†", "ط«ظ…ط§ظ†ظˆظ†", "طھط³ط¹ظˆظ†"]
    hundreds = ["", "ظ…ط§ط¦ط©", "ظ…ط§ط¦طھط§ظ†", "ط«ظ„ط§ط«ظ…ط§ط¦ط©", "ط£ط±ط¨ط¹ظ…ط§ط¦ط©", "ط®ظ…ط³ظ…ط§ط¦ط©", "ط³طھظ…ط§ط¦ط©", "ط³ط¨ط¹ظ…ط§ط¦ط©", "ط«ظ…ط§ظ†ظ…ط§ط¦ط©", "طھط³ط¹ظ…ط§ط¦ط©"]
    
    def _convert(n):
        if n < 20: return units[n]
        if n < 100:
            u = n % 10
            return (units[u] + " ظˆ" if u else "") + tens[n // 10]
        if n < 1000:
            remainder = n % 100
            return hundreds[n // 100] + (" ظˆ" if remainder else "") + _convert(remainder)
        if n < 2000:
            remainder = n % 1000
            return "ط£ظ„ظپ" + (" ظˆ" if remainder else "") + _convert(remainder)
        if n < 3000:
            remainder = n % 1000
            return "ط£ظ„ظپط§ظ†" + (" ظˆ" if remainder else "") + _convert(remainder)
        if n < 11000:
            remainder = n % 1000
            return _convert(n // 1000) + " ط¢ظ„ط§ظپ" + (" ظˆ" if remainder else "") + _convert(remainder)
        if n < 1000000:
            remainder = n % 1000
            return _convert(n // 1000) + " ط£ظ„ظپ" + (" ظˆ" if remainder else "") + _convert(remainder)
        if n < 2000000:
            remainder = n % 1000000
            return "ظ…ظ„ظٹظˆظ†" + (" ظˆ" if remainder else "") + _convert(remainder)
        if n < 3000000:
            remainder = n % 1000000
            return "ظ…ظ„ظٹظˆظ†ط§ظ†" + (" ظˆ" if remainder else "") + _convert(remainder)
        if n < 11000000:
            remainder = n % 1000000
            return _convert(n // 1000000) + " ظ…ظ„ط§ظٹظٹظ†" + (" ظˆ" if remainder else "") + _convert(remainder)
        remainder = n % 1000000
        return _convert(n // 1000000) + " ظ…ظ„ظٹظˆظ†" + (" ظˆ" if remainder else "") + _convert(remainder)

    try:
        res = _convert(int(abs(n)))
        # طھط­ط³ظٹظ†ط§طھ ط¨ط³ظٹط·ط© ظ„ظ„ظ†ط­ظˆ ط§ظ„ط¹ط±ط¨ظٹ
        res = res.replace("ط§ط«ظ†ط§ظ† ط£ظ„ظپ", "ط£ظ„ظپط§ظ†")
        res = res.replace("ط§ط«ظ†ط§ظ† ظ…ظ„ظٹظˆظ†", "ظ…ظ„ظٹظˆظ†ط§ظ†")
        return res.strip()
    except: return str(n)

def make_backup():
    if not os.path.exists(DB_PATH): return None
    bk_dir = os.path.join(BASE_DIR, "backups")
    os.makedirs(bk_dir, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = os.path.join(bk_dir, f"poultry_data_{ts}.db")
    with sqlite3.connect(DB_PATH) as src, sqlite3.connect(dest) as dst:
        src.backup(dst)
    files = sorted([f for f in os.listdir(bk_dir) if f.startswith("poultry_data_") and f.endswith(".db")])
    while len(files) > 10: os.remove(os.path.join(bk_dir, files.pop(0)))
    return dest

def restore_db(backup_path):
    """ط§ط³طھط±ط¬ط§ط¹ ظ‚ط§ط¹ط¯ط© ط§ظ„ط¨ظٹط§ظ†ط§طھ ظ…ظ† ظ…ظ„ظپ ط®ط§ط±ط¬ظٹ"""
    if not os.path.exists(backup_path): return False, "ط§ظ„ظ…ظ„ظپ ط؛ظٹط± ظ…ظˆط¬ظˆط¯"
    try:
        # ط§ظ„طھط£ظƒط¯ ظ…ظ† ط£ظ†ظ‡ ظ…ظ„ظپ sqlite طµط§ظ„ط­ (ط§ط®طھظٹط§ط±ظٹ ظˆظ„ظƒظ† ظ…ظپظٹط¯)
        with sqlite3.connect(backup_path) as conn:
            conn.execute("SELECT name FROM sqlite_master LIMIT 1")

        wal_path = DB_PATH + "-wal"
        shm_path = DB_PATH + "-shm"
        for sidecar in (wal_path, shm_path):
            if os.path.exists(sidecar):
                os.remove(sidecar)

        with sqlite3.connect(backup_path) as src, sqlite3.connect(DB_PATH) as dst:
            src.backup(dst)
        return True, "طھظ… ط§ظ„ط§ط³طھط±ط¬ط§ط¹ ط¨ظ†ط¬ط§ط­"
    except Exception as e:
        return False, str(e)

def calc_active_birds_for_batch(batch_id, chicks, up_to_date):
    """ط­ط³ط§ط¨ ط¹ط¯ط¯ ط§ظ„طھط¯ظپظ‚ ط§ظ„ط­ط§ظ„ظٹ ظ„ظ„ط·ظٹظˆط± ط§ظ„ط­ظٹط© ظپظٹ طھط§ط±ظٹط® ظ…ط¹ظٹظ†"""
    dead = db.fetch_one("SELECT COALESCE(SUM(dead_count),0) AS d FROM daily_records WHERE batch_id=? AND rec_date<=?", (batch_id, up_to_date))["d"]
    farm_sold = db.fetch_one("SELECT COALESCE(SUM(qty),0) AS q FROM farm_sales WHERE batch_id=? AND sale_date!='' AND sale_date<=?", (batch_id, up_to_date))["q"]
    mkt_sold = db.fetch_one("SELECT COALESCE(SUM(qty_sold),0) AS q FROM market_sales WHERE batch_id=? AND sale_date!='' AND sale_date<=?", (batch_id, up_to_date))["q"]
    consumed = db.fetch_one("SELECT consumed_birds FROM batches WHERE id=?", (batch_id,))["consumed_birds"] or 0
    return max(0, chicks - dead - farm_sold - mkt_sold - consumed)

def send_telegram(token, chat_id, message):
    """ط¥ط±ط³ط§ظ„ ط±ط³ط§ظ„ط© طھظ„ظٹط¬ط±ط§ظ… ط¨ط§ط³طھط®ط¯ط§ظ… urllib ط§ظ„ظ‚ظٹط§ط³ظٹط©"""
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": chat_id, "text": message, "parse_mode": "HTML"}).encode("utf-8")
        req = urllib.request.Request(url, data=data)
        with urllib.request.urlopen(req, timeout=10) as response:
            return True, response.read().decode()
    except Exception as e:
        return False, str(e)

def get_telegram_settings():
    token = db.get_setting("tg_token", "") or db.get_setting("tel_token", "")
    chat_id = db.get_setting("tg_chat_id", "") or db.get_setting("tel_chat_id", "")
    return token.strip(), chat_id.strip()

def check_and_send_smart_alert(batch_id, rec_date, day_num, dead, feed, notes):
    """طھط­ظ„ظٹظ„ ط§ظ„ط¨ظٹط§ظ†ط§طھ ظˆط§ظ„ظ…ظ‚ط§ط±ظ†ط© ظ…ط¹ ظ…ط¹ط§ظٹظٹط± Ross 308 ظˆط¥ط±ط³ط§ظ„ طھظ†ط¨ظٹظ‡ ط¥ط°ط§ ظ„ط²ظ… ط§ظ„ط£ظ…ط±"""
    token, chat_id = get_telegram_settings()
    if not token or not chat_id: return False

    b = db.fetch_one("SELECT * FROM v_batches WHERE id=?", (batch_id,))
    if not b: return False
    
    # ط¬ظ„ط¨ ط§ظ„ظ…ط¹ط§ظٹظٹط± ظ…ظ† ط§ظ„ط¬ط¯ظˆظ„ ط§ظ„ظٹظˆظ…ظٹ ط§ظ„ط¬ط¯ظٹط¯ ط£ظˆظ„ط§ظ‹
    daily_std = db.fetch_one("SELECT mort_std, feed_std FROM batch_daily_standards WHERE batch_id=? AND day_num=?", (batch_id, day_num))
    if daily_std:
        m_val = daily_std["mort_std"]
        f_val = daily_std["feed_std"]
    else:
        # ط¥ط°ط§ ظ„ظ… ظٹظˆط¬ط¯ طھط®طµظٹطµ ظ„ظ„ظٹظˆظ…طŒ ظ†ط³طھط®ط¯ظ… ط§ظ„ظ‚ظٹظ…ط© ط§ظ„ظ‚ظٹط§ط³ظٹط© ظ„ظ€ Ross 308
        m_val = ROSS_DAILY_M.get(day_num, 0.05)
        f_val = ROSS_DAILY_F.get(day_num, 100)

    active = calc_active_birds_for_batch(batch_id, b["chicks"], rec_date)
    exp_dead = active * m_val / 100
    exp_feed = active * f_val / 1000
    
    alerts = []
    if dead > exp_dead * 1.5 and dead > 0:
        alerts.append(f"âڑ° <b>ط§ظ†ط­ط±ط§ظپ ط§ظ„ظ†ط§ظپظ‚:</b> {dead} (ط§ظ„ط·ط¨ظٹط¹ظٹ {exp_dead:.1f})")
    if feed > 0 and feed < exp_feed * 0.85:
        alerts.append(f"ًںŒ، <b>ط§ظ†ط®ظپط§ط¶ ط§ظ„ط¹ظ„ظپ:</b> {feed:.1f} ظƒط¬ظ… (ط§ظ„ظ…ط³طھظ‡ط¯ظپ {exp_feed:.1f})")
    elif feed > exp_feed * 1.2:
        alerts.append(f"ًںŒ¾ <b>ط²ظٹط§ط¯ط©/ظ‡ط¯ط± ط¹ظ„ظپ:</b> {feed:.1f} ظƒط¬ظ… (ط§ظ„ظ…ط³طھظ‡ط¯ظپ {exp_feed:.1f})")

    if alerts:
        msg = [f"ًںڑ¨ <b>طھظ†ط¨ظٹظ‡ ظپظ†ظٹ ط°ظƒظٹ: {b['warehouse_name']}</b>",
               f"ًں“… ط§ظ„طھط§ط±ظٹط®: {rec_date} (ط§ظ„ظٹظˆظ… {day_num})",
               f"ًں“‹ ط§ظ„ط­ط§ظ„ط©: " + " | ".join(alerts),
               f"ًںگ¥ ط§ظ„ظƒطھظ„ ط§ظ„ظ†ط´ط·ط©: {active:,} ط·ط§ط¦ط±"]
        if notes: msg.append(f"ًں“‌ ظ…ظ„ط§ط­ط¸ط©: {notes}")
        msg.append(f"\n<i>طھظ… ط§ظ„طھط­ظ„ظٹظ„ ط¨ظ†ط§ط،ظ‹ ط¹ظ„ظ‰ ظ…ط¹ط§ظٹظٹط± Ross 308.</i>")
        return send_telegram(token, chat_id, "\n".join(msg))
    return False

def build_daily_telegram_report():
    """طھط¬ظ‡ظٹط² ظ…ط­طھظˆظ‰ ط§ظ„طھظ‚ط±ظٹط± ط§ظ„ظٹظˆظ…ظٹ ظ„ط¬ظ…ظٹط¹ ط§ظ„ط¹ظ†ط§ط¨ط± ط§ظ„ظ†ط´ط·ط©"""
    report_date = date.today().isoformat()
    yesterday   = (date.today() - timedelta(days=1)).isoformat()
    
    active_batches = db.fetch_all(
        "SELECT * FROM v_batches WHERE date_in<=? AND (date_out IS NULL OR date_out='' OR date_out>=?) ORDER BY date_in DESC, warehouse_name",
        (report_date, report_date))
    
    if not active_batches:
        return f"ًں“ٹ <b>طھظ‚ط±ظٹط± ط§ظ„ط¯ظˆط§ط¬ظ† ط§ظ„ظٹظˆظ…ظٹ</b>\nطھط§ط±ظٹط®: {report_date}\n\nظ„ط§ طھظˆط¬ط¯ ط¹ظ†ط§ط¨ط± ظ†ط´ط·ط© ط­ط§ظ„ظٹط§ظ‹."

    lines = [f"ًں“ٹ <b>طھظ‚ط±ظٹط± ط§ظ„ط¯ظˆط§ط¬ظ† ط§ظ„ظٹظˆظ…ظٹ</b>\nطھط§ط±ظٹط®: {report_date}\n" + "â”€" * 20]
    
    for b in active_batches:
        bid = b["id"]
        # ظٹظˆظ… ط§ظ„طھط±ط¨ظٹط©
        try:
            d_in = datetime.strptime(b["date_in"], "%Y-%m-%d")
            day_num = (datetime.now() - d_in).days + 1
        except: day_num = "?"
        
        active = calc_active_birds_for_batch(bid, b["chicks"] or 0, report_date)
        
        # ط¥ط­طµط§ط¦ظٹط§طھ ط£ظ…ط³ (ط£ظˆ ط¢ط®ط± ط³ط¬ظ„)
        rec = db.fetch_one(
            "SELECT dead_count, feed_kg FROM daily_records WHERE batch_id=? AND rec_date=?",
            (bid, yesterday))
        
        dead_y = rec["dead_count"] if rec else 0
        feed_y = rec["feed_kg"]    if rec else 0
        
        line = (f"ًںڈ  <b>{b['warehouse_name']}</b> (ط¯ظپط¹ط© {b['batch_num'] or bid})\n"
                f"ًں“… ط§ظ„ظٹظˆظ…: {day_num} | ًںگ¥ ط§ظ„ظƒطھظ„: {active:,}\n"
                f"âڑ°ï¸ڈ ظ†ط§ظپظ‚ ط£ظ…ط³: {dead_y} | ًںŒ¾ ط¹ظ„ظپ ط£ظ…ط³: {feed_y} ظƒط¬ظ…\n")
        lines.append(line)
        
    lines.append("<i>طھظ… ط§ظ„ط¥ط±ط³ط§ظ„ طھظ„ظ‚ط§ط¦ظٹط§ظ‹ ظ…ظ† ط§ظ„ظ…ظ†ط¸ظˆظ…ط© ط§ظ„ظ…ط·ظˆط±ط©.</i>")
    return "\n".join(lines)


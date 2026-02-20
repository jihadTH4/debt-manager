#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
مدير الديون - Debt Manager v2.0
تطبيق سطح مكتب لإدارة الديون باللغة العربية
مع دعم الإعدادات والتفضيلات
"""

import tkinter as tk
from tkinter import ttk, messagebox, font, colorchooser
import sqlite3
import json
from datetime import datetime
import os

# ==================== PATHS ====================
APP_DIR   = os.path.join(os.path.expanduser("~"), "DebtManager")
os.makedirs(APP_DIR, exist_ok=True)
DB_FILE   = os.path.join(APP_DIR, "debt_manager.db")
PREF_FILE = os.path.join(APP_DIR, "preferences.json")

# ==================== DEFAULT PREFERENCES ====================
DEFAULT_PREFS = {
    "theme":              "dark",
    "font_family":        "Tahoma",
    "font_size":          12,
    "row_height":         44,
    "window_width":       1150,
    "window_height":      720,
    "default_currency":   "ILS",
    "default_payment":    "cash",
    "confirm_delete":     True,
    "confirm_paid":       True,
    "show_paid_records":  True,
    "date_format":        "%Y/%m/%d",
    "accent_color":       "#6C63FF",
}

# ==================== THEMES ====================
THEMES = {
    "dark": {
        "bg": "#0F1117", "surface": "#1A1D2E", "card": "#252842",
        "text": "#E8E8F0", "text_dim": "#8888AA", "border": "#353760",
        "paid": "#2A3B2A", "paid_text": "#66BB6A",
    },
    "light": {
        "bg": "#F0F2F8", "surface": "#FFFFFF", "card": "#F7F8FC",
        "text": "#1A1D2E", "text_dim": "#666888", "border": "#D0D3E8",
        "paid": "#E8F5E9", "paid_text": "#388E3C",
    },
    "green": {
        "bg": "#0A1A0F", "surface": "#112214", "card": "#1A3320",
        "text": "#C8F0D0", "text_dim": "#6A9B77", "border": "#2A5535",
        "paid": "#223B28", "paid_text": "#81C784",
    },
    "blue": {
        "bg": "#060D1A", "surface": "#0D1B2E", "card": "#152538",
        "text": "#C8DEFF", "text_dim": "#6888AA", "border": "#1E3A5F",
        "paid": "#1A3040", "paid_text": "#64B5F6",
    },
}

THEME_LABELS = {
    "dark": "🌙 داكن", "light": "☀️ فاتح",
    "green": "🌿 أخضر", "blue": "🌊 أزرق",
}

# ==================== PREFERENCES ====================
def load_prefs():
    if os.path.exists(PREF_FILE):
        try:
            with open(PREF_FILE, "r", encoding="utf-8") as f:
                saved = json.load(f)
            prefs = DEFAULT_PREFS.copy()
            prefs.update(saved)
            return prefs
        except Exception:
            pass
    return DEFAULT_PREFS.copy()

def save_prefs(prefs):
    with open(PREF_FILE, "w", encoding="utf-8") as f:
        json.dump(prefs, f, ensure_ascii=False, indent=2)

# ==================== DATABASE ====================
def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS debts (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            creditor_name   TEXT    NOT NULL,
            amount          REAL    NOT NULL,
            currency        TEXT    NOT NULL DEFAULT 'ILS',
            payment_method  TEXT    NOT NULL DEFAULT 'cash',
            debt_type       TEXT    NOT NULL DEFAULT 'علي',
            notes           TEXT    DEFAULT '',
            date_added      TEXT    NOT NULL,
            date_modified   TEXT    NOT NULL,
            is_paid         INTEGER DEFAULT 0
        )
    """)
    conn.commit()
    conn.close()

def get_all_debts():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM debts ORDER BY is_paid ASC, date_added DESC")
    rows = c.fetchall()
    conn.close()
    return rows

def add_debt(creditor, amount, currency, payment, debt_type, notes):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""INSERT INTO debts
        (creditor_name, amount, currency, payment_method, debt_type, notes, date_added, date_modified, is_paid)
        VALUES (?,?,?,?,?,?,?,?,0)""",
        (creditor, amount, currency, payment, debt_type, notes, now, now))
    conn.commit()
    conn.close()

def update_debt(id_, creditor, amount, currency, payment, debt_type, notes, is_paid):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("""UPDATE debts SET
        creditor_name=?, amount=?, currency=?, payment_method=?,
        debt_type=?, notes=?, date_modified=?, is_paid=? WHERE id=?""",
        (creditor, amount, currency, payment, debt_type, notes, now, is_paid, id_))
    conn.commit()
    conn.close()

def delete_debt(id_):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("DELETE FROM debts WHERE id=?", (id_,))
    conn.commit()
    conn.close()

def mark_paid(id_):
    now = datetime.now().strftime("%Y-%m-%d %H:%M")
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("UPDATE debts SET is_paid=1, date_modified=? WHERE id=?", (now, id_))
    conn.commit()
    conn.close()

def get_summary():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT currency, SUM(amount) FROM debts WHERE debt_type='علي' AND is_paid=0 GROUP BY currency")
    owe  = c.fetchall()
    c.execute("SELECT currency, SUM(amount) FROM debts WHERE debt_type='لي'  AND is_paid=0 GROUP BY currency")
    owed = c.fetchall()
    conn.close()
    return owe, owed

# ==================== SETTINGS WINDOW ====================
class SettingsWindow(tk.Toplevel):
    def __init__(self, parent_app):
        super().__init__(parent_app.root)
        self.app   = parent_app
        self.prefs = parent_app.prefs.copy()
        C          = parent_app.C

        self.title("⚙️  الإعدادات والتفضيلات")
        self.geometry("530x640")
        self.resizable(False, False)
        self.configure(bg=C["bg"])
        self.grab_set()

        self.update_idletasks()
        px = parent_app.root.winfo_x()
        py = parent_app.root.winfo_y()
        pw = parent_app.root.winfo_width()
        ph = parent_app.root.winfo_height()
        self.geometry(f"530x640+{px+(pw-530)//2}+{py+(ph-640)//2}")

        self._build(C)

    def _build(self, C):
        af  = self.app.AF
        fs  = self.app.FS
        acc = self.prefs["accent_color"]

        # Header
        hdr = tk.Frame(self, bg=acc, height=54)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(hdr, text="⚙️  الإعدادات والتفضيلات",
                 font=(af, fs + 2, "bold"), bg=acc, fg="white").pack(
                 side="right", padx=18, pady=14)

        # ── Footer ثابت في الأسفل (يُبنى أولاً قبل Canvas) ────────
        foot = tk.Frame(self, bg=C["surface"], height=58)
        foot.pack(fill="x", side="bottom")
        foot.pack_propagate(False)

        tk.Button(foot, text="💾  حفظ وتطبيق",
                  font=(af, fs, "bold"), bg=acc, fg="white",
                  relief="flat", bd=0, padx=20, pady=9, cursor="hand2",
                  command=self._apply).pack(side="right", padx=14, pady=10)

        tk.Button(foot, text="✖  إلغاء",
                  font=(af, fs - 1), bg=C["card"], fg=C["text_dim"],
                  relief="flat", bd=0, padx=14, pady=9, cursor="hand2",
                  command=self.destroy).pack(side="right", padx=3, pady=10)

        tk.Button(foot, text="🔄  إعادة الضبط",
                  font=(af, fs - 1), bg=C["card"], fg=C["text_dim"],
                  relief="flat", bd=0, padx=14, pady=9, cursor="hand2",
                  command=self._reset).pack(side="left", padx=14, pady=10)

        # ── Scrollable body ───────────────────────────────────────
        canvas = tk.Canvas(self, bg=C["bg"], highlightthickness=0)
        vsb    = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=vsb.set)
        vsb.pack(side="left", fill="y")
        canvas.pack(side="right", fill="both", expand=True)

        body = tk.Frame(canvas, bg=C["bg"])
        cw   = canvas.create_window((0, 0), window=body, anchor="nw")

        def _cfg(e):
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(cw, width=canvas.winfo_width())
        body.bind("<Configure>", _cfg)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(cw, width=e.width))

        # ── helpers ──────────────────────────────────────────────
        def section(icon, text):
            fr = tk.Frame(body, bg=C["surface"])
            fr.pack(fill="x", padx=12, pady=(12, 4))
            tk.Label(fr, text=f"{icon}  {text}", font=(af, fs, "bold"),
                     bg=C["surface"], fg=acc, anchor="e").pack(
                     fill="x", padx=12, pady=8)
            return fr

        def row_widget(parent, label_text):
            fr = tk.Frame(parent, bg=C["surface"])
            fr.pack(fill="x", padx=10, pady=(0, 6))
            tk.Label(fr, text=label_text, font=(af, fs - 1),
                     bg=C["surface"], fg=C["text"], anchor="e",
                     width=24).pack(side="right")
            return fr

        def divider():
            tk.Frame(body, bg=C["border"], height=1).pack(fill="x", padx=12, pady=3)

        def step_ctrl(parent, var, lbl_ref, min_v, max_v, step=1):
            fr = tk.Frame(parent, bg=C["surface"])
            fr.pack(side="right", padx=(0, 10))
            lbl = tk.Label(fr, text=str(var.get()), font=(af, fs + 1, "bold"),
                           bg=C["surface"], fg=acc, width=4)
            lbl.pack(side="right", padx=6)
            lbl_ref.append(lbl)

            def change(d):
                new = max(min_v, min(max_v, var.get() + d))
                var.set(new)
                lbl.config(text=str(new))

            for d, sym in [(-step, "▼"), (+step, "▲")]:
                tk.Button(fr, text=sym, font=(af, fs - 1),
                          bg=C["card"], fg=C["text"], relief="flat", bd=0,
                          padx=8, pady=3, cursor="hand2",
                          command=lambda dd=d: change(dd)).pack(side="right", padx=1)

        # ── 1. APPEARANCE ────────────────────────────────────────
        s1 = section("🎨", "المظهر والألوان")

        r1 = row_widget(s1, "السمة:")
        tf = tk.Frame(r1, bg=C["surface"])
        tf.pack(side="right", padx=(0, 8))
        self._tbtn = {}
        for key, label in THEME_LABELS.items():
            b = tk.Button(tf, text=label, font=(af, fs - 2),
                          relief="flat", bd=0, padx=7, pady=5, cursor="hand2",
                          command=lambda k=key: self._pick_theme(k))
            b.pack(side="right", padx=1)
            self._tbtn[key] = b
        self._pick_theme(self.prefs["theme"], save=False)

        r2 = row_widget(s1, "لون التمييز:")
        cf = tk.Frame(r2, bg=C["surface"])
        cf.pack(side="right", padx=(0, 8))
        self._acc_box = tk.Frame(cf, bg=self.prefs["accent_color"],
                                  width=30, height=30, cursor="hand2")
        self._acc_box.pack(side="right", padx=4)
        self._acc_box.bind("<Button-1>", self._pick_accent)
        tk.Label(cf, text="◀ انقر للتغيير", font=(af, fs - 2),
                 bg=C["surface"], fg=C["text_dim"]).pack(side="right")

        divider()

        # ── 2. FONT ──────────────────────────────────────────────
        s2 = section("🔤", "الخط والنص")

        r3 = row_widget(s2, "نوع الخط:")
        avail_fonts = sorted(set(
            f for f in ["Tahoma","Arial","Segoe UI","Calibri",
                        "Times New Roman","Verdana","Courier New","DejaVu Sans"]
            if f in font.families()
        ))
        if not avail_fonts:
            avail_fonts = ["Tahoma"]
        self.fam_var = tk.StringVar(value=self.prefs["font_family"])
        ttk.Combobox(r3, textvariable=self.fam_var, values=avail_fonts,
                     state="readonly", width=18, font=(af, fs - 1),
                     justify="right").pack(side="right", padx=(0, 8))

        r4 = row_widget(s2, "حجم الخط:")
        self.fsz_var = tk.IntVar(value=self.prefs["font_size"])
        lbl_fsz = []
        step_ctrl(r4, self.fsz_var, lbl_fsz, 10, 18)

        divider()

        # ── 3. TABLE ─────────────────────────────────────────────
        s3 = section("📋", "الجدول والعرض")

        r5 = row_widget(s3, "ارتفاع الصف:")
        self.rh_var = tk.IntVar(value=self.prefs["row_height"])
        lbl_rh = []
        step_ctrl(r5, self.rh_var, lbl_rh, 28, 72, step=4)

        r6 = row_widget(s3, "عرض السجلات المسددة:")
        self.show_paid_var = tk.BooleanVar(value=self.prefs["show_paid_records"])
        self._toggle_btn(r6, self.show_paid_var)

        divider()

        # ── 4. DEFAULTS ──────────────────────────────────────────
        s4 = section("💡", "الإعدادات الافتراضية")

        r7 = row_widget(s4, "العملة الافتراضية:")
        cf2 = tk.Frame(r7, bg=C["surface"])
        cf2.pack(side="right", padx=(0, 8))
        self._cbtn = {}
        for val, lbl in [("ILS","₪ شيكل"),("USD","$ دولار")]:
            b = tk.Button(cf2, text=lbl, font=(af, fs - 1),
                          relief="flat", bd=0, padx=10, pady=5, cursor="hand2",
                          command=lambda v=val: self._pick_curr(v))
            b.pack(side="right", padx=1)
            self._cbtn[val] = b
        self._pick_curr(self.prefs["default_currency"], save=False)

        r8 = row_widget(s4, "طريقة السداد الافتراضية:")
        pf = tk.Frame(r8, bg=C["surface"])
        pf.pack(side="right", padx=(0, 8))
        self._pbtn = {}
        for val, lbl in [("cash","💵 كاش"),("palpay","📱 PalPay")]:
            b = tk.Button(pf, text=lbl, font=(af, fs - 1),
                          relief="flat", bd=0, padx=10, pady=5, cursor="hand2",
                          command=lambda v=val: self._pick_pay(v))
            b.pack(side="right", padx=1)
            self._pbtn[val] = b
        self._pick_pay(self.prefs["default_payment"], save=False)

        divider()

        # ── 5. CONFIRMATIONS ─────────────────────────────────────
        s5 = section("🛡️", "تأكيدات الإجراءات")

        r9 = row_widget(s5, "تأكيد عند الحذف:")
        self.cdel_var = tk.BooleanVar(value=self.prefs["confirm_delete"])
        self._toggle_btn(r9, self.cdel_var)

        r10 = row_widget(s5, "تأكيد عند السداد:")
        self.cpay_var = tk.BooleanVar(value=self.prefs["confirm_paid"])
        self._toggle_btn(r10, self.cpay_var)

        divider()

        # ── 6. WINDOW ────────────────────────────────────────────
        s6 = section("🖥️", "حجم النافذة")

        r11 = row_widget(s6, "العرض × الارتفاع (بكسل):")
        wf = tk.Frame(r11, bg=C["surface"])
        wf.pack(side="right", padx=(0, 8))
        self.w_var = tk.StringVar(value=str(self.prefs["window_width"]))
        self.h_var = tk.StringVar(value=str(self.prefs["window_height"]))
        for var, tip in [(self.h_var,"ارتفاع:"),(self.w_var,"عرض:")]:
            tk.Label(wf, text=tip, font=(af, fs - 2),
                     bg=C["surface"], fg=C["text_dim"]).pack(side="right")
            tk.Entry(wf, textvariable=var, width=6, font=(af, fs - 1),
                     bg=C["card"], fg=C["text"], relief="flat", bd=0,
                     justify="center",
                     highlightthickness=1,
                     highlightbackground=C["border"],
                     highlightcolor=acc).pack(side="right", padx=(0, 8), ipady=4)



    # ── toggle ───────────────────────────────────────────────────
    def _toggle_btn(self, parent, var):
        C   = self.app.C
        acc = self.prefs["accent_color"]
        af  = self.app.AF
        fs  = self.app.FS

        btn = tk.Button(parent, font=(af, fs - 1),
                        relief="flat", bd=0, padx=14, pady=5,
                        cursor="hand2")
        btn.pack(side="right", padx=(0, 8))

        def refresh(*_):
            on = var.get()
            btn.config(text="✔ مفعّل" if on else "✘ معطل",
                       bg=acc if on else C["card"],
                       fg="white" if on else C["text_dim"])
        btn.config(command=lambda: (var.set(not var.get()), refresh()))
        refresh()

    # ── theme ─────────────────────────────────────────────────────
    def _pick_theme(self, key, save=True):
        acc = self.prefs["accent_color"]
        C   = self.app.C
        af  = self.app.AF
        for k, b in self._tbtn.items():
            b.config(bg=acc if k == key else C["card"],
                     fg="white" if k == key else C["text_dim"])
        if save:
            self.prefs["theme"] = key

    # ── accent color ──────────────────────────────────────────────
    def _pick_accent(self, _=None):
        _, hex_col = colorchooser.askcolor(
            color=self.prefs["accent_color"],
            title="اختر لون التمييز", parent=self)
        if hex_col:
            self.prefs["accent_color"] = hex_col
            self._acc_box.config(bg=hex_col)
            # refresh button highlights
            self._pick_theme(self.prefs["theme"], save=False)
            self._pick_curr(self.prefs["default_currency"], save=False)
            self._pick_pay(self.prefs["default_payment"], save=False)

    # ── currency ──────────────────────────────────────────────────
    def _pick_curr(self, val, save=True):
        acc = self.prefs["accent_color"]
        C   = self.app.C
        for k, b in self._cbtn.items():
            b.config(bg=acc if k == val else C["card"],
                     fg="white" if k == val else C["text_dim"])
        if save:
            self.prefs["default_currency"] = val

    # ── payment ───────────────────────────────────────────────────
    def _pick_pay(self, val, save=True):
        acc = self.prefs["accent_color"]
        C   = self.app.C
        for k, b in self._pbtn.items():
            b.config(bg=acc if k == val else C["card"],
                     fg="white" if k == val else C["text_dim"])
        if save:
            self.prefs["default_payment"] = val

    # ── apply / reset ─────────────────────────────────────────────
    def _apply(self):
        self.prefs["font_family"]       = self.fam_var.get()
        self.prefs["font_size"]         = self.fsz_var.get()
        self.prefs["row_height"]        = self.rh_var.get()
        self.prefs["show_paid_records"] = self.show_paid_var.get()
        self.prefs["confirm_delete"]    = self.cdel_var.get()
        self.prefs["confirm_paid"]      = self.cpay_var.get()
        try:
            self.prefs["window_width"]  = max(800, int(self.w_var.get()))
            self.prefs["window_height"] = max(500, int(self.h_var.get()))
        except ValueError:
            pass
        save_prefs(self.prefs)
        self.app.apply_prefs(self.prefs)
        self.destroy()

    def _reset(self):
        if messagebox.askyesno("تأكيد",
                "إعادة جميع الإعدادات للافتراضي؟", parent=self):
            save_prefs(DEFAULT_PREFS.copy())
            self.app.apply_prefs(DEFAULT_PREFS.copy())
            self.destroy()


# ==================== MAIN APPLICATION ====================
class DebtManagerApp:
    def __init__(self, root):
        self.root  = root
        self.root.title("مدير الديون 💰")
        self.prefs = load_prefs()
        self.C     = self._build_colors()

        self.selected_id = None
        self.edit_mode   = False

        self._apply_window_size()
        self._setup_fonts()
        self._setup_styles()
        self._build_ui()
        self.load_data()
        self._center_window()

    # ── palette ──────────────────────────────────────────────────
    def _build_colors(self):
        base = THEMES.get(self.prefs["theme"], THEMES["dark"]).copy()
        acc  = self.prefs["accent_color"]
        base.update({
            "accent":       acc,
            "accent2":      "#FF6B6B",
            "success":      "#4CAF50",
            "warning":      "#FF9800",
            "gold":         "#FFD700",
            "debt_color":   "#FF6B6B",
            "credit_color": "#4CAF50",
            "palpay":       "#1DA1F2",
            "cash":         "#4CAF50",
        })
        return base

    def _apply_window_size(self):
        w = self.prefs["window_width"]
        h = self.prefs["window_height"]
        self.root.geometry(f"{w}x{h}")
        self.root.minsize(860, 540)
        self.root.configure(bg=self.C["bg"])

    def _center_window(self):
        self.root.update_idletasks()
        w  = self.root.winfo_width()
        h  = self.root.winfo_height()
        sw = self.root.winfo_screenwidth()
        sh = self.root.winfo_screenheight()
        self.root.geometry(f"{w}x{h}+{(sw-w)//2}+{(sh-h)//2}")

    def _setup_fonts(self):
        af  = self.prefs["font_family"]
        fs  = self.prefs["font_size"]
        avail = font.families()
        if af not in avail:
            af = next((f for f in ["Tahoma","Arial"] if f in avail), "TkDefaultFont")
        self.AF = af
        self.FS = fs
        self.font_title  = (af, fs + 6,  "bold")
        self.font_header = (af, fs + 1,  "bold")
        self.font_normal = (af, fs)
        self.font_small  = (af, max(8, fs - 1))

    def _setup_styles(self):
        C  = self.C
        af = self.AF
        fs = self.FS
        rh = self.prefs["row_height"]
        s  = ttk.Style()
        s.theme_use("clam")
        s.configure("Treeview",
            background=C["card"], foreground=C["text"],
            fieldbackground=C["card"], borderwidth=0,
            font=(af, fs), rowheight=rh)
        s.configure("Treeview.Heading",
            background=C["accent"], foreground="white",
            font=(af, fs, "bold"), borderwidth=0, relief="flat")
        s.map("Treeview",
            background=[("selected", C["accent"])],
            foreground=[("selected", "white")])
        s.configure("Vertical.TScrollbar",
            background=C["surface"], troughcolor=C["bg"],
            borderwidth=0, arrowcolor=C["text_dim"])
        s.configure("TCombobox",
            fieldbackground=C["card"], background=C["card"],
            foreground=C["text"])

    # ──────────────────────────────────────────────────────────────
    # BUILD UI
    # ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        C  = self.C
        af = self.AF
        fs = self.FS

        # Header
        self.header = tk.Frame(self.root, bg=C["surface"], height=66)
        self.header.pack(fill="x")
        self.header.pack_propagate(False)

        tf = tk.Frame(self.header, bg=C["surface"])
        tf.pack(side="right", padx=18, pady=10)
        tk.Label(tf, text="مدير الديون", font=self.font_title,
                 bg=C["surface"], fg=C["accent"]).pack(side="right")
        tk.Label(tf, text="💰", font=(af, fs + 8),
                 bg=C["surface"]).pack(side="right", padx=(0, 8))

        tk.Button(self.header, text="⚙️  إعدادات",
                  font=self.font_small, bg=C["card"], fg=C["text"],
                  relief="flat", bd=0, padx=14, pady=6, cursor="hand2",
                  command=self.open_settings).pack(side="left", padx=14, pady=14)

        self.badge_frame = tk.Frame(self.header, bg=C["surface"])
        self.badge_frame.pack(side="left", padx=6, pady=10)

        # Body
        self.body = tk.Frame(self.root, bg=C["bg"])
        self.body.pack(fill="both", expand=True, padx=10, pady=8)

        self.form_outer = tk.Frame(self.body, bg=C["surface"], width=320)
        self.form_outer.pack(side="right", fill="y", padx=(6, 0))
        self.form_outer.pack_propagate(False)

        self.table_outer = tk.Frame(self.body, bg=C["bg"])
        self.table_outer.pack(side="right", fill="both", expand=True)

        self._build_form(self.form_outer)
        self._build_table(self.table_outer)
        self.update_badges()

    # ──────────────────────────────────────────────────────────────
    # FORM
    # ──────────────────────────────────────────────────────────────
    def _build_form(self, parent):
        C  = self.C
        af = self.AF
        fs = self.FS

        fhdr = tk.Frame(parent, bg=C["accent"], height=46)
        fhdr.pack(fill="x")
        fhdr.pack_propagate(False)
        self.form_title_var = tk.StringVar(value="➕  إضافة دين جديد")
        tk.Label(fhdr, textvariable=self.form_title_var,
                 font=self.font_header, bg=C["accent"], fg="white").pack(
                 side="right", padx=14, pady=10)

        cv  = tk.Canvas(parent, bg=C["surface"], highlightthickness=0)
        vsb = ttk.Scrollbar(parent, orient="vertical", command=cv.yview)
        cv.configure(yscrollcommand=vsb.set)
        inner = tk.Frame(cv, bg=C["surface"])
        cw    = cv.create_window((0, 0), window=inner, anchor="nw")

        def _cfg(e):
            cv.configure(scrollregion=cv.bbox("all"))
            cv.itemconfig(cw, width=cv.winfo_width())
        inner.bind("<Configure>", _cfg)
        cv.bind("<Configure>", lambda e: cv.itemconfig(cw, width=e.width))
        cv.pack(side="right", fill="both", expand=True)
        vsb.pack(side="left",  fill="y")

        def slabel(text):
            tk.Label(inner, text=text, font=(af, max(8, fs - 2)),
                     bg=C["surface"], fg=C["text_dim"], anchor="e"
                     ).pack(fill="x", padx=14, pady=(10, 2))

        def entry_field(var):
            e = tk.Entry(inner, textvariable=var, font=self.font_normal,
                         bg=C["card"], fg=C["text"],
                         insertbackground=C["accent"],
                         relief="flat", justify="right", bd=0,
                         highlightthickness=2,
                         highlightbackground=C["border"],
                         highlightcolor=C["accent"])
            e.pack(fill="x", padx=14, pady=3, ipady=7)
            return e

        def pair_btns(values, cmd):
            fr = tk.Frame(inner, bg=C["surface"])
            fr.pack(fill="x", padx=14, pady=3)
            btns = {}
            for val, lbl in reversed(values):
                b = tk.Button(fr, text=lbl, font=(af, max(9, fs - 1)),
                              bg=C["card"], fg=C["text_dim"],
                              relief="flat", bd=0, padx=8, pady=7,
                              cursor="hand2",
                              command=lambda v=val: cmd(v))
                b.pack(side="right", expand=True, fill="x", padx=1)
                btns[val] = b
            return btns

        # Type
        slabel("نوع السجل")
        self.debt_type_var = tk.StringVar(value="علي")
        self._type_btns = pair_btns(
            [("علي","🔴 دين علي"),("لي","🟢 رصيد لي")], self.set_type)

        # Creditor
        slabel("اسم البائع / الشخص")
        self.creditor_var = tk.StringVar()
        entry_field(self.creditor_var)

        # Amount + currency
        slabel("المبلغ والعملة")
        ar = tk.Frame(inner, bg=C["surface"])
        ar.pack(fill="x", padx=14, pady=3)

        cf = tk.Frame(ar, bg=C["surface"])
        cf.pack(side="left", padx=(0, 6))
        self.currency_var = tk.StringVar(value=self.prefs["default_currency"])
        self._curr_btns = {}
        for val, lbl in [("ILS","₪"),("USD","$")]:
            b = tk.Button(cf, text=lbl, font=(af, fs, "bold"),
                          bg=C["card"], fg=C["text_dim"],
                          relief="flat", bd=0, padx=10, pady=7,
                          cursor="hand2",
                          command=lambda v=val: self.set_currency(v))
            b.pack(fill="x", pady=1)
            self._curr_btns[val] = b

        self.amount_var = tk.StringVar()
        tk.Entry(ar, textvariable=self.amount_var, font=self.font_normal,
                 bg=C["card"], fg=C["text"], insertbackground=C["accent"],
                 relief="flat", justify="right", bd=0,
                 highlightthickness=2,
                 highlightbackground=C["border"],
                 highlightcolor=C["accent"]).pack(
                 side="right", fill="x", expand=True, ipady=7)

        # Payment
        slabel("طريقة السداد")
        self.payment_var = tk.StringVar(value=self.prefs["default_payment"])
        self._pay_btns = pair_btns(
            [("cash","💵 كاش"),("palpay","📱 PalPay")], self.set_payment)

        # Notes
        slabel("ملاحظات (اختياري)")
        self.notes_text = tk.Text(inner, font=self.font_normal,
                                  bg=C["card"], fg=C["text"],
                                  insertbackground=C["accent"],
                                  relief="flat", bd=0, height=3, wrap="word",
                                  highlightthickness=2,
                                  highlightbackground=C["border"],
                                  highlightcolor=C["accent"])
        self.notes_text.pack(fill="x", padx=14, pady=3)

        # Buttons
        bf = tk.Frame(inner, bg=C["surface"])
        bf.pack(fill="x", padx=14, pady=14)

        self.save_btn = tk.Button(bf, text="💾  حفظ",
            font=(af, fs + 1, "bold"),
            bg=C["accent"], fg="white",
            relief="flat", bd=0, pady=10, cursor="hand2",
            command=self.save_debt)
        self.save_btn.pack(fill="x", pady=(0, 6))

        self.cancel_btn = tk.Button(bf, text="✖  إلغاء",
            font=self.font_normal,
            bg=C["card"], fg=C["text_dim"],
            relief="flat", bd=0, pady=8, cursor="hand2",
            command=self.cancel_edit)
        self.cancel_btn.pack(fill="x")
        self.cancel_btn.pack_forget()

        self.set_type(self.debt_type_var.get())
        self.set_currency(self.currency_var.get())
        self.set_payment(self.payment_var.get())

    # ──────────────────────────────────────────────────────────────
    # TABLE
    # ──────────────────────────────────────────────────────────────
    def _build_table(self, parent):
        C  = self.C
        af = self.AF
        fs = self.FS

        # Filter bar
        fb = tk.Frame(parent, bg=C["surface"], height=50)
        fb.pack(fill="x", pady=(0, 6))
        fb.pack_propagate(False)

        sf = tk.Frame(fb, bg=C["surface"])
        sf.pack(side="right", padx=10, pady=10)
        tk.Label(sf, text="🔍", bg=C["surface"], fg=C["text_dim"],
                 font=(af, fs + 1)).pack(side="right")
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self.load_data())
        tk.Entry(sf, textvariable=self.search_var, font=self.font_normal,
                 bg=C["card"], fg=C["text"], insertbackground=C["accent"],
                 relief="flat", bd=0, width=18, justify="right",
                 highlightthickness=1,
                 highlightbackground=C["border"],
                 highlightcolor=C["accent"]).pack(
                 side="right", ipady=5, padx=4)
        tk.Label(sf, text="بحث:", bg=C["surface"], fg=C["text"],
                 font=self.font_small).pack(side="right")

        ff = tk.Frame(fb, bg=C["surface"])
        ff.pack(side="left", padx=10, pady=10)
        self.filter_var  = tk.StringVar(value="all")
        self.filter_btns = {}
        for lbl, val in [("الكل","all"),("دين علي","علي"),("رصيد لي","لي"),
                         ("مسدد","paid"),("غير مسدد","unpaid")]:
            b = tk.Button(ff, text=lbl, font=(af, max(8, fs - 1)),
                          relief="flat", bd=0, padx=10, pady=5, cursor="hand2",
                          bg=C["accent"] if val=="all" else C["card"],
                          fg="white"     if val=="all" else C["text_dim"],
                          command=lambda v=val: self.set_filter(v))
            b.pack(side="left", padx=2)
            self.filter_btns[val] = b

        # Tree
        tf = tk.Frame(parent, bg=C["bg"])
        tf.pack(fill="both", expand=True)

        cols = ("id","type","creditor","amount","payment","date","status")
        self.tree = ttk.Treeview(tf, columns=cols,
                                  show="headings", selectmode="browse")
        for col, head, w, anc in [
            ("id",       "#",              42,  "center"),
            ("type",     "النوع",          90,  "center"),
            ("creditor", "البائع / الشخص", 170, "e"),
            ("amount",   "المبلغ",         125, "center"),
            ("payment",  "طريقة السداد",   110, "center"),
            ("date",     "تاريخ الإضافة",  130, "center"),
            ("status",   "الحالة",          95, "center"),
        ]:
            self.tree.heading(col, text=head)
            self.tree.column(col, width=w, anchor=anc, minwidth=50)

        vsb = ttk.Scrollbar(tf, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="right", fill="both", expand=True)
        vsb.pack(side="left", fill="y")

        self.tree.tag_configure("debt",   background="#1E1525", foreground=C["text"])
        self.tree.tag_configure("credit", background="#122018", foreground=C["text"])
        self.tree.tag_configure("paid",   background=C["paid"], foreground=C["paid_text"])

        # Action bar
        ab = tk.Frame(parent, bg=C["surface"], height=52)
        ab.pack(fill="x", pady=(6, 0))
        ab.pack_propagate(False)

        for text, cmd, color in [
            ("✏️  تعديل",     self.edit_selected,      C["warning"]),
            ("✅  تم السداد", self.mark_paid_selected,  C["success"]),
            ("🗑️  حذف",       self.delete_selected,     C["accent2"]),
        ]:
            tk.Button(ab, text=text, font=self.font_small,
                      bg=color, fg="white", relief="flat", bd=0,
                      padx=14, pady=8, cursor="hand2",
                      command=cmd).pack(side="right", padx=6, pady=8)

        self.count_label = tk.Label(ab, text="", font=self.font_small,
                                    bg=C["surface"], fg=C["text_dim"])
        self.count_label.pack(side="left", padx=14)

        self.tree.bind("<Double-1>", lambda e: self.edit_selected())
        self.tree.bind("<Delete>",   lambda e: self.delete_selected())

    # ──────────────────────────────────────────────────────────────
    # DATA
    # ──────────────────────────────────────────────────────────────
    def load_data(self, *_):
        for row in self.tree.get_children():
            self.tree.delete(row)

        search = self.search_var.get().strip().lower() if hasattr(self, "search_var") else ""
        fv     = self.filter_var.get()                 if hasattr(self, "filter_var") else "all"

        count = 0
        for row in get_all_debts():
            id_, creditor, amount, currency, payment, dtype, notes, date_added, _, is_paid = row

            if fv == "علي"    and dtype   != "علي": continue
            if fv == "لي"     and dtype   != "لي":  continue
            if fv == "paid"   and not is_paid:        continue
            if fv == "unpaid" and is_paid:            continue
            if not self.prefs["show_paid_records"] and is_paid: continue
            if search and search not in creditor.lower() \
                      and search not in (notes or "").lower(): continue

            sym        = "₪" if currency == "ILS" else "$"
            amount_str = f"{sym} {amount:,.2f}"
            type_str   = "🔴 دين علي" if dtype   == "علي"  else "🟢 رصيد لي"
            pay_str    = "💵 كاش"     if payment == "cash" else "📱 PalPay"
            status_str = "✅ مسدد"    if is_paid             else "⏳ غير مسدد"

            try:
                dt       = datetime.strptime(date_added, "%Y-%m-%d %H:%M")
                date_str = dt.strftime(self.prefs["date_format"])
            except Exception:
                date_str = date_added[:10]

            tag = "paid" if is_paid else ("debt" if dtype == "علي" else "credit")
            self.tree.insert("", "end", iid=str(id_),
                values=(id_, type_str, creditor, amount_str, pay_str, date_str, status_str),
                tags=(tag,))
            count += 1

        if hasattr(self, "count_label"):
            self.count_label.config(text=f"إجمالي السجلات: {count}")
        self.update_badges()

    def update_badges(self):
        for w in self.badge_frame.winfo_children():
            w.destroy()
        C  = self.C
        af = self.AF
        fs = self.FS
        owe, owed = get_summary()

        def badge(lbl, amounts, bg):
            fr = tk.Frame(self.badge_frame, bg=bg, padx=12, pady=5)
            fr.pack(side="left", padx=4)
            parts = [f"{'₪' if c=='ILS' else '$'}{t:,.2f}" for c, t in amounts] \
                    if amounts else ["لا يوجد"]
            tk.Label(fr, text=lbl, font=(af, max(8,fs-2)), bg=bg, fg="white").pack(side="right")
            tk.Label(fr, text="  |  ".join(parts), font=(af, fs, "bold"),
                     bg=bg, fg="white").pack(side="right", padx=(0, 6))

        badge("💸 دين علي:", owe,  C["accent2"])
        badge("💰 رصيد لي:", owed, C["success"])

    # ──────────────────────────────────────────────────────────────
    # TOGGLES
    # ──────────────────────────────────────────────────────────────
    def set_type(self, val):
        self.debt_type_var.set(val)
        C = self.C
        for k, b in self._type_btns.items():
            on = k == val
            b.config(
                bg=(C["debt_color"] if k == "علي" else C["credit_color"]) if on else C["card"],
                fg="white" if on else C["text_dim"])

    def set_currency(self, val):
        self.currency_var.set(val)
        C = self.C
        for k, b in self._curr_btns.items():
            on = k == val
            b.config(
                bg=(C["accent"] if k == "ILS" else C["gold"]) if on else C["card"],
                fg=("white" if k == "ILS" else C["bg"]) if on else C["text_dim"])

    def set_payment(self, val):
        self.payment_var.set(val)
        C = self.C
        for k, b in self._pay_btns.items():
            on = k == val
            b.config(
                bg=(C["cash"] if k == "cash" else C["palpay"]) if on else C["card"],
                fg="white" if on else C["text_dim"])

    def set_filter(self, val):
        self.filter_var.set(val)
        C = self.C
        for k, b in self.filter_btns.items():
            b.config(bg=C["accent"] if k == val else C["card"],
                     fg="white"     if k == val else C["text_dim"])
        self.load_data()

    # ──────────────────────────────────────────────────────────────
    # CRUD
    # ──────────────────────────────────────────────────────────────
    def clear_form(self):
        self.creditor_var.set("")
        self.amount_var.set("")
        self.notes_text.delete("1.0", "end")
        self.set_type("علي")
        self.set_currency(self.prefs["default_currency"])
        self.set_payment(self.prefs["default_payment"])
        self.selected_id = None
        self.edit_mode   = False
        self.form_title_var.set("➕  إضافة دين جديد")
        self.save_btn.config(text="💾  حفظ")
        self.cancel_btn.pack_forget()

    def cancel_edit(self):
        self.clear_form()

    def save_debt(self):
        creditor = self.creditor_var.get().strip()
        amt_str  = self.amount_var.get().strip()
        currency = self.currency_var.get()
        payment  = self.payment_var.get()
        dtype    = self.debt_type_var.get()
        notes    = self.notes_text.get("1.0", "end-1c").strip()

        if not creditor:
            messagebox.showwarning("تنبيه", "يرجى إدخال اسم البائع أو الشخص", parent=self.root)
            return
        if not amt_str:
            messagebox.showwarning("تنبيه", "يرجى إدخال المبلغ", parent=self.root)
            return
        try:
            amount = float(amt_str.replace(",", ""))
            if amount <= 0: raise ValueError
        except ValueError:
            messagebox.showwarning("تنبيه", "يرجى إدخال مبلغ صحيح وموجب", parent=self.root)
            return

        if self.edit_mode and self.selected_id:
            conn = sqlite3.connect(DB_FILE)
            c    = conn.cursor()
            c.execute("SELECT is_paid FROM debts WHERE id=?", (self.selected_id,))
            row  = c.fetchone()
            conn.close()
            update_debt(self.selected_id, creditor, amount, currency,
                        payment, dtype, notes, row[0] if row else 0)
            self.show_toast("✅ تم تحديث السجل بنجاح")
        else:
            add_debt(creditor, amount, currency, payment, dtype, notes)
            self.show_toast("✅ تم إضافة السجل بنجاح")

        self.clear_form()
        self.load_data()

    def edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("تنبيه", "يرجى اختيار سجل للتعديل", parent=self.root)
            return
        id_ = int(sel[0])
        conn = sqlite3.connect(DB_FILE)
        c    = conn.cursor()
        c.execute("SELECT * FROM debts WHERE id=?", (id_,))
        row  = c.fetchone()
        conn.close()
        if not row: return

        _, creditor, amount, currency, payment, dtype, notes, _, _, is_paid = row
        self.selected_id = id_
        self.edit_mode   = True
        self.creditor_var.set(creditor)
        self.amount_var.set(str(amount))
        self.notes_text.delete("1.0", "end")
        self.notes_text.insert("1.0", notes or "")
        self.set_type(dtype)
        self.set_currency(currency)
        self.set_payment(payment)
        self.form_title_var.set(f"✏️  تعديل سجل #{id_}")
        self.save_btn.config(text="💾  حفظ التعديل")
        self.cancel_btn.pack(fill="x")

    def delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("تنبيه", "يرجى اختيار سجل للحذف", parent=self.root)
            return
        id_ = int(sel[0])
        conn = sqlite3.connect(DB_FILE)
        c    = conn.cursor()
        c.execute("SELECT creditor_name FROM debts WHERE id=?", (id_,))
        row  = c.fetchone()
        conn.close()
        name = row[0] if row else ""

        if self.prefs["confirm_delete"]:
            if not messagebox.askyesno("تأكيد الحذف",
                    f"هل تريد حذف سجل '{name}'؟\nلا يمكن التراجع عن هذا الإجراء.",
                    parent=self.root):
                return

        delete_debt(id_)
        self.load_data()
        if self.edit_mode and self.selected_id == id_:
            self.clear_form()
        self.show_toast("🗑️ تم حذف السجل")

    def mark_paid_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showinfo("تنبيه", "يرجى اختيار سجل", parent=self.root)
            return
        id_ = int(sel[0])
        conn = sqlite3.connect(DB_FILE)
        c    = conn.cursor()
        c.execute("SELECT creditor_name, is_paid FROM debts WHERE id=?", (id_,))
        row  = c.fetchone()
        conn.close()
        if not row: return
        name, is_paid = row

        if is_paid:
            messagebox.showinfo("معلومة", f"سجل '{name}' مسدد بالفعل", parent=self.root)
            return

        if self.prefs["confirm_paid"]:
            if not messagebox.askyesno("تأكيد السداد",
                    f"هل تم سداد دين/رصيد '{name}'؟", parent=self.root):
                return

        mark_paid(id_)
        self.load_data()
        self.show_toast("✅ تم تحديد السجل كمسدد")

    # ──────────────────────────────────────────────────────────────
    # SETTINGS  (hot-reload)
    # ──────────────────────────────────────────────────────────────
    def open_settings(self):
        SettingsWindow(self)

    def apply_prefs(self, new_prefs):
        self.prefs = new_prefs
        self.C     = self._build_colors()
        self.root.geometry(f"{new_prefs['window_width']}x{new_prefs['window_height']}")
        self.root.configure(bg=self.C["bg"])
        self.header.destroy()
        self.body.destroy()
        self._setup_fonts()
        self._setup_styles()
        self._build_ui()
        self.load_data()
        self.show_toast("✅ تم تطبيق الإعدادات")

    # ──────────────────────────────────────────────────────────────
    # TOAST
    # ──────────────────────────────────────────────────────────────
    def show_toast(self, message):
        toast = tk.Toplevel(self.root)
        toast.overrideredirect(True)
        toast.attributes("-topmost", True)
        self.root.update_idletasks()
        rx, ry = self.root.winfo_x(), self.root.winfo_y()
        rw, rh = self.root.winfo_width(), self.root.winfo_height()
        tw, th = 320, 52
        toast.geometry(f"{tw}x{th}+{rx+(rw-tw)//2}+{ry+rh-88}")
        tk.Label(toast, text=message, font=self.font_normal,
                 bg=self.C["accent"], fg="white",
                 padx=20, pady=12).pack(fill="both", expand=True)
        toast.after(2200, toast.destroy)


# ==================== ENTRY POINT ====================
def main():
    init_db()
    root = tk.Tk()
    root.configure(bg="#0F1117")
    try:
        root.iconbitmap("")
    except Exception:
        pass
    DebtManagerApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()

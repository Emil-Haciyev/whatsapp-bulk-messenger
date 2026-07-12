# =========================================
# IMPORTS
# =========================================
import tkinter as tk
from tkinter import ttk, scrolledtext, filedialog, messagebox

import pandas as pd

import threading
import time
import os
import re

from urllib.parse import quote

# =========================================
# PIL
# =========================================
try:
    from PIL import Image, ImageTk
    PIL_OK = True
except:
    PIL_OK = False

# =========================================
# SELENIUM
# =========================================
try:
    from selenium import webdriver

    from selenium.webdriver.common.by import By
    from selenium.webdriver.common.keys import Keys

    from selenium.webdriver.support.ui import WebDriverWait
    from selenium.webdriver.support import expected_conditions as EC

    from selenium.common.exceptions import TimeoutException

    from selenium.webdriver.chrome.service import Service

    from webdriver_manager.chrome import ChromeDriverManager

    SELENIUM_OK = True

except:
    SELENIUM_OK = False

# =========================================
# PATHS
# =========================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

LOGO_PNG = os.path.join(BASE_DIR, "logo_cache.png")

SESSION_DIR = os.path.join(BASE_DIR, "whatsapp_session")

# =========================================
# COLORS
# =========================================
BG = "#0a1628"
BG2 = "#0f2040"

TEXT = "#e8edf5"
MUTED = "#7a92b4"

ACCENT = "#25D366"
ACCENT2 = "#128C7E"

RED = "#e74c3c"

# =========================================
# PHONE CLEANER
# =========================================
def clean_phone(phone):

    phone = str(phone).strip()

    phone = phone.replace("+", "")
    phone = phone.replace(" ", "")

    digits = re.sub(r"\D", "", phone)

    if len(digits) == 9:
        return "994" + digits

    if len(digits) == 10 and digits.startswith("0"):
        return "994" + digits[1:]

    if digits.startswith("994"):
        return digits

    return digits

# =========================================
# LOAD CONTACTS
# =========================================
def load_contacts(filepath):

    contacts = []

    try:

        df = pd.read_excel(filepath, header=None)

        data = df.iloc[2:, [1, 2]].copy()

        data.columns = ["name", "phone"]

        data = data.dropna(subset=["phone"])

        seen = set()

        for _, row in data.iterrows():

            name = str(row["name"]).strip()

            phone = clean_phone(row["phone"])

            key = (name, phone)

            if key not in seen:

                seen.add(key)

                contacts.append({
                    "name": name,
                    "phone": phone
                })

    except Exception as e:

        print(e)

    return contacts

# =========================================
# LOGO
# =========================================
def load_logo(height=64):

    if not PIL_OK:
        return None

    try:

        if not os.path.exists(LOGO_PNG):
            return None

        img = Image.open(LOGO_PNG).convert("RGBA")

        w, h = img.size

        img = img.resize(
            (int((w / h) * height), height)
        )

        return ImageTk.PhotoImage(img)

    except:
        return None

# =========================================
# APP
# =========================================
class App:

    def __init__(self, root):

        self.root = root

        self.root.title("WhatsApp Toplu Göndərici")

        self.root.geometry("820x760")

        self.root.configure(bg=BG)

        self.contacts = []

        self.sent = set()

        self.driver = None

        self.running = False

        self.delay = tk.IntVar(value=8)

        self.excel_path = tk.StringVar()

        self.build_ui()

    # =====================================
    # BUTTON
    # =====================================
    def btn(self, parent, text, cmd,
            bg=ACCENT, fg='white',
            state='normal'):

        return tk.Button(
            parent,
            text=text,
            command=cmd,
            bg=bg,
            fg=fg,
            activebackground=ACCENT2,
            activeforeground='white',
            relief='flat',
            bd=0,
            padx=12,
            pady=6,
            cursor='hand2',
            state=state
        )

    # =====================================
    # UI
    # =====================================
    def build_ui(self):

        # HEADER
        header = tk.Frame(self.root, bg=BG)

        header.pack(fill='x', pady=10)

        self.logo_img = load_logo(64)

        if self.logo_img:

            tk.Label(
                header,
                image=self.logo_img,
                bg=BG
            ).pack(side='left', padx=12)

        text_frame = tk.Frame(header, bg=BG)

        text_frame.pack(side='left')

        tk.Label(
            text_frame,
            text="WhatsApp Toplu Göndərici for TSA",
            bg=BG,
            fg=TEXT,
            font=('Segoe UI', 18, 'bold')
        ).pack(anchor='w')

        tk.Label(
            text_frame,
            text="Selenium • WhatsApp Web",
            bg=BG,
            fg=MUTED,
            font=('Segoe UI', 9)
        ).pack(anchor='w')

        # FILE FRAME
        top = tk.Frame(self.root, bg=BG)

        top.pack(fill='x', padx=12)

        tk.Entry(
            top,
            textvariable=self.excel_path,
            width=50,
            state='readonly',
            bg=BG2,
            fg=TEXT,
            relief='flat'
        ).pack(side='left', padx=(0, 8), ipady=6)

        self.btn(
            top,
            "Excel seç",
            self.pick_file,
            bg="#1e3a5f"
        ).pack(side='left')

        self.count_lbl = tk.Label(
            top,
            text="",
            bg=BG,
            fg=ACCENT
        )

        self.count_lbl.pack(side='left', padx=10)

        # MESSAGE
        frame_msg = tk.LabelFrame(
            self.root,
            text="Mesaj",
            bg=BG2,
            fg=MUTED
        )

        frame_msg.pack(fill='x', padx=12, pady=10)

        self.msg_box = scrolledtext.ScrolledText(
            frame_msg,
            height=5,
            bg=BG,
            fg=TEXT,
            insertbackground=TEXT,
            relief='flat',
            font=('Segoe UI', 10)
        )

        self.msg_box.pack(fill='x', padx=5, pady=5)

        self.msg_box.insert(
            '1.0',
            "Salam hörmətli valideyn."
        )

        # CONTROLS
        controls = tk.Frame(self.root, bg=BG)

        controls.pack(fill='x', padx=12)

        tk.Label(
            controls,
            text="Fasilə:",
            bg=BG,
            fg=MUTED
        ).pack(side='left')

        tk.Spinbox(
            controls,
            from_=5,
            to=60,
            textvariable=self.delay,
            width=5,
            bg=BG2,
            fg=TEXT,
            relief='flat'
        ).pack(side='left', padx=5)

        self.start_btn = self.btn(
            controls,
            "Başlat",
            self.start_thread
        )

        self.start_btn.pack(side='left', padx=10)

        self.stop_btn = self.btn(
            controls,
            "Dayandır",
            self.stop,
            bg=RED,
            state='disabled'
        )

        self.stop_btn.pack(side='left')

        # PROGRESS
        self.progress_var = tk.DoubleVar()

        self.progress = ttk.Progressbar(
            self.root,
            variable=self.progress_var,
            maximum=1
        )

        self.progress.pack(fill='x', padx=12, pady=10)

        self.progress_lbl = tk.Label(
            self.root,
            text="0 / 0",
            bg=BG,
            fg=MUTED
        )

        self.progress_lbl.pack(anchor='e', padx=12)

        # TABLE
        cols = ("Ad", "Nömrə", "Status")

        self.tree = ttk.Treeview(
            self.root,
            columns=cols,
            show='headings',
            height=12
        )

        for col in cols:
            self.tree.heading(col, text=col)

        self.tree.pack(
            fill='both',
            expand=True,
            padx=12,
            pady=10
        )

        # LOG
        log_frame = tk.LabelFrame(
            self.root,
            text="Log",
            bg=BG2,
            fg=MUTED
        )

        log_frame.pack(fill='x', padx=12, pady=(0, 12))

        self.log_box = scrolledtext.ScrolledText(
            log_frame,
            height=6,
            bg='#06101d',
            fg='#d6e2ff',
            relief='flat',
            font=('Consolas', 9)
        )

        self.log_box.pack(fill='x', padx=5, pady=5)

    # =====================================
    # LOG
    # =====================================
    def log(self, text):

        self.log_box.insert('end', text)

        self.log_box.see('end')

        self.root.update_idletasks()

    # =====================================
    # PICK FILE
    # =====================================
    def pick_file(self):

        path = filedialog.askopenfilename(
            title="Excel seç",
            filetypes=[("Excel", "*.xlsx *.xls")]
        )

        if not path:
            return

        self.excel_path.set(path)

        self.contacts = load_contacts(path)

        self.refresh_table()

        self.count_lbl.config(
            text=f"{len(self.contacts)} kontakt"
        )

        self.log(
            f"✅ {len(self.contacts)} kontakt yükləndi\n"
        )

    # =====================================
    # REFRESH TABLE
    # =====================================
    def refresh_table(self):

        self.tree.delete(*self.tree.get_children())

        for c in self.contacts:

            self.tree.insert(
                '',
                'end',
                values=(
                    c['name'],
                    '+' + c['phone'],
                    'Hazır'
                )
            )

    # =====================================
    # UPDATE PROGRESS
    # =====================================
    def update_progress(self):

        total = len(self.contacts)

        done = len(self.sent)

        self.progress.config(
            maximum=max(total, 1)
        )

        self.progress_var.set(done)

        self.progress_lbl.config(
            text=f"{done} / {total}"
        )

    # =====================================
    # START THREAD
    # =====================================
    def start_thread(self):

        if not SELENIUM_OK:

            messagebox.showerror(
                "Xəta",
                "pip install selenium webdriver-manager pandas openpyxl pillow"
            )

            return

        if not self.contacts:

            messagebox.showerror(
                "Xəta",
                "Kontakt yoxdur"
            )

            return

        self.running = True

        self.start_btn.config(state='disabled')

        self.stop_btn.config(state='normal')

        threading.Thread(
            target=self.run_selenium,
            daemon=True
        ).start()

    # =====================================
    # STOP
    # =====================================
    def stop(self):

        self.running = False

        self.log("⏹ Dayandırıldı\n")

    # =====================================
    # SELENIUM
    # =====================================
    def run_selenium(self):

        try:

            self.log("🌐 Chrome açılır...\n")

            options = webdriver.ChromeOptions()

            options.add_argument(
                f'--user-data-dir={SESSION_DIR}'
            )

            options.add_experimental_option(
                "excludeSwitches",
                ["enable-logging"]
            )

            self.driver = webdriver.Chrome(
                service=Service(
                    ChromeDriverManager().install()
                ),
                options=options
            )

            self.driver.maximize_window()

            self.driver.get(
                "https://web.whatsapp.com"
            )

        except Exception as e:

            self.log(f"❌ Chrome xətası: {e}\n")

            self.finish()

            return

        self.log("📱 QR scan edin...\n")

        try:

            WebDriverWait(self.driver, 90).until(
                EC.presence_of_element_located(
                    (
                        By.XPATH,
                        '//div[@id="pane-side"]'
                    )
                )
            )

            self.log("✅ WhatsApp giriş edildi\n")

        except TimeoutException:

            self.log("❌ QR timeout\n")

            self.finish()

            return

        msg = self.msg_box.get(
            '1.0',
            'end'
        ).strip()

        encoded_msg = quote(msg)

        delay = self.delay.get()

        for i, c in enumerate(self.contacts):

            if not self.running:
                break

            phone = c['phone']

            name = c['name']

            self.log(
                f"📤 Göndərilir: {name}\n"
            )

            try:

                url = (
                    f"https://web.whatsapp.com/send?"
                    f"phone={phone}&text={encoded_msg}"
                )

                self.driver.get(url)

                # CHAT LOAD
                time.sleep(6)

                # MESSAGE BOX
                input_box = WebDriverWait(self.driver, 30).until(
                    EC.presence_of_element_located(
                        (
                            By.XPATH,
                            '//footer//div[@contenteditable="true"]'
                        )
                    )
                )

                # FOCUS
                input_box.click()

                time.sleep(1)

                # ENTER
                input_box.send_keys(Keys.ENTER)

                self.sent.add(i)

                self.tree.item(
                    self.tree.get_children()[i],
                    values=(
                        name,
                        '+' + phone,
                        '✅ Göndərildi'
                    )
                )

                self.update_progress()

                self.log(
                    f"✅ OK: {name}\n"
                )

            except Exception as e:

                self.tree.item(
                    self.tree.get_children()[i],
                    values=(
                        name,
                        '+' + phone,
                        '❌ Xəta'
                    )
                )

                self.log(
                    f"❌ {name}: {e}\n"
                )

            time.sleep(delay)

        self.log("🎉 Tamamlandı\n")

        self.finish()

    # =====================================
    # FINISH
    # =====================================
    def finish(self):

        self.running = False

        self.root.after(
            0,
            lambda: self.start_btn.config(state='normal')
        )

        self.root.after(
            0,
            lambda: self.stop_btn.config(state='disabled')
        )

# =========================================
# MAIN
# =========================================
if __name__ == '__main__':

    root = tk.Tk()

    app = App(root)

    root.mainloop()
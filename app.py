import os
import sys
import json
import time
import threading
import subprocess
import webbrowser
from datetime import datetime
import winreg
from tkinter import messagebox

import psutil
from PIL import Image, ImageDraw
import customtkinter as ctk
from winotify import Notification, audio

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

# Палитра
BG_MAIN = "#111318"
BG_SIDEBAR = "#161920"
BG_CARD = "#1c2029"
BG_HOVER = "#252a36"
ACCENT_RED = "#ff2a4b"
ACCENT_RED_HOVER = "#d91e3b"
ACCENT_GREEN = "#10b981"
ACCENT_YELLOW = "#f59e0b"
TEXT_MAIN = "#f3f4f6"
TEXT_DIM = "#9ca3af"

APP_VERSION = "v1.0"
WHITELIST_FILE = "whitelist.json"
CONFIG_FILE = "config.json"

SYSTEM_PATH_PREFIXES = (
    r"c:\windows\system32",
    r"c:\windows\syswow64",
    r"c:\windows\systemapps",
    r"c:\program files\windowsapps",
)

DEFAULT_WHITELIST = [
    # Ядро и базовые службы Windows
    "system idle process", "system", "registry", "smss.exe", "csrss.exe",
    "wininit.exe", "services.exe", "lsass.exe", "svchost.exe", "fontdrvhost.exe",
    "winlogon.exe", "dwm.exe", "explorer.exe", "taskhostw.exe", "sihost.exe",
    "runtimebroker.exe", "searchhost.exe", "startmenuexperiencehost.exe",
    "shellexperiencehost.exe", "ctfmon.exe", "dllhost.exe", "wmiprvse.exe",
    "audiodg.exe", "textinputhost.exe", "smartscreen.exe", "applicationframehost.exe",
    "backgroundtaskhost.exe", "searchprotocolhost.exe", "werfault.exe", "softlandingtask.exe",
    # Скриншоты (Win+Shift+S / Ножницы)
    "snippingtool.exe", "screenclippinghost.exe", "screensketch.exe",
    # Консоль и терминал
    "conhost.exe", "cmd.exe", "powershell.exe", "pwsh.exe",
    "windowsterminal.exe", "openconsole.exe", "wt.exe",
    # Утилиты и среда
    "regedit.exe", "taskmgr.exe", "mmc.exe",
    "python.exe", "pythonw.exe", "code.exe", "devenv.exe",
    # Браузеры и мессенджеры
    "chrome.exe", "msedge.exe", "firefox.exe", "telegram.exe", "discord.exe"
]

DEFAULT_CONFIG = {
    "reaction_mode": "suspend",   # "notify" | "suspend" | "kill"
    "poll_interval": 0.5,         # 0.25 | 0.5 | 1.0 | 2.0
    "autostart": False,
    "minimize_to_tray": False,
    "notifications_enabled": True,
    "events_limit": 100,          # 50 | 100 | 200
    "language": "ru",             # "ru" | "en"
}

TRANSLATIONS = {
    "ru": {
        "nav_events": "Перехваченные события",
        "nav_processes": "Процессы",
        "nav_autorun": "Автозагрузка",
        "nav_whitelist": "Белый список",
        "nav_settings": "Настройки",
        "nav_credits": "Разработчик",
        "title_events": "Перехваченные события",
        "title_processes": "Процессы",
        "title_autorun": "Автозагрузка (Реестр)",
        "title_whitelist": "Белый список",
        "title_settings": "Настройки",
        "title_credits": "Разработчик",
        "sys_utils": "СИСТЕМНЫЕ УТИЛИТЫ",
        "regedit": "Редактор реестра",
        "test_toast": "Тест Toast",
        "refresh": "Обновить",
        "delete": "Удалить",
        "add": "Добавить",
        "kill": "Убить",
        "resume": "Разморозить",
        "to_wl": "В белый список",
        "open_folder": "Открыть папку",
        "events_count": "Событий зафиксировано:",
        "no_events": "Пока нет событий.\nСистемные папки Windows\nигнорируются автоматически.",
        "pick_event": "Выбери событие слева",
        "in_cache": "В кэше:",
        "found_entries": "Найдено записей:",
        "no_autorun": "Записи в HKCU\\Run и HKLM\\Run не найдены.",
        "wl_placeholder": "Имя процесса (например, steam.exe)",
        # Настройки
        "set_monitoring": "Мониторинг и реакция",
        "set_reaction": "Реакция по умолчанию:",
        "mode_notify": "Только уведомлять",
        "mode_suspend": "Замораживать (suspend)",
        "mode_kill": "Завершать (kill)",
        "set_interval": "Интервал опроса процессов:",
        "set_notifications": "Toast-уведомления Windows",
        "set_system": "Поведение и система",
        "set_autostart": "Запускать XtremeTool вместе с Windows",
        "set_tray": "Сворачивать в трей вместо выхода (задел)",
        "set_history": "История событий",
        "set_limit": "Лимит хранимых записей:",
        "set_clear_log": "Очистить лог событий",
        "set_lang": "Язык интерфейса:",
        "set_about": "О программе",
        "set_about_text": f"XtremeTool {APP_VERSION} — тестовая версия программы. Возможны баги и доработки.",
        "cleared_msg": "История событий очищена.",
        # Разработчик
        "dev_role": "Создатель и разработчик XtremeTool",
        "dev_desc": "Пятёрка, слей, победа",
    },
    "en": {
        "nav_events": "Captured Events",
        "nav_processes": "Processes",
        "nav_autorun": "Autorun",
        "nav_whitelist": "Whitelist",
        "nav_settings": "Settings",
        "nav_credits": "Developer",
        "title_events": "Captured Events",
        "title_processes": "Processes",
        "title_autorun": "Autorun (Registry)",
        "title_whitelist": "Whitelist",
        "title_settings": "Settings",
        "title_credits": "Developer",
        "sys_utils": "SYSTEM TOOLS",
        "regedit": "Registry Editor",
        "test_toast": "Test Toast",
        "refresh": "Refresh",
        "delete": "Delete",
        "add": "Add",
        "kill": "Kill",
        "resume": "Resume",
        "to_wl": "Whitelist",
        "open_folder": "Open Folder",
        "events_count": "Events captured:",
        "no_events": "No events yet.\nWindows system folders\nare ignored automatically.",
        "pick_event": "Select an event on the left",
        "in_cache": "Cached:",
        "found_entries": "Entries found:",
        "no_autorun": "No entries found in HKCU\\Run or HKLM\\Run.",
        "wl_placeholder": "Process name (e.g. steam.exe)",
        # Settings
        "set_monitoring": "Monitoring & Reaction",
        "set_reaction": "Default reaction:",
        "mode_notify": "Notify only",
        "mode_suspend": "Suspend",
        "mode_kill": "Kill",
        "set_interval": "Process poll interval:",
        "set_notifications": "Windows Toast notifications",
        "set_system": "Behavior & System",
        "set_autostart": "Run XtremeTool with Windows",
        "set_tray": "Minimize to tray on close (placeholder)",
        "set_history": "Events History",
        "set_limit": "Max stored events:",
        "set_clear_log": "Clear events log",
        "set_lang": "Language:",
        "set_about": "About",
        "set_about_text": f"XtremeTool {APP_VERSION} — test build. Bugs and updates may occur.",
        "cleared_msg": "Events history cleared.",
        # Developer
        "dev_role": "Creator & Developer of XtremeTool",
        "dev_desc": "For questions, bugs, and suggestions reach out below:",
    }
}


def resource_path(relative_path):
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, relative_path)
    return os.path.join(os.path.abspath("."), relative_path)


def load_config():
    cfg = dict(DEFAULT_CONFIG)
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    cfg.update(data)
        except Exception:
            pass
    return cfg


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


def set_app_autostart(enabled):
    """Добавляет или удаляет XtremeTool из HKCU\\Run."""
    key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = "XtremeTool"
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
            if enabled:
                if getattr(sys, "frozen", False):
                    cmd = f'"{sys.executable}"'
                else:
                    cmd = f'"{sys.executable}" "{os.path.abspath(__file__)}"'
                winreg.SetValueEx(key, app_name, 0, winreg.REG_SZ, cmd)
            else:
                try:
                    winreg.DeleteValue(key, app_name)
                except FileNotFoundError:
                    pass
    except Exception as e:
        messagebox.showwarning("XtremeTool", f"Не удалось обновить автозапуск:\n{e}")


def load_whitelist():
    if os.path.exists(WHITELIST_FILE):
        try:
            with open(WHITELIST_FILE, "r", encoding="utf-8") as f:
                saved = set(x.lower() for x in json.load(f))
                return saved | set(DEFAULT_WHITELIST)
        except Exception:
            pass
    wl = set(DEFAULT_WHITELIST)
    save_whitelist(wl)
    return wl


def save_whitelist(wl_set):
    with open(WHITELIST_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(list(wl_set)), f, indent=2, ensure_ascii=False)


def read_autorun_registry():
    entries = []
    locations = [
        (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKCU\\Run"),
        (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKLM\\Run"),
    ]
    for root, path, label in locations:
        try:
            with winreg.OpenKey(root, path, 0, winreg.KEY_READ) as key:
                i = 0
                while True:
                    try:
                        name, value, _ = winreg.EnumValue(key, i)
                        entries.append({
                            "root": root,
                            "path": path,
                            "scope": label,
                            "name": name,
                            "command": str(value)
                        })
                        i += 1
                    except OSError:
                        break
        except OSError:
            pass
    return entries


def delete_autorun_entry(entry):
    with winreg.OpenKey(entry["root"], entry["path"], 0, winreg.KEY_SET_VALUE) as key:
        winreg.DeleteValue(key, entry["name"])


def snapshot_processes():
    procs = []
    for p in psutil.process_iter(["pid", "name", "status"]):
        try:
            procs.append(p.info)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    procs.sort(key=lambda x: (x["name"] or "").lower())
    return procs


class SplashScreen(ctk.CTkToplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.overrideredirect(True)
        self.configure(fg_color=BG_MAIN)

        w, h = 380, 200
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        self.geometry(f"{w}x{h}+{(sw - w) // 2}+{(sh - h) // 2}")

        try:
            pil_img = Image.open(resource_path("logo.ico"))
            self.splash_logo = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(42, 42))
            ctk.CTkLabel(self, image=self.splash_logo, text="").pack(pady=(22, 6))
        except Exception:
            pass

        ctk.CTkLabel(
            self, text="XTREMETOOL", font=ctk.CTkFont(size=18, weight="bold"), text_color=TEXT_MAIN
        ).pack(pady=(0, 2))
        self.status_lbl = ctk.CTkLabel(
            self, text="Инициализация...", font=ctk.CTkFont(size=12), text_color=TEXT_DIM
        )
        self.status_lbl.pack(pady=(0, 12))

        self.progress = ctk.CTkProgressBar(
            self, width=280, height=6, progress_color=ACCENT_RED, fg_color=BG_CARD
        )
        self.progress.pack(pady=4)
        self.progress.set(0)

        self.lift()
        self.attributes("-topmost", True)
        self.update()

    def update_status(self, text, value):
        self.status_lbl.configure(text=text)
        self.progress.set(value)
        self.update()


class XtremeToolApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.withdraw()

        self.config_data = load_config()
        self.lang = self.config_data.get("language", "ru")

        self.title("XtremeTool")
        self.geometry("1040x640")
        self.minsize(880, 540)
        self.configure(fg_color=BG_MAIN)
        self._apply_window_icon()

        # Загрузка кастомного шрифта VT323 для ника
        self.nick_font_family = "Consolas"
        try:
            font_path = resource_path("VT323-Regular.ttf")
            if os.path.exists(font_path):
                ctk.FontManager.load_font(font_path)
                self.nick_font_family = "VT323"
        except Exception:
            pass

        self.whitelist = set()
        self.cached_processes = []
        self.cached_autorun = []
        self.known_pids = set()
        self.events = []
        self.selected_event = None
        self.pages = {}
        self.current_page = "events"

        self.notifications_enabled = ctk.BooleanVar(value=self.config_data.get("notifications_enabled", True))
        self.autostart_var = ctk.BooleanVar(value=self.config_data.get("autostart", False))
        self.tray_var = ctk.BooleanVar(value=self.config_data.get("minimize_to_tray", False))
        self.monitoring = True

        self.splash = SplashScreen(self)
        self.after(50, self._start_preload)

    def t(self, key):
        return TRANSLATIONS.get(self.lang, TRANSLATIONS["ru"]).get(key, key)

    def _apply_window_icon(self):
        try:
            self.iconbitmap(resource_path("logo.ico"))
        except Exception:
            pass

    def _start_preload(self):
        threading.Thread(target=self._preload_data, daemon=True).start()

    def _preload_data(self):
        self.after(0, lambda: self.splash.update_status("Загрузка белого списка...", 0.2))
        self.whitelist = load_whitelist()

        self.after(0, lambda: self.splash.update_status("Снимок активных процессов...", 0.45))
        self.cached_processes = snapshot_processes()
        self.known_pids = {p["pid"] for p in self.cached_processes}

        self.after(0, lambda: self.splash.update_status("Сканирование автозагрузки...", 0.7))
        self.cached_autorun = read_autorun_registry()

        self.after(0, self._build_all_ui)

    def _build_all_ui(self):
        self.splash.update_status("Подготовка интерфейса...", 0.9)
        self._build_layout()
        self._build_all_pages()
        self._show_page(self.current_page)
        self.splash.update_status("Готово!", 1.0)
        self.after(150, self._finish_startup)

    def _build_all_pages(self):
        for w in self.page_container.winfo_children():
            w.destroy()
        self.pages.clear()
        self._build_events_page()
        self._build_processes_page()
        self._build_autorun_page()
        self._build_whitelist_page()
        self._build_settings_page()
        self._build_credits_page()

    def _rebuild_language(self):
        for w in self.winfo_children():
            w.destroy()
        self._build_layout()
        self._build_all_pages()
        self._show_page(self.current_page)

    def _finish_startup(self):
        self.splash.destroy()
        self.deiconify()
        self._apply_window_icon()
        self.after(250, self._apply_window_icon)

        threading.Thread(target=self._monitor_loop, daemon=True).start()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    def _build_layout(self):
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # ---------- SIDEBAR ----------
        self.sidebar = ctk.CTkFrame(self, width=215, corner_radius=0, fg_color=BG_SIDEBAR)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)

        logo_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        logo_frame.pack(fill="x", padx=10, pady=(12, 8))

        try:
            pil_banner = Image.open(resource_path("banner.png"))
            self.sidebar_banner = ctk.CTkImage(
                light_image=pil_banner, dark_image=pil_banner, size=(190, 80)
            )
            ctk.CTkLabel(logo_frame, image=self.sidebar_banner, text="").pack()
        except Exception:
            ctk.CTkLabel(
                logo_frame, text="XTREMETOOL",
                font=ctk.CTkFont(size=16, weight="bold"), text_color=TEXT_MAIN
            ).pack(pady=10)

        self.nav_buttons = {}
        for key, label_key in [
            ("events", "nav_events"),
            ("processes", "nav_processes"),
            ("autorun", "nav_autorun"),
            ("whitelist", "nav_whitelist"),
            ("settings", "nav_settings"),
            ("credits", "nav_credits"),
        ]:
            btn = ctk.CTkButton(
                self.sidebar, text=self.t(label_key), anchor="w", height=36, corner_radius=6,
                fg_color="transparent", hover_color=BG_HOVER, text_color=TEXT_DIM,
                font=ctk.CTkFont(size=13), command=lambda k=key: self._show_page(k)
            )
            btn.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = btn

        tools_frame = ctk.CTkFrame(self.sidebar, fg_color=BG_CARD, corner_radius=8)
        tools_frame.pack(side="bottom", fill="x", padx=10, pady=12)
        ctk.CTkLabel(
            tools_frame, text=self.t("sys_utils"),
            font=ctk.CTkFont(size=10, weight="bold"), text_color=TEXT_DIM
        ).pack(anchor="w", padx=10, pady=(8, 4))

        ctk.CTkButton(
            tools_frame, text="CMD", height=28, fg_color=BG_SIDEBAR, hover_color=BG_HOVER,
            command=lambda: subprocess.Popen(["cmd.exe"], creationflags=subprocess.CREATE_NEW_CONSOLE)
        ).pack(fill="x", padx=8, pady=2)

        ctk.CTkButton(
            tools_frame, text="PowerShell", height=28, fg_color=BG_SIDEBAR, hover_color=BG_HOVER,
            command=lambda: subprocess.Popen(["powershell.exe"], creationflags=subprocess.CREATE_NEW_CONSOLE)
        ).pack(fill="x", padx=8, pady=2)

        ctk.CTkButton(
            tools_frame, text=self.t("regedit"), height=28, fg_color=BG_SIDEBAR, hover_color=BG_HOVER,
            command=lambda: subprocess.Popen(["regedit.exe"])
        ).pack(fill="x", padx=8, pady=(2, 8))

        # ---------- MAIN AREA ----------
        self.content = ctk.CTkFrame(self, fg_color=BG_MAIN, corner_radius=0)
        self.content.grid(row=0, column=1, sticky="nsew", padx=18, pady=14)
        self.content.grid_columnconfigure(0, weight=1)
        self.content.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self.content, fg_color="transparent")
        header.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        self.page_title = ctk.CTkLabel(
            header, text=self.t("title_events"),
            font=ctk.CTkFont(size=20, weight="bold"), text_color=TEXT_MAIN
        )
        self.page_title.pack(side="left")

        ctk.CTkButton(
            header, text=self.t("test_toast"), width=100, height=30,
            fg_color=BG_CARD, hover_color=BG_HOVER, command=self._test_toast
        ).pack(side="right")

        self.page_container = ctk.CTkFrame(self.content, fg_color="transparent")
        self.page_container.grid(row=1, column=0, sticky="nsew")
        self.page_container.grid_columnconfigure(0, weight=1)
        self.page_container.grid_rowconfigure(0, weight=1)

    def _show_page(self, key):
        self.current_page = key
        for k, btn in self.nav_buttons.items():
            btn.configure(fg_color=BG_CARD if k == key else "transparent",
                          text_color=TEXT_MAIN if k == key else TEXT_DIM)
        self.page_title.configure(text=self.t(f"title_{key}"))
        self.pages[key].tkraise()

    # ---------- ВКЛАДКА: ПЕРЕХВАЧЕННЫЕ СОБЫТИЯ ----------
    def _build_events_page(self):
        page = ctk.CTkFrame(self.page_container, fg_color=BG_MAIN)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        self.pages["events"] = page

        top = ctk.CTkFrame(page, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.events_count_lbl = ctk.CTkLabel(top, text=f"{self.t('events_count')} 0", text_color=TEXT_DIM)
        self.events_count_lbl.pack(side="left")
        ctk.CTkButton(
            top, text=self.t("refresh"), width=100, height=28,
            fg_color=BG_CARD, hover_color=BG_HOVER, command=self._populate_events
        ).pack(side="right")

        body = ctk.CTkFrame(page, fg_color="transparent")
        body.grid(row=1, column=0, sticky="nsew")
        body.grid_columnconfigure(0, weight=1)
        body.grid_columnconfigure(1, weight=2)
        body.grid_rowconfigure(0, weight=1)

        self.events_list = ctk.CTkScrollableFrame(body, fg_color=BG_CARD, corner_radius=8)
        self.events_list.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.detail_box = ctk.CTkFrame(body, fg_color=BG_CARD, corner_radius=8)
        self.detail_box.grid(row=0, column=1, sticky="nsew")

        self._populate_events()

    def _populate_events(self):
        self.events_count_lbl.configure(text=f"{self.t('events_count')} {len(self.events)}")
        for w in self.events_list.winfo_children():
            w.destroy()

        if not self.events:
            ctk.CTkLabel(self.events_list, text=self.t("no_events"), text_color=TEXT_DIM).pack(pady=30)
        else:
            for ev in reversed(self.events):
                color = ACCENT_RED if ev["status"] == "УБИТ" else (ACCENT_YELLOW if ev["status"] == "ПРИОСТАНОВЛЕН" else ACCENT_GREEN)
                ctk.CTkButton(
                    self.events_list,
                    text=f"{ev['name']} (PID {ev['pid']})\n{ev['time']} • {ev['status']}",
                    anchor="w", fg_color=BG_SIDEBAR, hover_color=BG_HOVER, text_color=TEXT_MAIN,
                    border_width=1, border_color=color,
                    command=lambda e=ev: self._show_event_detail(e)
                ).pack(fill="x", padx=4, pady=3)

        target = self.selected_event or (self.events[-1] if self.events else None)
        if target and target in self.events:
            self._show_event_detail(target)
        else:
            for w in self.detail_box.winfo_children():
                w.destroy()
            ctk.CTkLabel(self.detail_box, text=self.t("pick_event"), text_color=TEXT_DIM).pack(expand=True)

    def _show_event_detail(self, ev):
        self.selected_event = ev
        for w in self.detail_box.winfo_children():
            w.destroy()

        ctk.CTkLabel(self.detail_box, text=ev["name"], font=ctk.CTkFont(size=18, weight="bold"), text_color=TEXT_MAIN).pack(anchor="w", padx=16, pady=(16, 2))
        ctk.CTkLabel(
            self.detail_box,
            text=f"PID: {ev['pid']} • {ev['status']} • {ev['time']}",
            text_color=ACCENT_RED if ev["status"] != "РАЗРЕШЁН" else ACCENT_GREEN
        ).pack(anchor="w", padx=16, pady=(0, 10))

        ctk.CTkLabel(self.detail_box, text=f"Путь: {ev['exe']}", text_color=TEXT_DIM, wraplength=420, justify="left").pack(anchor="w", padx=16, pady=2)
        ctk.CTkLabel(self.detail_box, text=f"Parent: {ev['parent']}", text_color=TEXT_DIM).pack(anchor="w", padx=16, pady=(2, 10))

        for s in ev["steps"]:
            ctk.CTkLabel(self.detail_box, text=f"• {s}", text_color=TEXT_MAIN, anchor="w").pack(fill="x", padx=16, pady=1)

        btns = ctk.CTkFrame(self.detail_box, fg_color="transparent")
        btns.pack(fill="x", padx=16, pady=16)
        ctk.CTkButton(btns, text=self.t("kill"), width=90, fg_color=ACCENT_RED, hover_color=ACCENT_RED_HOVER, command=lambda: self._kill_ev(ev)).pack(side="left", padx=(0, 6))
        ctk.CTkButton(btns, text=self.t("resume"), width=110, fg_color=BG_HOVER, command=lambda: self._resume_ev(ev)).pack(side="left", padx=(0, 6))
        ctk.CTkButton(btns, text=self.t("to_wl"), width=120, fg_color="#1f3a2e", hover_color="#254a3a", text_color=ACCENT_GREEN, command=lambda: self._wl_ev(ev)).pack(side="left")

        if ev["exe"] and os.path.exists(ev["exe"]):
            ctk.CTkButton(
                self.detail_box, text=self.t("open_folder"), fg_color=BG_SIDEBAR, hover_color=BG_HOVER,
                command=lambda p=ev["exe"]: subprocess.Popen(f'explorer /select,"{p}"')
            ).pack(anchor="w", padx=16)

    def _kill_ev(self, ev):
        try:
            psutil.Process(ev["pid"]).kill()
            ev["status"] = "УБИТ"
            ev["steps"].append(f"[{datetime.now().strftime('%H:%M:%S')}] Killed")
        except psutil.AccessDenied:
            messagebox.showwarning("XtremeTool", "Нужны права администратора.")
        except psutil.NoSuchProcess:
            ev["status"] = "ЗАВЕРШЁН"
        self._populate_events()

    def _resume_ev(self, ev):
        try:
            psutil.Process(ev["pid"]).resume()
            ev["status"] = "РАЗМОРОЖЕН"
        except Exception as e:
            messagebox.showwarning("XtremeTool", str(e))
        self._populate_events()

    def _wl_ev(self, ev):
        self.whitelist.add(ev["name"].lower())
        save_whitelist(self.whitelist)
        self._populate_whitelist()
        try:
            psutil.Process(ev["pid"]).resume()
        except Exception:
            pass
        ev["status"] = "РАЗРЕШЁН"
        self._populate_events()

    # ---------- ВКЛАДКА: ПРОЦЕССЫ ----------
    def _build_processes_page(self):
        page = ctk.CTkFrame(self.page_container, fg_color=BG_MAIN)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        self.pages["processes"] = page

        top = ctk.CTkFrame(page, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.proc_count_lbl = ctk.CTkLabel(top, text="", text_color=TEXT_DIM)
        self.proc_count_lbl.pack(side="left")
        ctk.CTkButton(top, text=self.t("refresh"), width=100, height=28, fg_color=BG_CARD, hover_color=BG_HOVER, command=self._refresh_processes).pack(side="right")

        self.proc_scroll = ctk.CTkScrollableFrame(page, fg_color=BG_CARD, corner_radius=8)
        self.proc_scroll.grid(row=1, column=0, sticky="nsew")
        self._populate_processes()

    def _populate_processes(self):
        self.proc_count_lbl.configure(text=f"{self.t('in_cache')} {len(self.cached_processes)}")
        for w in self.proc_scroll.winfo_children():
            w.destroy()
        for info in self.cached_processes[:120]:
            row = ctk.CTkFrame(self.proc_scroll, fg_color=BG_SIDEBAR, corner_radius=4)
            row.pack(fill="x", padx=4, pady=2)
            ctk.CTkLabel(row, text=info["name"], width=250, anchor="w", text_color=TEXT_MAIN).pack(side="left", padx=10, pady=4)
            ctk.CTkLabel(row, text=f"PID: {info['pid']}", width=90, anchor="w", text_color=TEXT_DIM).pack(side="left")
            ctk.CTkButton(
                row, text=self.t("kill"), width=70, height=24, fg_color=ACCENT_RED, hover_color=ACCENT_RED_HOVER,
                command=lambda pid=info["pid"]: self._kill_pid(pid)
            ).pack(side="right", padx=6, pady=4)

    def _refresh_processes(self):
        self.cached_processes = snapshot_processes()
        self._populate_processes()

    def _kill_pid(self, pid):
        try:
            psutil.Process(pid).kill()
            self._refresh_processes()
        except Exception as e:
            messagebox.showwarning("XtremeTool", str(e))

    # ---------- ВКЛАДКА: АВТОЗАГРУЗКА ----------
    def _build_autorun_page(self):
        page = ctk.CTkFrame(self.page_container, fg_color=BG_MAIN)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        self.pages["autorun"] = page

        top = ctk.CTkFrame(page, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.ar_count_lbl = ctk.CTkLabel(top, text="", text_color=TEXT_DIM)
        self.ar_count_lbl.pack(side="left")
        ctk.CTkButton(top, text=self.t("refresh"), width=100, height=28, fg_color=BG_CARD, hover_color=BG_HOVER, command=self._refresh_autorun).pack(side="right")

        self.ar_scroll = ctk.CTkScrollableFrame(page, fg_color=BG_CARD, corner_radius=8)
        self.ar_scroll.grid(row=1, column=0, sticky="nsew")
        self._populate_autorun()

    def _populate_autorun(self):
        self.ar_count_lbl.configure(text=f"{self.t('found_entries')} {len(self.cached_autorun)}")
        for w in self.ar_scroll.winfo_children():
            w.destroy()
        if not self.cached_autorun:
            ctk.CTkLabel(self.ar_scroll, text=self.t("no_autorun"), text_color=TEXT_DIM).pack(pady=30)
            return
        for e in self.cached_autorun:
            card = ctk.CTkFrame(self.ar_scroll, fg_color=BG_SIDEBAR, corner_radius=6)
            card.pack(fill="x", padx=6, pady=3)
            info = ctk.CTkFrame(card, fg_color="transparent")
            info.pack(side="left", fill="x", expand=True, padx=10, pady=6)
            ctk.CTkLabel(info, text=f"{e['name']}  ({e['scope']})", font=ctk.CTkFont(size=13, weight="bold"), text_color=TEXT_MAIN, anchor="w").pack(anchor="w")
            ctk.CTkLabel(info, text=e["command"], font=ctk.CTkFont(size=11), text_color=TEXT_DIM, wraplength=480, justify="left").pack(anchor="w")
            ctk.CTkButton(
                card, text=self.t("delete"), width=80, height=28, fg_color=ACCENT_RED, hover_color=ACCENT_RED_HOVER,
                command=lambda entry=e: self._remove_autorun(entry)
            ).pack(side="right", padx=10)

    def _refresh_autorun(self):
        self.cached_autorun = read_autorun_registry()
        self._populate_autorun()

    def _remove_autorun(self, entry):
        if not messagebox.askyesno("XtremeTool", f"Удалить '{entry['name']}' из {entry['scope']}?"):
            return
        try:
            delete_autorun_entry(entry)
            self._refresh_autorun()
        except PermissionError:
            messagebox.showwarning("XtremeTool", "Недостаточно прав для удаления из HKLM. Запусти XtremeTool от имени администратора.")
        except Exception as e:
            messagebox.showwarning("XtremeTool", f"Ошибка: {e}")

    # ---------- ВКЛАДКА: БЕЛЫЙ СПИСОК ----------
    def _build_whitelist_page(self):
        page = ctk.CTkFrame(self.page_container, fg_color=BG_MAIN)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        page.grid_rowconfigure(1, weight=1)
        self.pages["whitelist"] = page

        top = ctk.CTkFrame(page, fg_color="transparent")
        top.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        self.wl_input = ctk.CTkEntry(top, placeholder_text=self.t("wl_placeholder"), width=300)
        self.wl_input.pack(side="left", padx=(0, 8))
        ctk.CTkButton(top, text=self.t("add"), fg_color=ACCENT_RED, hover_color=ACCENT_RED_HOVER, command=self._add_wl).pack(side="left")

        self.wl_scroll = ctk.CTkScrollableFrame(page, fg_color=BG_CARD, corner_radius=8)
        self.wl_scroll.grid(row=1, column=0, sticky="nsew")
        self._populate_whitelist()

    def _populate_whitelist(self):
        for w in self.wl_scroll.winfo_children():
            w.destroy()
        for name in sorted(self.whitelist):
            row = ctk.CTkFrame(self.wl_scroll, fg_color=BG_SIDEBAR, corner_radius=4)
            row.pack(fill="x", padx=4, pady=2)
            ctk.CTkLabel(row, text=name, text_color=TEXT_MAIN).pack(side="left", padx=10, pady=4)
            ctk.CTkButton(
                row, text=self.t("delete"), width=70, height=24, fg_color=BG_HOVER,
                command=lambda n=name: self._del_wl(n)
            ).pack(side="right", padx=6, pady=4)

    def _add_wl(self):
        val = self.wl_input.get().strip().lower()
        if val:
            self.whitelist.add(val)
            save_whitelist(self.whitelist)
            self.wl_input.delete(0, "end")
            self._populate_whitelist()

    def _del_wl(self, name):
        self.whitelist.discard(name)
        save_whitelist(self.whitelist)
        self._populate_whitelist()

    # ---------- ВКЛАДКА: НАСТРОЙКИ ----------
    def _build_settings_page(self):
        # Внешняя обёртка — обычный CTkFrame, чтобы .tkraise() работал без багов
        wrapper = ctk.CTkFrame(self.page_container, fg_color=BG_MAIN)
        wrapper.grid(row=0, column=0, sticky="nsew")
        wrapper.grid_columnconfigure(0, weight=1)
        wrapper.grid_rowconfigure(0, weight=1)
        self.pages["settings"] = wrapper

        page = ctk.CTkScrollableFrame(wrapper, fg_color=BG_MAIN)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)

        # 1. Мониторинг и реакция
        c1 = ctk.CTkFrame(page, fg_color=BG_CARD, corner_radius=10)
        c1.pack(fill="x", pady=(0, 10), padx=2)
        ctk.CTkLabel(c1, text=self.t("set_monitoring"), font=ctk.CTkFont(size=14, weight="bold"), text_color=TEXT_MAIN).pack(anchor="w", padx=16, pady=(14, 8))

        mode_map = {
            "notify": self.t("mode_notify"),
            "suspend": self.t("mode_suspend"),
            "kill": self.t("mode_kill"),
        }
        rev_mode_map = {v: k for k, v in mode_map.items()}
        r1 = ctk.CTkFrame(c1, fg_color="transparent")
        r1.pack(fill="x", padx=16, pady=4)
        ctk.CTkLabel(r1, text=self.t("set_reaction"), text_color=TEXT_DIM).pack(side="left")

        def on_mode_change(choice):
            self.config_data["reaction_mode"] = rev_mode_map.get(choice, "suspend")
            save_config(self.config_data)

        mode_menu = ctk.CTkOptionMenu(
            r1, values=list(mode_map.values()), width=210,
            fg_color=BG_SIDEBAR, button_color=ACCENT_RED, button_hover_color=ACCENT_RED_HOVER,
            command=on_mode_change
        )
        mode_menu.set(mode_map.get(self.config_data.get("reaction_mode", "suspend"), mode_map["suspend"]))
        mode_menu.pack(side="right")

        r2 = ctk.CTkFrame(c1, fg_color="transparent")
        r2.pack(fill="x", padx=16, pady=6)
        ctk.CTkLabel(r2, text=self.t("set_interval"), text_color=TEXT_DIM).pack(side="left")
        interval_values = ["0.25s", "0.5s", "1s", "2s"]

        def on_interval_change(choice):
            try:
                self.config_data["poll_interval"] = float(choice.replace("s", ""))
                save_config(self.config_data)
            except ValueError:
                pass

        int_menu = ctk.CTkOptionMenu(
            r2, values=interval_values, width=110,
            fg_color=BG_SIDEBAR, button_color=BG_HOVER, command=on_interval_change
        )
        cur_int = self.config_data.get("poll_interval", 0.5)
        int_menu.set(f"{int(cur_int) if cur_int in (1.0, 2.0) else cur_int}s")
        int_menu.pack(side="right")

        def on_notif_toggle():
            self.config_data["notifications_enabled"] = self.notifications_enabled.get()
            save_config(self.config_data)

        ctk.CTkSwitch(
            c1, text=self.t("set_notifications"), variable=self.notifications_enabled,
            progress_color=ACCENT_RED, command=on_notif_toggle
        ).pack(anchor="w", padx=16, pady=(6, 14))

        # 2. Поведение и система
        c2 = ctk.CTkFrame(page, fg_color=BG_CARD, corner_radius=10)
        c2.pack(fill="x", pady=(0, 10), padx=2)
        ctk.CTkLabel(c2, text=self.t("set_system"), font=ctk.CTkFont(size=14, weight="bold"), text_color=TEXT_MAIN).pack(anchor="w", padx=16, pady=(14, 8))

        def on_autostart_toggle():
            val = self.autostart_var.get()
            self.config_data["autostart"] = val
            save_config(self.config_data)
            set_app_autostart(val)

        ctk.CTkSwitch(
            c2, text=self.t("set_autostart"), variable=self.autostart_var,
            progress_color=ACCENT_RED, command=on_autostart_toggle
        ).pack(anchor="w", padx=16, pady=6)

        def on_tray_toggle():
            self.config_data["minimize_to_tray"] = self.tray_var.get()
            save_config(self.config_data)

        ctk.CTkSwitch(
            c2, text=self.t("set_tray"), variable=self.tray_var,
            progress_color=ACCENT_RED, command=on_tray_toggle
        ).pack(anchor="w", padx=16, pady=(6, 14))

        # 3. История событий и лимит
        c3 = ctk.CTkFrame(page, fg_color=BG_CARD, corner_radius=10)
        c3.pack(fill="x", pady=(0, 10), padx=2)
        ctk.CTkLabel(c3, text=self.t("set_history"), font=ctk.CTkFont(size=14, weight="bold"), text_color=TEXT_MAIN).pack(anchor="w", padx=16, pady=(14, 8))

        r3 = ctk.CTkFrame(c3, fg_color="transparent")
        r3.pack(fill="x", padx=16, pady=(0, 10))
        ctk.CTkLabel(r3, text=self.t("set_limit"), text_color=TEXT_DIM).pack(side="left")

        def on_limit_change(choice):
            self.config_data["events_limit"] = int(choice)
            save_config(self.config_data)

        lim_menu = ctk.CTkOptionMenu(
            r3, values=["50", "100", "200"], width=110,
            fg_color=BG_SIDEBAR, button_color=BG_HOVER, command=on_limit_change
        )
        lim_menu.set(str(self.config_data.get("events_limit", 100)))
        lim_menu.pack(side="right")

        ctk.CTkButton(
            c3, text=self.t("set_clear_log"), height=30, width=180,
            fg_color=ACCENT_RED, hover_color=ACCENT_RED_HOVER, command=self._clear_events_log
        ).pack(anchor="w", padx=16, pady=(0, 14))

        # 4. Язык интерфейса
        c4 = ctk.CTkFrame(page, fg_color=BG_CARD, corner_radius=10)
        c4.pack(fill="x", pady=(0, 10), padx=2)
        r4 = ctk.CTkFrame(c4, fg_color="transparent")
        r4.pack(fill="x", padx=16, pady=12)
        ctk.CTkLabel(r4, text=self.t("set_lang"), font=ctk.CTkFont(size=13, weight="bold"), text_color=TEXT_MAIN).pack(side="left")

        def on_lang_change(choice):
            new_lang = "ru" if choice == "Русский" else "en"
            if new_lang != self.lang:
                self.lang = new_lang
                self.config_data["language"] = new_lang
                save_config(self.config_data)
                self._rebuild_language()

        lang_menu = ctk.CTkOptionMenu(
            r4, values=["Русский", "English"], width=130,
            fg_color=BG_SIDEBAR, button_color=BG_HOVER, command=on_lang_change
        )
        lang_menu.set("Русский" if self.lang == "ru" else "English")
        lang_menu.pack(side="right")

        # 5. О программе
        c5 = ctk.CTkFrame(page, fg_color=BG_CARD, corner_radius=10)
        c5.pack(fill="x", pady=(0, 10), padx=2)
        ctk.CTkLabel(c5, text=self.t("set_about"), font=ctk.CTkFont(size=14, weight="bold"), text_color=TEXT_MAIN).pack(anchor="w", padx=16, pady=(14, 4))
        ctk.CTkLabel(c5, text=self.t("set_about_text"), text_color=TEXT_DIM).pack(anchor="w", padx=16, pady=(0, 14))

    def _clear_events_log(self):
        self.events.clear()
        self.selected_event = None
        self._populate_events()
        messagebox.showinfo("XtremeTool", self.t("cleared_msg"))

    # ---------- ВКЛАДКА: РАЗРАБОТЧИК ----------
    def _build_credits_page(self):
        page = ctk.CTkFrame(self.page_container, fg_color=BG_MAIN)
        page.grid(row=0, column=0, sticky="nsew")
        page.grid_columnconfigure(0, weight=1)
        self.pages["credits"] = page

        card = ctk.CTkFrame(page, fg_color=BG_CARD, corner_radius=12)
        card.grid(row=0, column=0, sticky="new", padx=4, pady=4)

        top = ctk.CTkFrame(card, fg_color="transparent")
        top.pack(fill="x", padx=24, pady=(24, 16))

        try:
            img = Image.open(resource_path("avatar.png")).convert("RGBA")
            size = min(img.size)
            left = (img.width - size) // 2
            top_y = (img.height - size) // 2
            img = img.crop((left, top_y, left + size, top_y + size))

            mask = Image.new("L", (size, size), 0)
            draw = ImageDraw.Draw(mask)
            draw.ellipse((0, 0, size, size), fill=255)
            img.putalpha(mask)

            self.dev_avatar = ctk.CTkImage(light_image=img, dark_image=img, size=(96, 96))
            ctk.CTkLabel(top, image=self.dev_avatar, text="").pack(side="left", padx=(0, 20))
        except Exception:
            pass

        info = ctk.CTkFrame(top, fg_color="transparent")
        info.pack(side="left", fill="x", expand=True)

        ctk.CTkLabel(
            info, text="LoG1cS",
            font=ctk.CTkFont(family=self.nick_font_family, size=42),
            text_color=TEXT_MAIN
        ).pack(anchor="w")

        ctk.CTkLabel(
            info, text=self.t("dev_role"),
            font=ctk.CTkFont(size=13), text_color=ACCENT_RED
        ).pack(anchor="w", pady=(0, 6))

        ctk.CTkLabel(
            info, text=self.t("dev_desc"),
            font=ctk.CTkFont(size=12), text_color=TEXT_DIM
        ).pack(anchor="w")

        links_frame = ctk.CTkFrame(card, fg_color="transparent")
        links_frame.pack(fill="x", padx=24, pady=(0, 24))

        ctk.CTkButton(
            links_frame, text="Telegram", width=130, height=34,
            fg_color="#229ED9", hover_color="#1c86b8",
            command=lambda: webbrowser.open("https://t.me/ТВОЙ_ЮЗЕРНЕЙМ")
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            links_frame, text="GitHub", width=130, height=34,
            fg_color=BG_SIDEBAR, hover_color=BG_HOVER,
            command=lambda: webbrowser.open("https://github.com/ТВОЙ_ПРОФИЛЬ")
        ).pack(side="left", padx=(0, 10))



    # ---------- МОНИТОРИНГ ----------
    def _send_toast(self, title, msg):
        if not self.notifications_enabled.get():
            return
        try:
            toast = Notification(
                app_id="XtremeTool",
                title=title,
                msg=msg,
                duration="short",
                icon=resource_path("toast.png")
            )
            toast.set_audio(audio.Default, loop=False)
            toast.show()
        except Exception:
            pass

    def _test_toast(self):
        self._send_toast("XtremeTool", "Тест: фоновая активность приостановлена.")

    def _monitor_loop(self):
        while self.monitoring:
            try:
                current_pids = set(psutil.pids())
                mode = self.config_data.get("reaction_mode", "suspend")
                limit = int(self.config_data.get("events_limit", 100))

                for pid in (current_pids - self.known_pids):
                    try:
                        proc = psutil.Process(pid)
                        name = proc.name()
                        if name.lower() in self.whitelist:
                            continue

                        try:
                            exe_path = proc.exe()
                        except (psutil.AccessDenied, psutil.NoSuchProcess):
                            exe_path = "Нет доступа"

                        if exe_path.lower().startswith(SYSTEM_PATH_PREFIXES):
                            continue

                        try:
                            parent = proc.parent().name() if proc.parent() else "Неизвестно"
                        except Exception:
                            parent = "Неизвестно"

                        now = datetime.now().strftime("%H:%M:%S")
                        steps = [f"[{now}] Запуск {name}"]
                        status = "ОБНАРУЖЕН"

                        if mode == "kill":
                            try:
                                proc.kill()
                                status = "УБИТ"
                                steps.append(f"[{now}] Завершён")
                            except psutil.AccessDenied:
                                status = "НЕТ ПРАВ"
                        elif mode == "suspend":
                            try:
                                proc.suspend()
                                status = "ПРИОСТАНОВЛЕН"
                                steps.append(f"[{now}] Приостановлен (suspend)")
                            except psutil.AccessDenied:
                                status = "НЕТ ПРАВ"

                        ev = {
                            "name": name,
                            "pid": pid,
                            "exe": exe_path,
                            "parent": parent,
                            "time": now,
                            "status": status,
                            "steps": steps
                        }
                        self.events.append(ev)
                        if len(self.events) > limit:
                            self.events = self.events[-limit:]
                        self.selected_event = ev
                        self._send_toast(f"XtremeTool: {status}", f"{name} (PID: {pid})\n{exe_path}")
                    except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                        pass
                self.known_pids = current_pids
            except Exception:
                pass
            time.sleep(float(self.config_data.get("poll_interval", 0.5)))

    def _on_close(self):
        if self.tray_var.get():
            self.withdraw()
        else:
            self.monitoring = False
            self.destroy()


if __name__ == "__main__":
    app = XtremeToolApp()
    app.mainloop()
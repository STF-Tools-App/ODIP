import csv
import os
import threading
from tkinter import messagebox

import customtkinter as ctk

from config.settings import CSV_FILE, PDF_FOLDER, TEXT_MUTED, ACCENT, ACCENT_HOVER
from services.pdf_downloader import run_download
from ui.widgets.log_console import LogConsole


# ══════════════════════════════════════════════
#  TAB 2 – Tải PDF
# ══════════════════════════════════════════════
class DownloadTab(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)
        self._running = False
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # ── Header ──
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 4))
        hdr.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            hdr,
            text="⬇️  Tải PDF Biên lai từ VNPT",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            hdr,
            text=f"Đọc file '{CSV_FILE}' rồi tự động tải từng biên lai về thư mục '{PDF_FOLDER}/'.",
            font=ctk.CTkFont(size=13),
            text_color=TEXT_MUTED,
            anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        # ── Info bar ──
        info = ctk.CTkFrame(self, corner_radius=10)
        info.grid(row=1, column=0, sticky="ew", padx=24, pady=12)
        info.grid_columnconfigure((0, 1, 2), weight=1)

        self._csv_lbl  = self._info_card(info, "📄 File CSV",    "-",  0)
        self._pdf_lbl  = self._info_card(info, "📁 Thư mục PDF", PDF_FOLDER, 1)
        self._done_lbl = self._info_card(info, "✅ Đã tải",      "0",  2)

        self._refresh_info()

        # ── Progress + action ──
        ctrl = ctk.CTkFrame(self, fg_color="transparent")
        ctrl.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 8))
        ctrl.grid_columnconfigure(1, weight=1)

        self.btn_start = ctk.CTkButton(
            ctrl,
            text="▶  Bắt đầu Tải",
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            command=self._toggle,
        )
        self.btn_start.grid(row=0, column=0, sticky="w")

        prog_box = ctk.CTkFrame(ctrl, fg_color="transparent")
        prog_box.grid(row=0, column=1, sticky="ew", padx=(16, 0))
        prog_box.grid_columnconfigure(0, weight=1)

        self.progress = ctk.CTkProgressBar(prog_box, height=14, corner_radius=7)
        self.progress.set(0)
        self.progress.grid(row=0, column=0, sticky="ew")

        self.prog_lbl = ctk.CTkLabel(
            prog_box, text="0 / 0", font=ctk.CTkFont(size=12), text_color=TEXT_MUTED
        )
        self.prog_lbl.grid(row=1, column=0, sticky="e", pady=(2, 0))

        # ── Log ──
        self.console = LogConsole(self)
        self.console.grid(row=3, column=0, sticky="nsew", padx=24, pady=(0, 24))

    # ── helpers ──
    def _info_card(self, parent, title, value, col):
        f = ctk.CTkFrame(parent, corner_radius=8)
        f.grid(row=0, column=col, sticky="ew", padx=8, pady=10)
        ctk.CTkLabel(f, text=title, font=ctk.CTkFont(size=11), text_color=TEXT_MUTED).pack(pady=(10, 2))
        lbl = ctk.CTkLabel(f, text=value, font=ctk.CTkFont(size=15, weight="bold"))
        lbl.pack(pady=(0, 10))
        return lbl

    def _refresh_info(self):
        if os.path.exists(CSV_FILE):
            with open(CSV_FILE, "r", encoding="utf-8-sig") as f:
                n = sum(1 for _ in csv.DictReader(f))
            self._csv_lbl.configure(text=f"{n} dòng")
        else:
            self._csv_lbl.configure(text="Chưa có")

        done = len([f for f in os.listdir(PDF_FOLDER) if f.endswith(".pdf")]) if os.path.exists(PDF_FOLDER) else 0
        self._done_lbl.configure(text=str(done))

    def _toggle(self):
        if self._running:
            return
        self._start()

    def _start(self):
        if not os.path.exists(CSV_FILE):
            messagebox.showwarning(
                "Chưa có dữ liệu",
                f"Không tìm thấy '{CSV_FILE}'.\nHãy chạy bước Trích xuất trước.",
            )
            return

        self._running = True
        self.console.clear()
        self.progress.set(0)
        self.prog_lbl.configure(text="0 / 0")
        self.btn_start.configure(state="disabled", text="⏳ Đang tải…")
        self._refresh_info()

        def log(msg):
            self.after(0, lambda m=msg: self.console.log(m))

        def progress(current, total):
            def _ui(c=current, t=total):
                val = c / t if t else 0
                self.progress.set(val)
                self.prog_lbl.configure(text=f"{c} / {t}")
            self.after(0, _ui)

        def done(ok, msg):
            def _ui():
                self._running = False
                self.btn_start.configure(state="normal", text="▶  Bắt đầu Tải")
                self.progress.set(1 if ok else self.progress.get())
                self._refresh_info()
                icon = "✅" if ok else "❌"
                messagebox.showinfo("Hoàn thành" if ok else "Lỗi", f"{icon} {msg}")
            self.after(0, _ui)

        threading.Thread(target=run_download, args=(log, progress, done), daemon=True).start()
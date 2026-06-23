# ══════════════════════════════════════════════
#  TAB 1 – Trích xuất
# ══════════════════════════════════════════════
import os
import threading

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox

from config.settings import TEXT_MUTED, ACCENT, ACCENT_HOVER, SUCCESS, ERROR_CLR, CSV_FILE
from services.eml_extractor import run_extract
from ui.widgets.log_console import LogConsole


class ExtractTab(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, fg_color="transparent", **kwargs)

        self.eml_path = tk.StringVar()
        self.output_path = tk.StringVar(value=CSV_FILE)

        self.grid_rowconfigure(4, weight=1)

        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(4, weight=1)
        # ── Header ──
        hdr = ctk.CTkFrame(self, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=24, pady=(24, 4))
        hdr.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            hdr,
            text="📧  Trích xuất Biên lai từ Email",
            font=ctk.CTkFont(size=20, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(
            hdr,
            text="Chọn file .EML từ email VNPT/VSIGN rồi nhấn Trích xuất để tạo danh sách CSV.",
            font=ctk.CTkFont(size=13),
            text_color=TEXT_MUTED,
            anchor="w",
        ).grid(row=1, column=0, sticky="w", pady=(2, 0))

        # ── File picker ──
        pick_frame = ctk.CTkFrame(self, corner_radius=10)
        pick_frame.grid(row=1, column=0, sticky="ew", padx=24, pady=12)
        pick_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(pick_frame, text="File EML:", font=ctk.CTkFont(size=13, weight="bold")).grid(
            row=0, column=0, padx=(16, 8), pady=14
        )
        ctk.CTkEntry(
            pick_frame,
            textvariable=self.eml_path,
            placeholder_text="Chưa chọn file…",
            state="readonly",
            height=36,
        ).grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)
        ctk.CTkButton(
            pick_frame,
            text="Duyệt…",
            width=90,
            height=36,
            command=self._pick_file,
        ).grid(row=0, column=2, padx=(0, 16), pady=10)

        # ── Output picker ──
        output_frame = ctk.CTkFrame(self, corner_radius=10)
        output_frame.grid(row=2, column=0, sticky="ew", padx=24, pady=(0, 12))
        output_frame.grid_columnconfigure(1, weight=1)

        ctk.CTkLabel(
            output_frame,
            text="Lưu CSV:",
            font=ctk.CTkFont(size=13, weight="bold"),
        ).grid(row=0, column=0, padx=(16, 8), pady=14)

        ctk.CTkEntry(
            output_frame,
            textvariable=self.output_path,
            height=36,
        ).grid(row=0, column=1, sticky="ew", padx=(0, 8), pady=10)

        ctk.CTkButton(
            output_frame,
            text="Duyệt…",
            width=90,
            height=36,
            command=self._pick_output,
        ).grid(row=0, column=2, padx=(0, 16), pady=10)

        # ── Action row ──
        action = ctk.CTkFrame(self, fg_color="transparent")
        action.grid(row=3, column=0, sticky="ew", padx=24, pady=(0, 8))
        action.grid_columnconfigure(1, weight=1)

        self.btn_extract = ctk.CTkButton(
            action,
            text="▶  Bắt đầu Trích xuất",
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color=ACCENT,
            hover_color=ACCENT_HOVER,
            command=self._start,
        )
        self.btn_extract.grid(row=0, column=0, sticky="w")

        self.status_lbl = ctk.CTkLabel(
            action,
            text="",
            font=ctk.CTkFont(size=13),
            anchor="w",
        )
        self.status_lbl.grid(row=0, column=1, sticky="w", padx=16)

        # ── Log ──
        self.console = LogConsole(self)
        self.console.grid(row=4, column=0, sticky="nsew", padx=24, pady=(0, 24))

    def _pick_file(self):
        path = filedialog.askopenfilename(
            title="Chọn file EML",
            filetypes=[("Email files", "*.eml"), ("All files", "*.*")],
        )
        if path:
            self.eml_path.set(path)

    def _start(self):
        path = self.eml_path.get()
        if not path:
            messagebox.showwarning("Thiếu file", "Vui lòng chọn file .EML trước.")
            return
        if not os.path.exists(path):
            messagebox.showerror("Lỗi", f"Không tìm thấy file:\n{path}")
            return

        self.console.clear()
        self.btn_extract.configure(state="disabled", text="⏳ Đang xử lý…")
        self.status_lbl.configure(text="Đang trích xuất…", text_color=TEXT_MUTED)

        def log(msg):
            self.after(0, lambda m=msg: self.console.log(m))

        def done(ok, msg):
            def _ui():
                self.btn_extract.configure(state="normal", text="▶  Bắt đầu Trích xuất")
                color = SUCCESS if ok else ERROR_CLR
                self.status_lbl.configure(text=("✅ " if ok else "❌ ") + msg, text_color=color)
            self.after(0, _ui)

        output_file = self.output_path.get().strip()

        if not output_file:
            messagebox.showwarning(
                "Thiếu vị trí lưu",
                "Vui lòng chọn nơi lưu file CSV."
            )
            return

        threading.Thread(target=run_extract, args=(path, output_file, log, done), daemon=True).start()

    def _pick_output(self):
        path = filedialog.asksaveasfilename(
            title="Chọn nơi lưu CSV",
            defaultextension=".csv",
            filetypes=[
                ("CSV files", "*.csv"),
                ("All files", "*.*")
            ],
            initialfile="receipts.csv"
        )

        if path:
            self.output_path.set(path)
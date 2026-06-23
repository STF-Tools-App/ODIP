# ══════════════════════════════════════════════
#  APP CHÍNH
# ══════════════════════════════════════════════
import customtkinter as ctk

from ui.tabs.download_tab import DownloadTab
from ui.tabs.extract_tab import ExtractTab


class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Quản lý Biên lai VNPT")
        self.geometry("860x620")
        self.minsize(720, 500)
        self._build()

    def _build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # ── Top bar ──
        topbar = ctk.CTkFrame(self, height=52, corner_radius=0)
        topbar.grid(row=0, column=0, sticky="ew")
        topbar.grid_columnconfigure(1, weight=1)
        topbar.grid_propagate(False)

        ctk.CTkLabel(
            topbar,
            text="  🧾  Biên lai VNPT",
            font=ctk.CTkFont(size=16, weight="bold"),
            anchor="w",
        ).grid(row=0, column=0, sticky="w", padx=16)

        # Appearance toggle
        self.mode_switch = ctk.CTkOptionMenu(
            topbar,
            values=["Tự động", "Sáng", "Tối"],
            width=110,
            command=self._change_mode,
        )
        self.mode_switch.set("Tự động")
        self.mode_switch.grid(row=0, column=2, padx=16)

        # ── Tab view ──
        self.tabs = ctk.CTkTabview(self, corner_radius=12)
        self.tabs.grid(row=1, column=0, sticky="nsew", padx=16, pady=(8, 16))

        self.tabs.add("📧  Trích xuất")
        self.tabs.add("⬇️  Tải PDF")

        self.tabs.tab("📧  Trích xuất").grid_columnconfigure(0, weight=1)
        self.tabs.tab("📧  Trích xuất").grid_rowconfigure(0, weight=1)
        self.tabs.tab("⬇️  Tải PDF").grid_columnconfigure(0, weight=1)
        self.tabs.tab("⬇️  Tải PDF").grid_rowconfigure(0, weight=1)

        ExtractTab(self.tabs.tab("📧  Trích xuất")).grid(row=0, column=0, sticky="nsew")
        DownloadTab(self.tabs.tab("⬇️  Tải PDF")).grid(row=0, column=0, sticky="nsew")

    def _change_mode(self, value):
        mapping = {"Tự động": "system", "Sáng": "light", "Tối": "dark"}
        ctk.set_appearance_mode(mapping.get(value, "system"))


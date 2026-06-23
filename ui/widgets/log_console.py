# ══════════════════════════════════════════════
#  WIDGET: Log console
# ══════════════════════════════════════════════
import customtkinter as ctk


class LogConsole(ctk.CTkFrame):
    def __init__(self, master, **kwargs):
        super().__init__(master, **kwargs)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.text = ctk.CTkTextbox(
            self,
            font=ctk.CTkFont(family="Consolas", size=12),
            wrap="word",
            state="disabled",
            corner_radius=8,
        )
        self.text.grid(row=0, column=0, sticky="nsew", padx=0, pady=0)

    def log(self, msg: str):
        self.text.configure(state="normal")
        self.text.insert("end", msg + "\n")
        self.text.see("end")
        self.text.configure(state="disabled")

    def clear(self):
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        self.text.configure(state="disabled")

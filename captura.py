"""
Capturador de Tela com Área Ajustável
======================================
Compilado via GitHub Actions — não requer Python instalado.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import pyautogui
from PIL import Image, ImageTk
import os
import time

PREVIEW_MAX_W = 480
PREVIEW_MAX_H = 320
DEFAULT_PASTA = os.path.join(os.path.expanduser("~"), "Capturas")


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Capturador de Tela")
        self.resizable(False, False)
        self.configure(bg="#1a1a1a")

        self.contador    = tk.IntVar(value=1)
        self.pasta_var   = tk.StringVar(value=DEFAULT_PASTA)
        self.x_var       = tk.IntVar(value=0)
        self.y_var       = tk.IntVar(value=0)
        self.w_var       = tk.IntVar(value=800)
        self.h_var       = tk.IntVar(value=600)
        self.prefix_var  = tk.StringVar(value="")
        self.formato_var = tk.StringVar(value="PNG")
        self._preview_img = None

        self._build_ui()
        self.after(500, self._atualizar_preview_auto)

    def _build_ui(self):
        BG      = "#1a1a1a"
        SURFACE = "#242424"
        ACCENT  = "#c8a96e"
        MUTED   = "#666666"
        TEXT    = "#e8e2d9"

        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TLabel",         background=BG,      foreground=TEXT,  font=("Consolas", 9))
        style.configure("TFrame",         background=BG)
        style.configure("Surface.TFrame", background=SURFACE)
        style.configure("TCombobox",      fieldbackground="#2e2e2e", foreground=TEXT,
                        background="#2e2e2e", font=("Consolas", 9))
        style.map("TCombobox", fieldbackground=[("readonly", "#2e2e2e")])

        # ── Cabeçalho ────────────────────────────────────────────────────────
        hdr = tk.Frame(self, bg="#111111", pady=12)
        hdr.pack(fill="x")
        tk.Label(hdr, text="⬛  Capturador de Tela", bg="#111111",
                 fg=ACCENT, font=("Georgia", 14, "bold")).pack()
        tk.Label(hdr, text="Capture regiões da tela com numeração automática",
                 bg="#111111", fg=MUTED, font=("Consolas", 8)).pack()

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True, padx=14, pady=14)

        left  = tk.Frame(body, bg=BG)
        left.pack(side="left", fill="y", padx=(0, 14))
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        # ── Área de captura ──────────────────────────────────────────────────
        self._secao(left, "ÁREA DE CAPTURA")

        for lbl, var in [("X", self.x_var), ("Y", self.y_var),
                         ("Largura", self.w_var), ("Altura", self.h_var)]:
            row = tk.Frame(left, bg=BG)
            row.pack(fill="x", pady=2)
            tk.Label(row, text=f"{lbl}:", width=8, anchor="w",
                     bg=BG, fg=MUTED, font=("Consolas", 9)).pack(side="left")
            sp = tk.Spinbox(row, from_=0, to=9999, textvariable=var, width=8,
                            bg="#2e2e2e", fg=TEXT, insertbackground=TEXT,
                            buttonbackground="#3a3a3a", relief="flat",
                            font=("Consolas", 9), command=self._preview_delayed)
            sp.pack(side="left")
            sp.bind("<Return>",   lambda e: self._preview_delayed())
            sp.bind("<FocusOut>", lambda e: self._preview_delayed())

        tk.Button(left, text="🖱  Selecionar área na tela",
                  bg="#2e2e2e", fg=ACCENT, activebackground="#3a3a3a",
                  activeforeground=ACCENT, relief="flat", cursor="hand2",
                  font=("Consolas", 9, "bold"), pady=6,
                  command=self._selecionar_area).pack(fill="x", pady=(6, 10))

        # ── Destino ──────────────────────────────────────────────────────────
        self._secao(left, "DESTINO")

        tk.Label(left, text="Pasta:", anchor="w",
                 bg=BG, fg=MUTED, font=("Consolas", 9)).pack(fill="x")
        pf = tk.Frame(left, bg=BG)
        pf.pack(fill="x", pady=(0, 6))
        tk.Entry(pf, textvariable=self.pasta_var, bg="#2e2e2e", fg=TEXT,
                 insertbackground=TEXT, relief="flat",
                 font=("Consolas", 8), width=24).pack(side="left", fill="x", expand=True)
        tk.Button(pf, text="…", bg="#3a3a3a", fg=TEXT, relief="flat",
                  font=("Consolas", 9), padx=6, cursor="hand2",
                  command=self._escolher_pasta).pack(side="left", padx=(4, 0))

        prow = tk.Frame(left, bg=BG)
        prow.pack(fill="x", pady=(0, 4))
        tk.Label(prow, text="Prefixo:", anchor="w", width=9,
                 bg=BG, fg=MUTED, font=("Consolas", 9)).pack(side="left")
        tk.Entry(prow, textvariable=self.prefix_var, bg="#2e2e2e", fg=TEXT,
                 insertbackground=TEXT, relief="flat",
                 font=("Consolas", 9), width=10).pack(side="left", padx=(4, 0))

        frow = tk.Frame(left, bg=BG)
        frow.pack(fill="x", pady=(0, 4))
        tk.Label(frow, text="Formato:", anchor="w", width=9,
                 bg=BG, fg=MUTED, font=("Consolas", 9)).pack(side="left")
        ttk.Combobox(frow, textvariable=self.formato_var,
                     values=["PNG", "JPEG", "BMP", "TIFF"],
                     state="readonly", width=8).pack(side="left", padx=(4, 0))

        crow = tk.Frame(left, bg=BG)
        crow.pack(fill="x", pady=(4, 10))
        tk.Label(crow, text="Próximo nº:", anchor="w", width=9,
                 bg=BG, fg=MUTED, font=("Consolas", 9)).pack(side="left")
        tk.Spinbox(crow, from_=1, to=99999, textvariable=self.contador, width=6,
                   bg="#2e2e2e", fg=TEXT, insertbackground=TEXT,
                   buttonbackground="#3a3a3a", relief="flat",
                   font=("Consolas", 9)).pack(side="left", padx=(4, 0))
        tk.Button(crow, text="Reset", bg="#2e2e2e", fg=MUTED, relief="flat",
                  font=("Consolas", 8), cursor="hand2",
                  command=lambda: self.contador.set(1)).pack(side="left", padx=(6, 0))

        # ── Botão capturar ────────────────────────────────────────────────────
        self.btn_cap = tk.Button(left, text="📷   CAPTURAR  [ F9 ]",
                                 bg=ACCENT, fg="#111111", activebackground="#d9bb80",
                                 activeforeground="#111111", relief="flat",
                                 font=("Consolas", 11, "bold"), pady=12, cursor="hand2",
                                 command=self.capturar)
        self.btn_cap.pack(fill="x", pady=(0, 6))

        self.lbl_status = tk.Label(left, text="Pronto.", anchor="center",
                                   bg=BG, fg=MUTED, font=("Consolas", 8))
        self.lbl_status.pack(fill="x")

        # ── Preview ───────────────────────────────────────────────────────────
        self._secao(right, "PRÉ-VISUALIZAÇÃO")

        self.preview_frame = tk.Frame(right, bg=SURFACE, width=PREVIEW_MAX_W,
                                      height=PREVIEW_MAX_H,
                                      highlightbackground="#3a3a3a", highlightthickness=1)
        self.preview_frame.pack_propagate(False)
        self.preview_frame.pack(fill="both", expand=True)

        self.preview_lbl = tk.Label(self.preview_frame, bg=SURFACE, fg=MUTED,
                                    text="Aguardando...", font=("Consolas", 9))
        self.preview_lbl.pack(expand=True)

        tk.Button(right, text="↻  Atualizar prévia",
                  bg="#2e2e2e", fg=TEXT, relief="flat",
                  font=("Consolas", 8), cursor="hand2", pady=4,
                  command=self._atualizar_preview).pack(fill="x", pady=(6, 0))

        # Atalhos
        self.bind("<F9>",    lambda e: self.capturar())
        self.bind("<space>", lambda e: self.capturar())

    def _secao(self, parent, titulo):
        f = tk.Frame(parent, bg="#1a1a1a")
        f.pack(fill="x", pady=(8, 4))
        tk.Label(f, text=titulo, bg="#1a1a1a", fg="#c8a96e",
                 font=("Consolas", 7, "bold"), anchor="w").pack(side="left")
        tk.Frame(f, bg="#2e2e2e", height=1).pack(side="left", fill="x",
                                                   expand=True, padx=(8, 0), pady=6)

    # ── Captura ───────────────────────────────────────────────────────────────
    def capturar(self):
        x, y, w, h = self.x_var.get(), self.y_var.get(), self.w_var.get(), self.h_var.get()
        pasta  = self.pasta_var.get()
        prefixo = self.prefix_var.get()
        fmt    = self.formato_var.get()
        n      = self.contador.get()

        os.makedirs(pasta, exist_ok=True)
        ext    = "jpg" if fmt == "JPEG" else fmt.lower()
        nome   = f"{prefixo}{n:03d}.{ext}"
        caminho = os.path.join(pasta, nome)

        try:
            img = pyautogui.screenshot(region=(x, y, w, h))
            if fmt == "JPEG":
                img = img.convert("RGB")
            img.save(caminho)
            self.contador.set(n + 1)
            self.lbl_status.config(fg="#6ec88a", text=f"✓ Salvo: {nome}")
            self.after(2500, lambda: self.lbl_status.config(fg="#666666", text="Pronto."))
            self._atualizar_preview(img=img)
        except Exception as e:
            messagebox.showerror("Erro ao capturar", str(e))

    def _escolher_pasta(self):
        p = filedialog.askdirectory(title="Escolha a pasta de destino")
        if p:
            self.pasta_var.set(p)

    def _selecionar_area(self):
        self.iconify()
        time.sleep(0.35)

        ov = tk.Toplevel(self)
        ov.attributes("-fullscreen", True)
        ov.attributes("-alpha", 0.25)
        ov.attributes("-topmost", True)
        ov.configure(bg="black")
        ov.config(cursor="crosshair")

        cv = tk.Canvas(ov, cursor="crosshair", bg="black", highlightthickness=0)
        cv.pack(fill="both", expand=True)

        rect_id = [None]
        start   = [0, 0]

        def on_press(e):
            start[0], start[1] = e.x, e.y
            if rect_id[0]:
                cv.delete(rect_id[0])

        def on_drag(e):
            if rect_id[0]:
                cv.delete(rect_id[0])
            rect_id[0] = cv.create_rectangle(
                start[0], start[1], e.x, e.y,
                outline="#c8a96e", width=2, fill="#c8a96e", stipple="gray12"
            )

        def on_release(e):
            x1 = min(start[0], e.x); y1 = min(start[1], e.y)
            x2 = max(start[0], e.x); y2 = max(start[1], e.y)
            ov.destroy()
            self.deiconify()
            if x2 - x1 > 5 and y2 - y1 > 5:
                self.x_var.set(x1); self.y_var.set(y1)
                self.w_var.set(x2 - x1); self.h_var.set(y2 - y1)
                self._atualizar_preview()

        cv.bind("<ButtonPress-1>",   on_press)
        cv.bind("<B1-Motion>",       on_drag)
        cv.bind("<ButtonRelease-1>", on_release)
        ov.bind("<Escape>", lambda e: (ov.destroy(), self.deiconify()))

    def _atualizar_preview(self, img=None):
        try:
            if img is None:
                x, y, w, h = self.x_var.get(), self.y_var.get(), \
                             self.w_var.get(), self.h_var.get()
                img = pyautogui.screenshot(region=(x, y, w, h))
            fw = self.preview_frame.winfo_width()  or PREVIEW_MAX_W
            fh = self.preview_frame.winfo_height() or PREVIEW_MAX_H
            img.thumbnail((fw - 4, fh - 4), Image.LANCZOS)
            tk_img = ImageTk.PhotoImage(img)
            self._preview_img = tk_img
            self.preview_lbl.config(image=tk_img, text="")
        except Exception as e:
            self.preview_lbl.config(image="", text=f"Erro: {e}")

    def _preview_delayed(self):
        if hasattr(self, "_prev_timer"):
            self.after_cancel(self._prev_timer)
        self._prev_timer = self.after(600, self._atualizar_preview)

    def _atualizar_preview_auto(self):
        self._atualizar_preview()
        self.after(3000, self._atualizar_preview_auto)


if __name__ == "__main__":
    app = App()
    app.mainloop()

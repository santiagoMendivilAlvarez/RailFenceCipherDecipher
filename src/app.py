import tkinter as tk
from tkinter import ttk, messagebox
from helpers import Helpers
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cipher import encryptRailFence
from decipher import decryptRailFence

BG       = "#1e1e2e"
SURFACE0 = "#313244"
SURFACE1 = "#45475a"
SURFACE2 = "#585b70"
OVERLAY  = "#6c7086"
TEXT     = "#cdd6f4"
SUBTEXT  = "#bac2de"
BLUE     = "#89b4fa"
GREEN    = "#a6e3a1"
YELLOW   = "#f9e2af"
RED      = "#f38ba8"
TEAL     = "#94e2d5"
MANTLE   = "#181825"
CRUST    = "#11111b"



#region Widgets
def _label(parent, text, *, fg=TEXT, font=("Consolas", 11), **kw):
    return tk.Label(parent, text=text, bg=kw.pop("bg", BG), fg=fg, font=font, **kw)


def _button(parent, text, command, *, color=BLUE, **kw):
    b = tk.Button(
        parent, text=text, command=command,
        bg=color, fg=CRUST, activebackground=TEAL, activeforeground=CRUST,
        font=("Consolas", 11, "bold"), relief="flat", cursor="hand2",
        padx=18, pady=6, bd=0,
        **kw,
    )
    return b


def _entry(parent, **kw):
    return tk.Entry(
        parent,
        bg=SURFACE0, fg=TEXT, insertbackground=TEXT,
        font=("Consolas", 12), relief="flat", bd=6,
        highlightthickness=1, highlightbackground=SURFACE1,
        highlightcolor=BLUE,
        **kw,
    )


class _ScrollableFrame(tk.Frame):
    """Contenedor con scroll vertical. El contenido real va dentro de `.inner`."""

    def __init__(self, parent, bg=BG):
        super().__init__(parent, bg=bg)

        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0)
        vscroll = ttk.Scrollbar(self, orient="vertical", command=self.canvas.yview)
        self.canvas.configure(yscrollcommand=vscroll.set)

        vscroll.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)

        self.inner = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window((0, 0), window=self.inner, anchor="nw")

        self.inner.bind(
            "<Configure>",
            lambda _: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self._win, width=e.width),
        )

        self.canvas.bind("<Enter>", self._bind_mousewheel)
        self.canvas.bind("<Leave>", self._unbind_mousewheel)

    def _bind_mousewheel(self, _event):
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_mousewheel)
        self.canvas.bind_all("<Button-5>", self._on_mousewheel)

    def _unbind_mousewheel(self, _event):
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _on_mousewheel(self, event):
        if event.num == 4:
            self.canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self.canvas.yview_scroll(1, "units")
        else:
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

#endregion
#region Tabs
class CipherTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._build()

    def _build(self):
        scroll = _ScrollableFrame(self)
        scroll.pack(fill="both", expand=True)
        body = scroll.inner

        # ── Inputs ────────────────────────────────────────────────────────────
        top = tk.Frame(body, bg=BG)
        top.pack(fill="x", padx=24, pady=(20, 6))
        top.columnconfigure(1, weight=1)

        _label(top, "Texto a cifrar:").grid(row=0, column=0, sticky="w", pady=5)
        self.text_entry = _entry(top)
        self.text_entry.grid(row=0, column=1, sticky="ew", padx=(12, 0), pady=5)
        self.text_entry.bind("<Return>", lambda _: self._encrypt())

        _label(top, "Número de rieles:").grid(row=1, column=0, sticky="w", pady=5)
        self.key_var = tk.IntVar(value=3)
        key_box = tk.Spinbox(
            top, from_=2, to=99, textvariable=self.key_var, width=5,
            bg=SURFACE0, fg=TEXT, insertbackground=TEXT, buttonbackground=SURFACE1,
            font=("Consolas", 12), relief="flat", bd=6,
        )
        key_box.grid(row=1, column=1, sticky="w", padx=(12, 0), pady=5)

        # ── Action buttons ────────────────────────────────────────────────────
        btns = tk.Frame(body, bg=BG)
        btns.pack(anchor="w", padx=24, pady=(4, 16))

        _button(btns, "  Cifrar  ", self._encrypt, color=BLUE).pack(side="left", padx=(0, 10))
        _button(btns, "  Reiniciar  ", self._reset, color=RED).pack(side="left")

        # ── Matrix section ────────────────────────────────────────────────────
        _label(body, "Matriz de cifrado:", fg=GREEN, font=("Consolas", 11, "bold")).pack(
            anchor="w", padx=24, pady=(0, 6)
        )

        matrix_wrap = tk.Frame(body, bg=MANTLE, highlightthickness=1, highlightbackground=SURFACE0)
        matrix_wrap.pack(fill="x", padx=24, pady=(0, 14))

        self.matrix_canvas = tk.Canvas(matrix_wrap, bg=MANTLE, height=80, highlightthickness=0)
        h_scroll = ttk.Scrollbar(matrix_wrap, orient="horizontal", command=self.matrix_canvas.xview)
        self.matrix_canvas.configure(xscrollcommand=h_scroll.set)
        h_scroll.pack(side="bottom", fill="x")
        self.matrix_canvas.pack(fill="x", expand=True)

        self.matrix_inner = tk.Frame(self.matrix_canvas, bg=MANTLE)
        self._canvas_win = self.matrix_canvas.create_window((0, 0), window=self.matrix_inner, anchor="nw")
        self.matrix_inner.bind(
            "<Configure>",
            lambda _: self.matrix_canvas.configure(scrollregion=self.matrix_canvas.bbox("all")),
        )

        # Results
        _label(body, "Texto cifrado:", fg=GREEN, font=("Consolas", 11, "bold")).pack(
            anchor="w", padx=24, pady=(0, 6)
        )

        result_row = tk.Frame(body, bg=MANTLE, highlightthickness=1, highlightbackground=SURFACE0)
        result_row.pack(fill="x", padx=24, pady=(0, 20))

        self.result_var = tk.StringVar(value="—")
        self.result_label = tk.Label(
            result_row, textvariable=self.result_var,
            bg=MANTLE, fg=YELLOW, font=("Consolas", 15, "bold"),
            anchor="w", justify="left", padx=14, pady=12,
        )
        self.result_label.pack(side="left", fill="both", expand=True)

        _button(result_row, " Copiar ", self._copy, color=GREEN).pack(
            side="right", anchor="n", padx=10, pady=8
        )

        result_row.bind(
            "<Configure>",
            lambda e: self.result_label.configure(wraplength=max(120, e.width - 130)),
        )

    def _encrypt(self):
        text = self.text_entry.get().strip()
        try:
            key = int(self.key_var.get())
        except ValueError:
            messagebox.showerror("Error", "El número de rieles debe ser un entero :)")
            return

        if not text:
            messagebox.showwarning("Aviso", "Ingresa un texto para cifrar.")
            return
        if key < 2:
            messagebox.showerror("Error", "El número de rieles debe ser al menos 2. Por favor:*")
            return
        if key >= len(text):
            messagebox.showerror("Error", "El número de rieles debe ser menor que la longitud del texto.")
            return

        self.result_var.set(encryptRailFence(text, key))
        self._draw_matrix(text, key)

    def _draw_matrix(self, text: str, key: int):
        for w in self.matrix_inner.winfo_children():
            w.destroy()

        matrix = Helpers._build_rail_matrix(text, key)

        for r in range(key):
            tk.Label(
                self.matrix_inner, text=f"R{r + 1}",
                bg=MANTLE, fg=OVERLAY, font=("Consolas", 9), width=3,
            ).grid(row=r, column=0, padx=(6, 4), pady=3)

            for c in range(len(text)):
                char = matrix[r][c]
                if char:
                    bg, fg, weight = BLUE, CRUST, "bold"
                else:
                    bg, fg, weight = SURFACE0, SURFACE2, "normal"
                    char = "·"
                tk.Label(
                    self.matrix_inner, text=char,
                    bg=bg, fg=fg, font=("Consolas", 11, weight),
                    width=2, height=1, relief="flat",
                ).grid(row=r, column=c + 1, padx=2, pady=3)

        self.matrix_inner.update_idletasks()
        self.matrix_canvas.configure(
            scrollregion=self.matrix_canvas.bbox("all"),
            height=max(60, key * 38 + 12),
        )

    def _reset(self):
        self.text_entry.delete(0, tk.END)
        self.key_var.set(3)
        self.result_var.set("—")
        for w in self.matrix_inner.winfo_children():
            w.destroy()
        self.matrix_canvas.configure(height=80)

    def _copy(self):
        value = self.result_var.get()
        if not value or value == "—":
            messagebox.showwarning("Aviso", "No hay texto cifrado para copiar.")
            return
        self.clipboard_clear()
        self.clipboard_append(value)
        messagebox.showinfo("Copiado", "Texto copiado.")


class DecipherTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._build()

    def _build(self):
        scroll = _ScrollableFrame(self)
        scroll.pack(fill="both", expand=True)
        body = scroll.inner

        # ── Inputs ────────────────────────────────────────────────────────────
        top = tk.Frame(body, bg=BG)
        top.pack(fill="x", padx=24, pady=(20, 6))
        top.columnconfigure(1, weight=1)

        _label(top, "Texto a descifrar:").grid(row=0, column=0, sticky="w", pady=5)
        self.text_entry = _entry(top)
        self.text_entry.grid(row=0, column=1, sticky="ew", padx=(12, 0), pady=5)
        self.text_entry.bind("<Return>", lambda _: self._decrypt())

        _label(top, "Número de rieles:").grid(row=1, column=0, sticky="w", pady=5)
        self.key_var = tk.IntVar(value=3)
        key_box = tk.Spinbox(
            top, from_=2, to=99, textvariable=self.key_var, width=5,
            bg=SURFACE0, fg=TEXT, insertbackground=TEXT, buttonbackground=SURFACE1,
            font=("Consolas", 12), relief="flat", bd=6,
        )
        key_box.grid(row=1, column=1, sticky="w", padx=(12, 0), pady=5)

        # ── Action buttons ────────────────────────────────────────────────────
        btns = tk.Frame(body, bg=BG)
        btns.pack(anchor="w", padx=24, pady=(4, 16))

        _button(btns, "  Descifrar  ", self._decrypt, color=BLUE).pack(side="left", padx=(0, 10))
        _button(btns, "  Reiniciar  ", self._reset, color=RED).pack(side="left")

        # ── Matrix section ────────────────────────────────────────────────────
        _label(body, "Matriz de descifrado:", fg=GREEN, font=("Consolas", 11, "bold")).pack(
            anchor="w", padx=24, pady=(0, 6)
        )

        matrix_wrap = tk.Frame(body, bg=MANTLE, highlightthickness=1, highlightbackground=SURFACE0)
        matrix_wrap.pack(fill="x", padx=24, pady=(0, 14))

        self.matrix_canvas = tk.Canvas(matrix_wrap, bg=MANTLE, height=80, highlightthickness=0)
        h_scroll = ttk.Scrollbar(matrix_wrap, orient="horizontal", command=self.matrix_canvas.xview)
        self.matrix_canvas.configure(xscrollcommand=h_scroll.set)
        h_scroll.pack(side="bottom", fill="x")
        self.matrix_canvas.pack(fill="x", expand=True)

        self.matrix_inner = tk.Frame(self.matrix_canvas, bg=MANTLE)
        self._canvas_win = self.matrix_canvas.create_window((0, 0), window=self.matrix_inner, anchor="nw")
        self.matrix_inner.bind(
            "<Configure>",
            lambda _: self.matrix_canvas.configure(scrollregion=self.matrix_canvas.bbox("all")),
        )

        # Results
        _label(body, "Texto descifrado:", fg=GREEN, font=("Consolas", 11, "bold")).pack(
            anchor="w", padx=24, pady=(0, 6)
        )

        result_row = tk.Frame(body, bg=MANTLE, highlightthickness=1, highlightbackground=SURFACE0)
        result_row.pack(fill="x", padx=24, pady=(0, 20))

        self.result_var = tk.StringVar(value="—")
        self.result_label = tk.Label(
            result_row, textvariable=self.result_var,
            bg=MANTLE, fg=YELLOW, font=("Consolas", 15, "bold"),
            anchor="w", justify="left", padx=14, pady=12,
        )
        self.result_label.pack(side="left", fill="both", expand=True)

        _button(result_row, " Copiar ", self._copy, color=GREEN).pack(
            side="right", anchor="n", padx=10, pady=8
        )

        result_row.bind(
            "<Configure>",
            lambda e: self.result_label.configure(wraplength=max(120, e.width - 130)),
        )

    def _decrypt(self):
        text = self.text_entry.get().strip()
        try:
            key = int(self.key_var.get())
        except ValueError:
            messagebox.showerror("Error", "El número de rieles debe ser un entero :)")
            return

        if not text:
            messagebox.showwarning("Aviso", "Ingresa un texto para descifrar.")
            return
        if key < 2:
            messagebox.showerror("Error", "El número de rieles debe ser al menos 2. Por favor:*")
            return
        if key >= len(text):
            messagebox.showerror("Error", "El número de rieles debe ser menor que la longitud del texto.")
            return

        plain = decryptRailFence(text, key)
        self.result_var.set(plain)
        self._draw_matrix(plain, key)

    def _draw_matrix(self, text: str, key: int):
        for w in self.matrix_inner.winfo_children():
            w.destroy()

        matrix = Helpers._build_rail_matrix(text, key)

        for r in range(key):
            tk.Label(
                self.matrix_inner, text=f"R{r + 1}",
                bg=MANTLE, fg=OVERLAY, font=("Consolas", 9), width=3,
            ).grid(row=r, column=0, padx=(6, 4), pady=3)

            for c in range(len(text)):
                char = matrix[r][c]
                if char:
                    bg, fg, weight = BLUE, CRUST, "bold"
                else:
                    bg, fg, weight = SURFACE0, SURFACE2, "normal"
                    char = "·"
                tk.Label(
                    self.matrix_inner, text=char,
                    bg=bg, fg=fg, font=("Consolas", 11, weight),
                    width=2, height=1, relief="flat",
                ).grid(row=r, column=c + 1, padx=2, pady=3)

        self.matrix_inner.update_idletasks()
        self.matrix_canvas.configure(
            scrollregion=self.matrix_canvas.bbox("all"),
            height=max(60, key * 38 + 12),
        )

    def _reset(self):
        self.text_entry.delete(0, tk.END)
        self.key_var.set(3)
        self.result_var.set("—")
        for w in self.matrix_inner.winfo_children():
            w.destroy()
        self.matrix_canvas.configure(height=80)

    def _copy(self):
        value = self.result_var.get()
        if not value or value == "—":
            messagebox.showwarning("Aviso", "No hay texto descifrado para copiar.")
            return
        self.clipboard_clear()
        self.clipboard_append(value)
        messagebox.showinfo("Copiado", "Texto copiado.")

#endregion
#region App
class App(tk.Tk):

    def __init__(self):
        super().__init__()
        self.title("Rail Fence Cipher")
        self.geometry("820x580")
        self.minsize(640, 480)
        self.configure(bg=BG)
        self._apply_styles()
        self._build()

    def _apply_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0, tabmargins=0)
        style.configure(
            "TNotebook.Tab",
            background=SURFACE0, foreground=SUBTEXT,
            padding=[20, 8], font=("Consolas", 11),
            borderwidth=0,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", BLUE)],
            foreground=[("selected", CRUST)],
        )
        style.configure(
            "Horizontal.TScrollbar",
            background=SURFACE1, troughcolor=MANTLE, arrowcolor=OVERLAY,
        )

    def _build(self):
        header = tk.Frame(self, bg=CRUST)
        header.pack(fill="x")
        tk.Label(
            header, text="Rail Fence Cipher",
            bg=CRUST, fg=BLUE, font=("Consolas", 14, "bold"),
            padx=20, pady=10,
        ).pack(side="left")

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=14, pady=14)

        nb.add(CipherTab(nb),  text="  Cifrado  ")
        nb.add(DecipherTab(nb), text="  Descifrado  ")


if __name__ == "__main__":
    App().mainloop()

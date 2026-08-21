import tkinter as tk
from tkinter import ttk, messagebox
from helpers import Helpers
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cipher import encryptRailFence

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

#endregion
#region Tabs
class CipherTab(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent, bg=BG)
        self._build()

    def _build(self):
        # ── Inputs ────────────────────────────────────────────────────────────
        top = tk.Frame(self, bg=BG)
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
        btns = tk.Frame(self, bg=BG)
        btns.pack(anchor="w", padx=24, pady=(4, 16))

        _button(btns, "  Cifrar  ", self._encrypt, color=BLUE).pack(side="left", padx=(0, 10))
        _button(btns, "  Reiniciar  ", self._reset, color=RED).pack(side="left")

        # ── Matrix section ────────────────────────────────────────────────────
        _label(self, "Matriz de cifrado:", fg=GREEN, font=("Consolas", 11, "bold")).pack(
            anchor="w", padx=24, pady=(0, 6)
        )

        matrix_wrap = tk.Frame(self, bg=MANTLE, highlightthickness=1, highlightbackground=SURFACE0)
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
        _label(self, "Texto cifrado:", fg=GREEN, font=("Consolas", 11, "bold")).pack(
            anchor="w", padx=24, pady=(0, 6)
        )

        result_row = tk.Frame(self, bg=MANTLE, highlightthickness=1, highlightbackground=SURFACE0)
        result_row.pack(fill="x", padx=24)

        self.result_var = tk.StringVar(value="—")
        tk.Label(
            result_row, textvariable=self.result_var,
            bg=MANTLE, fg=YELLOW, font=("Consolas", 15, "bold"),
            anchor="w", padx=14, pady=12,
        ).pack(side="left", fill="x", expand=True)

        _button(result_row, " Copiar ", self._copy, color=GREEN).pack(
            side="right", padx=10, pady=8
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
        # TODO: quitale el banner y reemplazalo por uno real cuando ya tengas la funcion
        # asi como en el cipher
        banner = tk.Frame(self, bg=SURFACE0, highlightthickness=0)
        banner.pack(fill="x", padx=24, pady=(20, 0))
        tk.Label(
            banner, text="Echale ganas Liz",
            bg=SURFACE0, fg=OVERLAY, font=("Consolas", 12, "italic"),
            padx=14, pady=8, anchor="w",
        ).pack(fill="x")

        _label(self, "Descifrado", fg=SUBTEXT, font=("Consolas", 18, "bold")).pack(
            anchor="w", padx=24, pady=(22, 4)
        )
        _label(
            self,
            "Esta pestaña permite descifrar un texto usando Rail Fence Cipher.",
            fg=OVERLAY, font=("Consolas", 10),
        ).pack(anchor="w", padx=24, pady=(0, 20))

        form = tk.Frame(self, bg=SURFACE0)
        form.pack(fill="x", padx=24, pady=4)
        form.columnconfigure(1, weight=1)

        # TODO: quitale state="disabled" y disabledbackground de los Entry para que se puedan usar
        # o no, o nadota
        for row, lbl in enumerate(("Texto cifrado:", "Número de rieles:")):
            tk.Label(form, text=lbl, bg=SURFACE0, fg=OVERLAY, font=("Consolas", 11)).grid(
                row=row, column=0, sticky="w", padx=12, pady=10
            )
            e = tk.Entry(
                form, bg=SURFACE1, fg=OVERLAY, font=("Consolas", 12),
                relief="flat", bd=6, state="disabled", disabledbackground=SURFACE1,
            )
            e.grid(row=row, column=1, sticky="ew", padx=(10, 12), pady=10)

        # TODO: quitale state="disabled", cambia colores bg/fg a los activos (como el BLUE/CRUST)
        #       y asigna command=self._decrypt apuntando al metodo que implemente el descifrado
        tk.Button(
            form, text="  Descifrar  ",
            bg=SURFACE1, fg=OVERLAY, font=("Consolas", 11, "bold"),
            relief="flat", padx=18, pady=6, state="disabled", bd=0,
        ).grid(row=2, column=0, columnspan=2, pady=(6, 16))

        # TODO: agrega debajo del boton una seccion de resultado igual a la del CipherTab
        # aunque ps pa q queremos copiar eso eda, pero por si acaso

        # TODO: implementar el metodo _decrypt(self) que:
        #         1. Lea el texto cifrado y no se si pida el numero de rieles aqui? ???
        #         2. ya uego mandas a llamar tu mertodo 
        #         3. y que muestre el resultado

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

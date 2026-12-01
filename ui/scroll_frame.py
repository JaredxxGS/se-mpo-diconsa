
import tkinter as tk
from tkinter import ttk

from ui.estilos import COLORES


class FrameConScroll(ttk.Frame):
    """Marco con Canvas y Scrollbar vertical compatible con rueda del raton"""

    def __init__(self, parent, padding: int = 14) -> None:
        super().__init__(parent, style="Card.TFrame")
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        self.canvas = tk.Canvas(
            self,
            bg=COLORES["tarjeta"],
            highlightthickness=0,
            borderwidth=0,
        )
        self.scroll_y = ttk.Scrollbar(
            self, orient="vertical", command=self.canvas.yview
        )
        self.canvas.configure(yscrollcommand=self.scroll_y.set)

        self.canvas.grid(row=0, column=0, sticky="nsew")
        self.scroll_y.grid(row=0, column=1, sticky="ns")

        self.interior = ttk.Frame(self.canvas, style="Card.TFrame", padding=padding)
        self._ventana_id = self.canvas.create_window(
            (0, 0), window=self.interior, anchor="nw"
        )

        self.interior.bind("<Configure>", self._ajustar_region)
        self.canvas.bind("<Configure>", self._ajustar_ancho)

        # Activar scroll con rueda solo cuando el cursor entra al contenedor
        self.canvas.bind("<Enter>", self._vincular_rueda)
        self.canvas.bind("<Leave>", self._desvincular_rueda)

    def _ajustar_region(self, _event=None) -> None:
        self.canvas.configure(scrollregion=self.canvas.bbox("all"))

    def _ajustar_ancho(self, event) -> None:
        self.canvas.itemconfig(self._ventana_id, width=event.width)

    def _vincular_rueda(self, _event=None) -> None:
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self.canvas.bind_all("<Button-4>", self._on_linux_scroll)
        self.canvas.bind_all("<Button-5>", self._on_linux_scroll)

    def _desvincular_rueda(self, _event=None) -> None:
        self.canvas.unbind_all("<MouseWheel>")
        self.canvas.unbind_all("<Button-4>")
        self.canvas.unbind_all("<Button-5>")

    def _on_mousewheel(self, event) -> None:
        # Solo desplaza si el contenido excede la altura visible
        if self.canvas.yview() == (0.0, 1.0):
            return
        paso = -1 if event.delta > 0 else 1
        self.canvas.yview_scroll(paso, "units")

    def _on_linux_scroll(self, event) -> None:
        if self.canvas.yview() == (0.0, 1.0):
            return
        paso = -1 if event.num == 4 else 1
        self.canvas.yview_scroll(paso, "units")
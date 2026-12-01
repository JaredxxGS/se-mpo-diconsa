"""
Ventana principal de la aplicación de escritorio del sistema
"""

import tkinter as tk
from tkinter import ttk

from core.cargador_reglas import BaseConocimiento
from core.motor_inferencia import MotorInferencia
from ui.estilos import COLORES, configurar_estilos
from ui.tab_recepcion import TabRecepcion
from ui.tab_reglas import TabBaseConocimiento
from ui.tab_resurtido import TabResurtido


class VentanaPrincipal(tk.Tk):
    """Contenedor raíz con encabezado institucional y pestañas operativas"""

    def __init__(self, base_conocimiento: BaseConocimiento, motor: MotorInferencia) -> None:
        super().__init__()
        self.bc = base_conocimiento
        self.motor = motor

        self.title("SE-MPO DICONSA — Sistema Experto de Almacén y Resurtido PEPS")
        self.geometry("1200x760")
        self.minsize(1040, 660)
        self.configure(bg=COLORES["fondo"])

        configurar_estilos(self)
        self._construir_encabezado()
        self._construir_pestanas()
        self._construir_pie()

    def _construir_encabezado(self) -> None:
        header = tk.Frame(self, bg=COLORES["primario"], padx=18, pady=12)
        header.pack(fill="x")

        tk.Label(
            header,
            text="SE-MPO DICONSA",
            bg=COLORES["primario"],
            fg="#FFFFFF",
            font=("Segoe UI", 16, "bold"),
        ).pack(anchor="w")

        tk.Label(
            header,
            text=(
                "Sistema Experto del Manual de Procedimientos Operativos DICONSA–SEGALMEX V2.0  |  "
                "Módulos: Recepción de Proveedor, Clasificación en Almacén y Resurtido PEPS"
            ),
            bg=COLORES["primario"],
            fg="#E0ECE9",
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(2, 0))

        # Franja decorativa dorada
        tk.Frame(self, bg=COLORES["dorado"], height=4).pack(fill="x")

    def _construir_pestanas(self) -> None:
        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=(10, 6))

        tab1 = TabRecepcion(notebook, self.motor)
        tab2 = TabResurtido(notebook, self.motor)
        tab3 = TabBaseConocimiento(notebook, self.bc)

        notebook.add(tab1, text="  1. Recepción y Almacenamiento ")
        notebook.add(tab2, text="  2. Resurtido PEPS y Piso de Ventas ")
        notebook.add(tab3, text="  3. Base de Conocimiento")

    def _construir_pie(self) -> None:
        total, _ = self.bc.resumen_estadistico()
        footer = tk.Frame(self, bg="#E6ECE9", padx=14, pady=5)
        footer.pack(fill="x", side="bottom")

        tk.Label(
            footer,
            text=(
                f"Fuente: {self.bc.metadatos.get('fuente_conocimiento', 'MPO DICONSA V2.0')}  |  "
                f"Reglas cargadas: {total}  |  Lenguaje Open-Source: Python 3 + Tkinter"
            ),
            bg="#E6ECE9",
            fg=COLORES["texto_suave"],
            font=("Segoe UI", 8),
        ).pack(side="left")
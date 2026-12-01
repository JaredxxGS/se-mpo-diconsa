

import tkinter as tk
from tkinter import messagebox, ttk

from core.cargador_reglas import BaseConocimiento
from ui.estilos import COLORES, FUENTES
from ui.formato_hechos import (
    SEVERIDADES_LEGIBLES,
    VALORES_LEGIBLES,
    formatear_condicion,
)

FILTROS_MODULO = {
    "Todos": None,
    "Recepción": "recepcion",
    "Resurtido": "resurtido",
}


class TabBaseConocimiento(ttk.Frame):
    """Muestra y filtra las reglas cargadas desde el archivo JSON externo"""

    def __init__(self, parent, base_conocimiento: BaseConocimiento) -> None:
        super().__init__(parent, padding=12)
        self.bc = base_conocimiento
        self._reglas_visibles = []
        self._construir_ui()
        self._poblar_tabla()

    def _construir_ui(self) -> None:
        barra = ttk.Frame(self, style="Card.TFrame", padding=10)
        barra.pack(fill="x", pady=(0, 10))

        self.lbl_resumen = ttk.Label(barra, text="", style="CardBold.TLabel")
        self.lbl_resumen.pack(side="left")

        controles = ttk.Frame(barra, style="Card.TFrame")
        controles.pack(side="right")

        ttk.Label(controles, text="Filtrar módulo:", style="Card.TLabel").pack(side="left", padx=(0, 6))
        self.var_filtro = tk.StringVar(value="Todos")
        self.cb_filtro = ttk.Combobox(
            controles,
            textvariable=self.var_filtro,
            values=list(FILTROS_MODULO.keys()),
            state="readonly",
            width=14,
        )
        self.cb_filtro.pack(side="left", padx=(0, 10))
        self.cb_filtro.bind("<<ComboboxSelected>>", self._al_cambiar_filtro)

        ttk.Button(
            controles,
            text="Recargar archivo JSON",
            style="Secundario.TButton",
            command=self._recargar_json,
        ).pack(side="left")

        # Tabla de reglas ocupando todo el ancho disponible
        marco_tabla = ttk.Frame(self, style="Card.TFrame", padding=6)
        marco_tabla.pack(fill="both", expand=True, pady=(0, 10))
        marco_tabla.columnconfigure(0, weight=1)
        marco_tabla.rowconfigure(0, weight=1)

        columnas = ("id", "modulo", "nombre", "severidad", "prioridad", "certeza", "referencia")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", selectmode="browse")

        encabezados = [
            ("id", "Clave", 85, 75, False),
            ("modulo", "Módulo", 95, 85, False),
            ("nombre", "Nombre de la Regla", 350, 220, True),
            ("severidad", "Severidad", 105, 95, False),
            ("prioridad", "Prioridad", 75, 65, False),
            ("certeza", "Factor", 70, 60, False),
            ("referencia", "Referencia en Manual", 340, 220, True),
        ]
        for col, titulo, ancho, minimo, estirar in encabezados:
            self.tabla.heading(col, text=titulo)
            self.tabla.column(col, width=ancho, minwidth=minimo, anchor="w", stretch=estirar)

        scroll_y = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tabla.yview)
        scroll_x = ttk.Scrollbar(marco_tabla, orient="horizontal", command=self.tabla.xview)
        self.tabla.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)

        self.tabla.grid(row=0, column=0, sticky="nsew")
        scroll_y.grid(row=0, column=1, sticky="ns")
        scroll_x.grid(row=1, column=0, sticky="ew")

        self.tabla.bind("<<TreeviewSelect>>", self._mostrar_detalle)

        # Panel inferior con descripcion formal en espanol natural
        marco_det = ttk.LabelFrame(
            self,
            text="Inspección Formal de la Regla Seleccionada (SI → ENTONCES)",
            style="Card.TLabelframe",
            padding=10,
        )
        marco_det.pack(fill="x")

        self.txt_detalle = tk.Text(
            marco_det,
            height=7,
            wrap="word",
            font=FUENTES["cuerpo"],
            bg="#FFFFFF",
            fg=COLORES["texto"],
            relief="flat",
            padx=6,
            pady=4,
            state="disabled",
        )
        self.txt_detalle.tag_configure("etiqueta", font=("Segoe UI", 10, "bold"), foreground=COLORES["primario"])
        self.txt_detalle.tag_configure("cuerpo", font=FUENTES["cuerpo"], foreground=COLORES["texto"])
        self.txt_detalle.pack(fill="x")

    def _al_cambiar_filtro(self, _event=None) -> None:
        self.cb_filtro.selection_clear()
        self._poblar_tabla()

    def _poblar_tabla(self) -> None:
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        modulo = FILTROS_MODULO[self.var_filtro.get()]
        self._reglas_visibles = self.bc.obtener_reglas(modulo)

        total, conteo = self.bc.resumen_estadistico()
        self.lbl_resumen.config(
            text=(
                f"Base de Conocimiento activa: {total} reglas "
                f"(Recepción: {conteo.get('recepcion', 0)} | Resurtido: {conteo.get('resurtido', 0)})"
            )
        )

        for idx, r in enumerate(self._reglas_visibles):
            self.tabla.insert(
                "",
                "end",
                iid=str(idx),
                values=(
                    r.id,
                    VALORES_LEGIBLES.get(r.modulo, r.modulo),
                    r.nombre,
                    SEVERIDADES_LEGIBLES.get(r.severidad, r.severidad.upper()),
                    r.prioridad,
                    f"{r.factor_certeza * 100:.0f}%",
                    r.referencia_manual,
                ),
            )

        if self._reglas_visibles:
            self.tabla.selection_set("0")
            self._mostrar_detalle()

    def _mostrar_detalle(self, _event=None) -> None:
        sel = self.tabla.selection()
        if not sel:
            return
        regla = self._reglas_visibles[int(sel[0])]

        antecedente = "  Y  ".join(formatear_condicion(c) for c in regla.condiciones)

        self.txt_detalle.config(state="normal")
        self.txt_detalle.delete("1.0", "end")
        self.txt_detalle.insert("end", f"Regla [{regla.id}] — {regla.nombre}  |  ", "etiqueta")
        self.txt_detalle.insert("end", f"Fuente: {regla.referencia_manual}\n", "cuerpo")
        self.txt_detalle.insert("end", "SI: ", "etiqueta")
        self.txt_detalle.insert("end", f"{antecedente}\n", "cuerpo")
        self.txt_detalle.insert("end", "ENTONCES: ", "etiqueta")
        self.txt_detalle.insert("end", f"{regla.recomendacion}\n", "cuerpo")
        self.txt_detalle.insert("end", "JUSTIFICACIÓN: ", "etiqueta")
        self.txt_detalle.insert("end", f"{regla.explicacion}", "cuerpo")
        self.txt_detalle.config(state="disabled")

    def _recargar_json(self) -> None:
        try:
            self.bc.cargar()
            self._poblar_tabla()
            messagebox.showinfo(
                "Base de Conocimiento",
                "Las reglas se recargaron correctamente desde el archivo JSON",
            )
        except Exception as exc:
            messagebox.showerror("Error al recargar archivo JSON", str(exc))
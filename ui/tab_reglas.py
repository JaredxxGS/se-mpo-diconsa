"""
Sección 3: Visor de la Base de Conocimiento y del motor de inferencia
Demuestra la separación formal entre el conocimiento y el motor de inferencia
"""

import tkinter as tk
from tkinter import messagebox, ttk

from core.cargador_reglas import BaseConocimiento
from ui.estilos import COLORES, FUENTES


class TabBaseConocimiento(ttk.Frame):
    """Muestra y filtra las reglas cargadas desde data/base_conocimiento.json"""

    def __init__(self, parent, base_conocimiento: BaseConocimiento) -> None:
        super().__init__(parent, padding=12)
        self.bc = base_conocimiento
        self._reglas_visibles = []
        self._construir_ui()
        self._poblar_tabla()

    def _construir_ui(self) -> None:
        # Barra superior
        barra = ttk.Frame(self, style="Card.TFrame", padding=10)
        barra.pack(fill="x", pady=(0, 10))

        self.lbl_resumen = ttk.Label(barra, text="", style="CardBold.TLabel")
        self.lbl_resumen.pack(side="left")

        controles = ttk.Frame(barra, style="Card.TFrame")
        controles.pack(side="right")

        ttk.Label(controles, text="Filtrar módulo:", style="Card.TLabel").pack(side="left", padx=(0, 6))
        self.var_filtro = tk.StringVar(value="Todos")
        cb = ttk.Combobox(
            controles,
            textvariable=self.var_filtro,
            values=["Todos", "recepcion", "resurtido"],
            state="readonly",
            width=14,
        )
        cb.pack(side="left", padx=(0, 10))
        cb.bind("<<ComboboxSelected>>", lambda _e: self._poblar_tabla())

        ttk.Button(
            controles,
            text="Recargar JSON",
            style="Secundario.TButton",
            command=self._recargar_json,
        ).pack(side="left")

        # Tabla de reglas
        marco_tabla = ttk.Frame(self, style="Card.TFrame", padding=6)
        marco_tabla.pack(fill="both", expand=True, pady=(0, 10))

        columnas = ("id", "modulo", "nombre", "severidad", "prioridad", "certeza", "referencia")
        self.tabla = ttk.Treeview(marco_tabla, columns=columnas, show="headings", selectmode="browse")

        encabezados = [
            ("id", "ID Regla", 90),
            ("modulo", "Módulo", 90),
            ("nombre", "Nombre de la Regla", 290),
            ("severidad", "Severidad", 95),
            ("prioridad", "Prioridad", 75),
            ("certeza", "Certeza", 70),
            ("referencia", "Referencia en Manual V2.0", 280),
        ]
        for col, titulo, ancho in encabezados:
            self.tabla.heading(col, text=titulo)
            self.tabla.column(col, width=ancho, anchor="w")

        scroll = ttk.Scrollbar(marco_tabla, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscrollcommand=scroll.set)
        self.tabla.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tabla.bind("<<TreeviewSelect>>", self._mostrar_detalle)

        # Panel inferior de inspección formal SI -> ENTONCES
        marco_det = ttk.LabelFrame(
            self,
            text="Inspección Formal de la Regla Seleccionada (SI, ENTONCES)",
            style="Card.TLabelframe",
            padding=10,
        )
        marco_det.pack(fill="x")

        self.txt_detalle = tk.Text(
            marco_det,
            height=7,
            wrap="word",
            font=FUENTES["codigo"],
            bg="#FFFFFF",
            fg=COLORES["texto"],
            relief="flat",
            state="disabled",
        )
        self.txt_detalle.pack(fill="x")

    def _poblar_tabla(self) -> None:
        for item in self.tabla.get_children():
            self.tabla.delete(item)

        filtro = self.var_filtro.get()
        modulo = None if filtro == "Todos" else filtro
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
                    r.modulo,
                    r.nombre,
                    r.severidad.upper(),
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

        conds = []
        for c in regla.condiciones:
            rhs = f"hecho[{c.valor_hecho}]" if c.valor_hecho else repr(c.valor)
            conds.append(f"({c.hecho} {c.operador} {rhs})")
        antecedente = "  Y  ".join(conds)

        derivados = (
            ", ".join(f"{k}={v}" for k, v in regla.hechos_derivados.items())
            if regla.hechos_derivados
            else "Ninguno"
        )

        texto = (
            f"REGLA [{regla.id}] — {regla.nombre}  |  Fuente: {regla.referencia_manual}\n"
            f"SI:        {antecedente}\n"
            f"ENTONCES:  {regla.recomendacion}\n"
            f"DERIVA:    {derivados}\n"
            f"JUSTIFICA: {regla.explicacion}"
        )

        self.txt_detalle.config(state="normal")
        self.txt_detalle.delete("1.0", "end")
        self.txt_detalle.insert("1.0", texto)
        self.txt_detalle.config(state="disabled")

    def _recargar_json(self) -> None:
        try:
            self.bc.cargar()
            self._poblar_tabla()
            messagebox.showinfo(
                "Base de Conocimiento",
                "Las reglas se recargaron correctamente desde data/base_conocimiento.json",
            )
        except Exception as exc:
            messagebox.showerror("Error al recargar JSON", str(exc))
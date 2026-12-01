
import tkinter as tk
from tkinter import ttk
from typing import List, Tuple

from core.modelos import ResultadoInferencia
from ui.estilos import COLORES, FUENTES
from ui.formato_hechos import SEVERIDADES_LEGIBLES, formatear_hecho


ETIQUETAS_ALERTA = {
    "critica": ("ACCIÓN CRÍTICA", COLORES["critica_bg"], COLORES["critica_fg"]),
    "advertencia": ("ADVERTENCIA OPERATIVA", COLORES["advertencia_bg"], COLORES["advertencia_fg"]),
    "operativa": ("PROCEDIMIENTO ESTÁNDAR", COLORES["operativa_bg"], COLORES["operativa_fg"]),
    "normativa": ("LINEAMIENTO NORMATIVO", COLORES["normativa_bg"], COLORES["normativa_fg"]),
}


class PanelResultados(ttk.Frame):
    """Panel derecho compartido por las secciones de Recepcion y Resurtido"""

    def __init__(self, parent) -> None:
        super().__init__(parent, style="Card.TFrame", padding=14)
        self._construir_ui()

    def _construir_ui(self) -> None:
        ttk.Label(
            self,
            text="Dictamen del Sistema Experto y Módulo de Explicación",
            style="CardBold.TLabel",
        ).pack(anchor="w", pady=(0, 8))

        # Banner superior de estado
        self.banner = tk.Frame(self, bg=COLORES["normativa_bg"], padx=12, pady=10)
        self.banner.pack(fill="x", pady=(0, 10))

        self.lbl_estado = tk.Label(
            self.banner,
            text="EN ESPERA DE HECHOS",
            bg=COLORES["normativa_bg"],
            fg=COLORES["normativa_fg"],
            font=("Segoe UI", 11, "bold"),
            anchor="w",
        )
        self.lbl_estado.pack(fill="x")

        self.lbl_metricas = tk.Label(
            self.banner,
            text="Capture los datos del producto y presione Evaluar con Sistema Experto",
            bg=COLORES["normativa_bg"],
            fg=COLORES["texto"],
            font=FUENTES["pequena"],
            anchor="w",
            justify="left",
            wraplength=540,
        )
        self.lbl_metricas.pack(fill="x", pady=(4, 0))

        # Sub-pestanas para separar Dictamen, Explicacion y Memoria de Trabajo
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True)

        self.txt_dictamen = self._crear_area_texto("Recomendaciones Operativas")
        self.txt_traza = self._crear_area_texto("Explicación (Traza de Reglas)")
        self.txt_memoria = self._crear_area_texto("Memoria de Trabajo")

        self._configurar_tags(self.txt_dictamen)
        self._configurar_tags(self.txt_traza)
        self._configurar_tags(self.txt_memoria)

    def _crear_area_texto(self, titulo_tab: str) -> tk.Text:
        contenedor = ttk.Frame(self.notebook, style="Card.TFrame", padding=4)
        self.notebook.add(contenedor, text=titulo_tab)

        scroll = ttk.Scrollbar(contenedor, orient="vertical")
        scroll.pack(side="right", fill="y")

        txt = tk.Text(
            contenedor,
            wrap="word",
            font=FUENTES["cuerpo"],
            bg="#FFFFFF",
            fg=COLORES["texto"],
            relief="flat",
            padx=10,
            pady=10,
            yscrollcommand=scroll.set,
            state="disabled",
        )
        txt.pack(fill="both", expand=True)
        scroll.config(command=txt.yview)
        return txt

    @staticmethod
    def _configurar_tags(txt: tk.Text) -> None:
        txt.tag_configure("titulo", font=("Segoe UI", 10, "bold"), foreground=COLORES["primario"])
        txt.tag_configure("critica", font=("Segoe UI", 10, "bold"), foreground=COLORES["critica_fg"])
        txt.tag_configure("advertencia", font=("Segoe UI", 10, "bold"), foreground=COLORES["advertencia_fg"])
        txt.tag_configure("operativa", font=("Segoe UI", 10, "bold"), foreground=COLORES["operativa_fg"])
        txt.tag_configure("normativa", font=("Segoe UI", 10, "bold"), foreground=COLORES["normativa_fg"])
        txt.tag_configure("meta", font=FUENTES["pequena"], foreground=COLORES["texto_suave"])
        txt.tag_configure("cuerpo", font=FUENTES["cuerpo"], foreground=COLORES["texto"])

    @staticmethod
    def _escribir(txt: tk.Text, bloques: List[Tuple[str, str]]) -> None:
        txt.config(state="normal")
        txt.delete("1.0", "end")
        for texto, tag in bloques:
            txt.insert("end", texto, tag)
        txt.config(state="disabled")

    def mostrar_resultado(self, res: ResultadoInferencia) -> None:
        """Renderiza el objeto ResultadoInferencia en el banner y las 3 vistas"""
        etiqueta, bg, fg = ETIQUETAS_ALERTA.get(
            res.nivel_alerta, ETIQUETAS_ALERTA["normativa"]
        )
        self.banner.config(bg=bg)
        self.lbl_estado.config(
            text=f"{etiqueta}  —  {res.producto}",
            bg=bg,
            fg=fg,
        )

        ubicacion = res.hechos_finales.get("ubicacion_almacen") or res.hechos_finales.get(
            "destino_piso_ventas"
        )
        ubicacion = res.hechos_finales.get("ubicacion_almacen") or res.hechos_finales.get(
            "destino_piso_ventas"
        )

        avisos_extra = []
        if ubicacion:
            avisos_extra.append(f"Ubicación / Destino asignado: {ubicacion}")
        if res.detenido_por_regla_terminal:
            avisos_extra.append(
                f"Flujo detenido automáticamente por regla terminal ({res.detenido_por_regla_terminal})"
            )
        if res.limite_ciclos_alcanzado:
            avisos_extra.append(
                "Aviso: se alcanzó el límite máximo de ciclos con reglas pendientes"
            )
        linea_ubicacion = ("\n" + "  |  ".join(avisos_extra)) if avisos_extra else ""

        self.lbl_metricas.config(
            text=(
                f"Índice de confianza operativa (por reglas): {res.indice_confianza * 100:.0f}%   |   "
                f"Reglas activadas: {len(res.recomendaciones)}   |   "
                f"Ciclos de inferencia: {res.ciclos_ejecutados}"
                f"{linea_ubicacion}"
            ),
            bg=bg,
            fg=COLORES["texto"],
        )

        # 1) Pestana de Recomendaciones
        bloques_rec: List[Tuple[str, str]] = []
        for idx, rec in enumerate(res.recomendaciones, start=1):
            sev = rec["severidad"]
            sev_texto = SEVERIDADES_LEGIBLES.get(sev, sev.upper())
            bloques_rec.append(
                (f"{idx}) [{rec['id']}] {rec['nombre']} ({sev_texto})\n", sev)
            )
            bloques_rec.append((f"    {rec['recomendacion']}\n", "cuerpo"))
            bloques_rec.append(
                (
                    f"    Manual: {rec['referencia_manual']}  |  "
                    f"Factor de regla: {rec['factor_certeza']*100:.0f}%  |  Ciclo: {rec['ciclo']}\n\n",
                    "meta",
                )
            )
        self._escribir(self.txt_dictamen, bloques_rec)

        # 2) Pestana de Explicacion limpia sin claves internas
        bloques_traza: List[Tuple[str, str]] = [
            (
                "Encadenamiento hacia adelante (Forward Chaining) ejecutado paso a paso:\n\n",
                "titulo",
            )
        ]
        for paso in res.traza_explicacion:
            bloques_traza.append(
                (f"▸ Ciclo {paso.ciclo} — Regla {paso.regla_id}: {paso.nombre_regla}\n", paso.severidad)
            )
            bloques_traza.append((f"   Justificación: {paso.explicacion}\n", "cuerpo"))
            bloques_traza.append((f"   Fuente en manual: {paso.referencia_manual}\n\n", "meta"))
        self._escribir(self.txt_traza, bloques_traza)

        # 3) Pestana de Memoria de Trabajo en lenguaje academico legible
        bloques_mem: List[Tuple[str, str]] = [
            ("Estado final de la Memoria de Trabajo (hechos evaluados y conclusiones inferidas):\n\n", "titulo")
        ]
        claves_ordenadas = sorted(
            res.hechos_finales.items(),
            key=lambda par: formatear_hecho(par[0], par[1])[0],
        )
        for clave, valor in claves_ordenadas:
            nombre_legible, valor_legible = formatear_hecho(clave, valor)
            bloques_mem.append((f"  • {nombre_legible}: ", "titulo"))
            bloques_mem.append((f"{valor_legible}\n", "cuerpo"))
        self._escribir(self.txt_memoria, bloques_mem)

        self.notebook.select(0)

    def limpiar(self) -> None:
        self.banner.config(bg=COLORES["normativa_bg"])
        self.lbl_estado.config(
            text="EN ESPERA DE HECHOS",
            bg=COLORES["normativa_bg"],
            fg=COLORES["normativa_fg"],
        )
        self.lbl_metricas.config(
            text="Capture los datos del producto y presione Evaluar con Sistema Experto",
            bg=COLORES["normativa_bg"],
            fg=COLORES["texto"],
        )
        for txt in (self.txt_dictamen, self.txt_traza, self.txt_memoria):
            self._escribir(txt, [])
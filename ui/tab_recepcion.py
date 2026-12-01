
import tkinter as tk
from tkinter import messagebox, ttk
from core.validacion import ErrorValidacionEntrada, validar_hechos_recepcion
from core.motor_inferencia import MotorInferencia
from ui.panel_resultados import PanelResultados
from ui.scroll_frame import FrameConScroll


CATEGORIAS_ALMACEN = {
    "Químicos y Limpieza (Cloro, Detergentes, Jabón)": "quimicos_limpieza",
    "Papel Higiénico y Servilletas (Barrera Neutral)": "papel_higiene",
    "Enlatados, Aceites y Conservas": "enlatados_aceites",
    "Granos Básicos (Arroz, Frijol, Azúcar, Harinas)": "granos_basicos",
    "Galletas, Pan y Cereales": "pan_galletas_cereales",
    "Bebidas (Agua, Jugos, Refrescos)": "bebidas",
    "Bultos Pesados (Maíz, Alimento para Mascotas)": "bultos_pesados",
}

NIVELES_PESO = {
    "Pesado (Cajas de aceite, sacos)": "pesado",
    "Medio (Empaques estándar)": "medio",
    "Ligero (Pan, galletas, cereales)": "ligero",
}


class TabRecepcion(ttk.Frame):
    """Pestana operativa para recepcion y acomodo de mercancia en almacen"""

    def __init__(self, parent, motor: MotorInferencia) -> None:
        super().__init__(parent, padding=12)
        self.motor = motor
        self._construir_ui()

    def _construir_ui(self) -> None:
        self.columnconfigure(0, weight=2, uniform="col")
        self.columnconfigure(1, weight=3, uniform="col")
        self.rowconfigure(0, weight=1)

        contenedor_scroll = FrameConScroll(self, padding=14)
        contenedor_scroll.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        form = contenedor_scroll.interior

        ttk.Label(
            form,
            text="Recepción y Clasificación en Almacén",
            style="CardBold.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            form,
            text="Evalúa control de calidad, cuarentena y ubicación exacta en áreas 1 a 4",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(2, 12))

        # Grupo 1: Datos del producto
        grp_prod = ttk.LabelFrame(
            form, text="1) Datos del Producto", style="Card.TLabelframe", padding=10
        )
        grp_prod.pack(fill="x", pady=(0, 10))

        ttk.Label(grp_prod, text="Nombre del producto:", style="Card.TLabel").pack(anchor="w")
        self.var_producto = tk.StringVar(value="Cloro Cloralex 1 litro")
        ttk.Entry(grp_prod, textvariable=self.var_producto).pack(fill="x", pady=(2, 8))

        ttk.Label(grp_prod, text="Categoría de almacenamiento:", style="Card.TLabel").pack(anchor="w")
        self.var_categoria = tk.StringVar(value=list(CATEGORIAS_ALMACEN.keys())[0])
        cb_cat = ttk.Combobox(
            grp_prod,
            textvariable=self.var_categoria,
            values=list(CATEGORIAS_ALMACEN.keys()),
            state="readonly",
        )
        cb_cat.pack(fill="x", pady=(2, 8))
        cb_cat.bind("<<ComboboxSelected>>", self._actualizar_campos_dinamicos)

        ttk.Label(grp_prod, text="Nivel de peso del paquete:", style="Card.TLabel").pack(anchor="w")
        self.var_peso = tk.StringVar(value=list(NIVELES_PESO.keys())[1])
        self.cb_peso = ttk.Combobox(
            grp_prod,
            textvariable=self.var_peso,
            values=list(NIVELES_PESO.keys()),
            state="readonly",
        )
        self.cb_peso.pack(fill="x", pady=(2, 8))

        self.var_liquido = tk.BooleanVar(value=True)
        self.chk_liquido = ttk.Checkbutton(
            grp_prod,
            text="Es químico líquido fuerte o corrosivo (como cloro)",
            variable=self.var_liquido,
            style="Card.TCheckbutton",
        )
        self.chk_liquido.pack(anchor="w")

        # Grupo 2: Inspeccion en recepcion
        grp_insp = ttk.LabelFrame(
            form, text="2) Inspección de Recepción", style="Card.TLabelframe", padding=10
        )
        grp_insp.pack(fill="x", pady=(0, 10))

        self.var_formulario = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            grp_insp,
            text="Coincide con el formulario de entrega (cantidad y descripción)",
            variable=self.var_formulario,
            style="Card.TCheckbutton",
        ).pack(anchor="w", pady=2)

        self.var_danado = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            grp_insp,
            text="Presenta daños físicos, roturas o maltrato",
            variable=self.var_danado,
            style="Card.TCheckbutton",
        ).pack(anchor="w", pady=2)

        self.var_caducados_previos = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            grp_insp,
            text="Se detectaron productos caducados ya almacenados en el anaquel",
            variable=self.var_caducados_previos,
            style="Card.TCheckbutton",
        ).pack(anchor="w", pady=2)

        fila_cad = ttk.Frame(grp_insp, style="Card.TFrame")
        fila_cad.pack(fill="x", pady=(8, 0))
        ttk.Label(
            fila_cad,
            text="Días restantes para caducidad (0 equivale a vencido):",
            style="Card.TLabel",
        ).pack(side="left")
        self.var_dias = tk.StringVar(value="90")
        ttk.Spinbox(fila_cad, from_=0, to=1095, textvariable=self.var_dias, width=8).pack(side="right")

        # Botones de accion
        acciones = ttk.Frame(form, style="Card.TFrame")
        acciones.pack(fill="x", pady=(6, 8))
        ttk.Button(
            acciones,
            text="Evaluar con Sistema Experto",
            style="Primario.TButton",
            command=self._evaluar,
        ).pack(side="left", fill="x", expand=True, padx=(0, 6))
        ttk.Button(
            acciones,
            text="Limpiar",
            style="Secundario.TButton",
            command=self._limpiar,
        ).pack(side="right")

        # Casos de prueba rapidos
        grp_ej = ttk.LabelFrame(
            form, text="Casos de Prueba Rápidos", style="Card.TLabelframe", padding=8
        )
        grp_ej.pack(fill="x")

        ttk.Button(
            grp_ej,
            text="Caso 1: Cloro próximo a caducar y merma previa",
            style="Secundario.TButton",
            command=self._cargar_caso_1,
        ).pack(fill="x", pady=2)
        ttk.Button(
            grp_ej,
            text="Caso 2: Lote dañado (Rechazo a distribuidor)",
            style="Secundario.TButton",
            command=self._cargar_caso_2,
        ).pack(fill="x", pady=2)
        ttk.Button(
            grp_ej,
            text="Caso 3: Costal de maíz (Tarima central a 15 centímetros)",
            style="Secundario.TButton",
            command=self._cargar_caso_3,
        ).pack(fill="x", pady=2)

        self.panel_resultados = PanelResultados(self)
        self.panel_resultados.grid(row=0, column=1, sticky="nsew")

        self._actualizar_campos_dinamicos()

    def _actualizar_campos_dinamicos(self, _event=None) -> None:
        cat = CATEGORIAS_ALMACEN[self.var_categoria.get()]
        if cat == "quimicos_limpieza":
            self.chk_liquido.state(["!disabled"])
        else:
            self.var_liquido.set(False)
            self.chk_liquido.state(["disabled"])

        if cat in ("enlatados_aceites", "granos_basicos"):
            self.cb_peso.config(state="readonly")
        else:
            self.cb_peso.config(state="disabled")

    def _evaluar(self) -> None:
        nombre = self.var_producto.get().strip() or "Producto sin nombre"
        try:
            dias = int(self.var_dias.get().strip())
        except ValueError:
            messagebox.showwarning(
                "Dato inválido",
                "Los días restantes para caducidad deben ser un número entero",
            )
            return

        cat = CATEGORIAS_ALMACEN[self.var_categoria.get()]
        hechos = {
            "formulario_coincide": self.var_formulario.get(),
            "producto_danado": self.var_danado.get(),
            "dias_caducidad": dias,
            "hay_caducados_en_almacen": self.var_caducados_previos.get(),
            "categoria": cat,
        }

        # Agregar solo atributos que aplican a la categoria elegida
        if cat == "quimicos_limpieza":
            hechos["es_liquido_fuerte"] = self.var_liquido.get()
        if cat in ("enlatados_aceites", "granos_basicos"):
            hechos["peso_nivel"] = NIVELES_PESO[self.var_peso.get()]

        resultado = self.motor.inferir(
            modulo="recepcion",
            hechos_iniciales=hechos,
            nombre_producto=nombre,
        )
        self.panel_resultados.mostrar_resultado(resultado)

    def _limpiar(self) -> None:
        """Restablece completamente todos los controles al estado inicial"""
        self.var_producto.set("")
        self.var_categoria.set(list(CATEGORIAS_ALMACEN.keys())[0])
        self.var_peso.set(list(NIVELES_PESO.keys())[1])
        self.var_liquido.set(False)
        self.var_formulario.set(True)
        self.var_danado.set(False)
        self.var_caducados_previos.set(False)
        self.var_dias.set("90")
        self._actualizar_campos_dinamicos()
        self.panel_resultados.limpiar()

    def _cargar_caso_1(self) -> None:
        self.var_producto.set("Cloro Cloralex 1 litro")
        self.var_categoria.set(list(CATEGORIAS_ALMACEN.keys())[0])
        self._actualizar_campos_dinamicos()
        self.var_liquido.set(True)
        self.var_formulario.set(True)
        self.var_danado.set(False)
        self.var_caducados_previos.set(True)
        self.var_dias.set("12")
        self._evaluar()

    def _cargar_caso_2(self) -> None:
        self.var_producto.set("Aceite Vegetal 1 litro (Caja golpeada)")
        self.var_categoria.set(list(CATEGORIAS_ALMACEN.keys())[2])
        self._actualizar_campos_dinamicos()
        self.var_peso.set(list(NIVELES_PESO.keys())[0])
        self.var_formulario.set(True)
        self.var_danado.set(True)
        self.var_caducados_previos.set(False)
        self.var_dias.set("180")
        self._evaluar()

    def _cargar_caso_3(self) -> None:
        self.var_producto.set("Costal de Maíz 50 kilogramos")
        self.var_categoria.set(list(CATEGORIAS_ALMACEN.keys())[6])
        self._actualizar_campos_dinamicos()
        self.var_formulario.set(True)
        self.var_danado.set(False)
        self.var_caducados_previos.set(False)
        self.var_dias.set("120")
        self._evaluar()

import tkinter as tk
from tkinter import messagebox, ttk

from core.motor_inferencia import MotorInferencia
from ui.panel_resultados import PanelResultados
from ui.scroll_frame import FrameConScroll


CATEGORIAS_VENTA = {
    "Pan, Galletas y Botanas (Anaquel A1)": "pan_galletas_botanas",
    "Abarrotes Secos: Arroz, Frijol, Aceite (Anaquel A2)": "abarrotes_secos",
    "Papel Higiénico y Cuidado Personal (Anaquel L1)": "papel_cuidado_personal",
    "Detergentes, Cloro y Jabones (Anaquel L2)": "quimicos_limpieza",
    "Dulces y Venta Cruzada (Mostrador Principal)": "dulces_venta_cruzada",
    "Bebidas y Lácteos (Refrigerador)": "bebidas_lacteos",
}

NIVELES_ROTACION = {
    "Alta (demanda constante)": "alta",
    "Media (demanda regular)": "media",
    "Baja (demanda lenta)": "baja",
}


class TabResurtido(ttk.Frame):
    """Pestana operativa para resurtido desde almacen hacia piso de ventas"""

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
            text="Resurtido PEPS y Piso de Ventas",
            style="CardBold.TLabel",
        ).pack(anchor="w")
        ttk.Label(
            form,
            text="Determina reposición, prioridad PEPS, alertas de faltante y anaquel destino",
            style="Muted.TLabel",
        ).pack(anchor="w", pady=(2, 12))

        # Grupo 1: Identificacion
        grp_id = ttk.LabelFrame(
            form, text="1) Artículo Solicitado", style="Card.TLabelframe", padding=10
        )
        grp_id.pack(fill="x", pady=(0, 10))

        ttk.Label(grp_id, text="Nombre del producto:", style="Card.TLabel").pack(anchor="w")
        self.var_producto = tk.StringVar(value="Arroz Morelos 1 kilogramo")
        ttk.Entry(grp_id, textvariable=self.var_producto).pack(fill="x", pady=(2, 8))

        ttk.Label(grp_id, text="Sección en Piso de Ventas:", style="Card.TLabel").pack(anchor="w")
        self.var_cat_venta = tk.StringVar(value=list(CATEGORIAS_VENTA.keys())[1])
        ttk.Combobox(
            grp_id,
            textvariable=self.var_cat_venta,
            values=list(CATEGORIAS_VENTA.keys()),
            state="readonly",
        ).pack(fill="x", pady=(2, 8))

        ttk.Label(grp_id, text="Nivel de rotación del producto:", style="Card.TLabel").pack(anchor="w")
        self.var_rotacion = tk.StringVar(value=list(NIVELES_ROTACION.keys())[0])
        ttk.Combobox(
            grp_id,
            textvariable=self.var_rotacion,
            values=list(NIVELES_ROTACION.keys()),
            state="readonly",
        ).pack(fill="x", pady=(2, 4))

        # Grupo 2: Existencias y estado
        grp_inv = ttk.LabelFrame(
            form, text="2) Inventario y Condición", style="Card.TLabelframe", padding=10
        )
        grp_inv.pack(fill="x", pady=(0, 10))

        grid_nums = ttk.Frame(grp_inv, style="Card.TFrame")
        grid_nums.pack(fill="x", pady=(0, 8))
        grid_nums.columnconfigure(0, weight=1)

        self.var_stock_almacen = tk.StringVar(value="12")
        self.var_stock_piso = tk.StringVar(value="2")
        self.var_stock_minimo = tk.StringVar(value="5")
        self.var_dias_lote = tk.StringVar(value="40")

        campos = [
            ("Existencia actual en Almacén (unidades):", self.var_stock_almacen, 0, 5000),
            ("Existencia actual en Piso de Ventas:", self.var_stock_piso, 0, 1000),
            ("Existencia mínima permitida en anaquel (mínimo 1):", self.var_stock_minimo, 1, 500),
            ("Días de caducidad del lote más próximo:", self.var_dias_lote, 0, 1095),
        ]
        for fila, (etiqueta, var, vmin, vmax) in enumerate(campos):
            ttk.Label(grid_nums, text=etiqueta, style="Card.TLabel").grid(
                row=fila, column=0, sticky="w", pady=3
            )
            ttk.Spinbox(grid_nums, from_=vmin, to=vmax, textvariable=var, width=8).grid(
                row=fila, column=1, sticky="e", pady=3
            )

        self.var_espacios = tk.BooleanVar(value=True)
        ttk.Checkbutton(
            grp_inv,
            text="Se observan espacios vacíos en los frentes del anaquel",
            variable=self.var_espacios,
            style="Card.TCheckbutton",
        ).pack(anchor="w", pady=2)

        self.var_merma_piso = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            grp_inv,
            text="Se detectaron empaques rotos o caducados en exhibición",
            variable=self.var_merma_piso,
            style="Card.TCheckbutton",
        ).pack(anchor="w", pady=2)

        # Botones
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
            text="Caso 1: Arroz con existencia baja y reserva crítica",
            style="Secundario.TButton",
            command=self._cargar_caso_1,
        ).pack(fill="x", pady=2)
        ttk.Button(
            grp_ej,
            text="Caso 2: Leche en refrigerador (PEPS urgente y merma)",
            style="Secundario.TButton",
            command=self._cargar_caso_2,
        ).pack(fill="x", pady=2)
        ttk.Button(
            grp_ej,
            text="Caso 3: Faltante total en almacén (0 unidades)",
            style="Secundario.TButton",
            command=self._cargar_caso_3,
        ).pack(fill="x", pady=2)

        self.panel_resultados = PanelResultados(self)
        self.panel_resultados.grid(row=0, column=1, sticky="nsew")

    def _evaluar(self) -> None:
        nombre = self.var_producto.get().strip() or "Producto sin nombre"
        try:
            stock_alm = int(self.var_stock_almacen.get().strip())
            stock_piso = int(self.var_stock_piso.get().strip())
            stock_min = int(self.var_stock_minimo.get().strip())
            dias_lote = int(self.var_dias_lote.get().strip())
        except ValueError:
            messagebox.showwarning(
                "Datos inválidos",
                "Las cantidades de inventario y días de caducidad deben ser números enteros",
            )
            return

        if stock_alm < 0 or stock_piso < 0 or dias_lote < 0:
            messagebox.showwarning(
                "Datos inválidos",
                "Las existencias y los días de caducidad no pueden ser negativos",
            )
            return

        if stock_min < 1:
            messagebox.showwarning(
                "Dato inválido",
                "La existencia mínima permitida en anaquel debe ser al menos 1",
            )
            return

        hechos = {
            "hay_merma_en_piso": self.var_merma_piso.get(),
            "stock_almacen": stock_alm,
            "stock_piso": stock_piso,
            "stock_minimo_piso": stock_min,
            "espacios_vacios_frente": self.var_espacios.get(),
            "dias_caducidad_lote": dias_lote,
            "rotacion": NIVELES_ROTACION[self.var_rotacion.get()],
            "categoria_venta": CATEGORIAS_VENTA[self.var_cat_venta.get()],
        }

        resultado = self.motor.inferir(
            modulo="resurtido",
            hechos_iniciales=hechos,
            nombre_producto=nombre,
        )
        self.panel_resultados.mostrar_resultado(resultado)

    def _limpiar(self) -> None:
        """Restablece completamente todos los controles al estado inicial"""
        self.var_producto.set("")
        self.var_cat_venta.set(list(CATEGORIAS_VENTA.keys())[0])
        self.var_rotacion.set(list(NIVELES_ROTACION.keys())[1])
        self.var_stock_almacen.set("10")
        self.var_stock_piso.set("5")
        self.var_stock_minimo.set("5")
        self.var_dias_lote.set("60")
        self.var_espacios.set(False)
        self.var_merma_piso.set(False)
        self.panel_resultados.limpiar()

    def _cargar_caso_1(self) -> None:
        self.var_producto.set("Arroz Morelos 1 kilogramo")
        self.var_cat_venta.set(list(CATEGORIAS_VENTA.keys())[1])
        self.var_rotacion.set(list(NIVELES_ROTACION.keys())[0])
        self.var_stock_almacen.set("4")
        self.var_stock_piso.set("2")
        self.var_stock_minimo.set("5")
        self.var_dias_lote.set("45")
        self.var_espacios.set(True)
        self.var_merma_piso.set(False)
        self._evaluar()

    def _cargar_caso_2(self) -> None:
        self.var_producto.set("Leche Entera 1 litro (Lote corto)")
        self.var_cat_venta.set(list(CATEGORIAS_VENTA.keys())[5])
        self.var_rotacion.set(list(NIVELES_ROTACION.keys())[0])
        self.var_stock_almacen.set("18")
        self.var_stock_piso.set("3")
        self.var_stock_minimo.set("6")
        self.var_dias_lote.set("7")
        self.var_espacios.set(True)
        self.var_merma_piso.set(True)
        self._evaluar()

    def _cargar_caso_3(self) -> None:
        self.var_producto.set("Frijol Negro 1 kilogramo")
        self.var_cat_venta.set(list(CATEGORIAS_VENTA.keys())[1])
        self.var_rotacion.set(list(NIVELES_ROTACION.keys())[0])
        self.var_stock_almacen.set("0")
        self.var_stock_piso.set("1")
        self.var_stock_minimo.set("5")
        self.var_dias_lote.set("30")
        self.var_espacios.set(True)
        self.var_merma_piso.set(False)
        self._evaluar()
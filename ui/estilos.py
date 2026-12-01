

from tkinter import ttk

COLORES = {
    "primario": "#235B4E",
    "primario_oscuro": "#184238",
    "seleccion_suave": "#D9EAE5",
    "dorado": "#BC955C",
    "fondo": "#F3F5F4",
    "tarjeta": "#FFFFFF",
    "borde": "#D5DDD9",
    "texto": "#1F2933",
    "texto_suave": "#52606D",
    "critica_bg": "#FDE8E8",
    "critica_fg": "#9B1C1C",
    "advertencia_bg": "#FEF3C7",
    "advertencia_fg": "#92400E",
    "operativa_bg": "#DEF7EC",
    "operativa_fg": "#03543F",
    "normativa_bg": "#E1EFFE",
    "normativa_fg": "#1E429F",
}

FUENTES = {
    "titulo": ("Segoe UI", 14, "bold"),
    "subtitulo": ("Segoe UI", 10, "bold"),
    "cuerpo": ("Segoe UI", 10),
    "pequena": ("Segoe UI", 9),
    "codigo": ("Consolas", 9),
}


def configurar_estilos(root) -> ttk.Style:
    """Aplica el tema clam y personaliza widgets ttk sin bordes de foco punteados"""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except Exception:
        pass

    style.configure("TFrame", background=COLORES["fondo"])
    style.configure("Card.TFrame", background=COLORES["tarjeta"])
    style.configure(
        "TLabel",
        background=COLORES["fondo"],
        foreground=COLORES["texto"],
        font=FUENTES["cuerpo"],
    )
    style.configure(
        "Card.TLabel",
        background=COLORES["tarjeta"],
        foreground=COLORES["texto"],
        font=FUENTES["cuerpo"],
    )
    style.configure(
        "CardBold.TLabel",
        background=COLORES["tarjeta"],
        foreground=COLORES["primario"],
        font=FUENTES["subtitulo"],
    )
    style.configure(
        "Muted.TLabel",
        background=COLORES["tarjeta"],
        foreground=COLORES["texto_suave"],
        font=FUENTES["pequena"],
    )
    style.configure(
        "Card.TLabelframe",
        background=COLORES["tarjeta"],
        bordercolor=COLORES["borde"],
        relief="solid",
    )
    style.configure(
        "Card.TLabelframe.Label",
        background=COLORES["tarjeta"],
        foreground=COLORES["primario"],
        font=FUENTES["subtitulo"],
    )
    style.configure(
        "Card.TCheckbutton",
        background=COLORES["tarjeta"],
        foreground=COLORES["texto"],
        font=FUENTES["cuerpo"],
    )

    # Boton principal
    style.configure(
        "Primario.TButton",
        background=COLORES["primario"],
        foreground="#FFFFFF",
        font=("Segoe UI", 10, "bold"),
        padding=(14, 8),
        borderwidth=0,
    )
    style.map(
        "Primario.TButton",
        background=[("active", COLORES["primario_oscuro"])],
    )

    # Boton secundario
    style.configure(
        "Secundario.TButton",
        background="#E4EAE7",
        foreground=COLORES["texto"],
        font=("Segoe UI", 9),
        padding=(10, 6),
        borderwidth=0,
    )
    style.map(
        "Secundario.TButton",
        background=[("active", "#D0DBD6")],
    )

    # Pestanas con altura uniforme y sin recuadro punteado de foco
    style.layout(
        "TNotebook.Tab",
        [
            (
                "Notebook.tab",
                {
                    "sticky": "nswe",
                    "children": [
                        (
                            "Notebook.padding",
                            {
                                "side": "top",
                                "sticky": "nswe",
                                "children": [
                                    ("Notebook.label", {"side": "top", "sticky": ""})
                                ],
                            },
                        )
                    ],
                },
            )
        ],
    )
    style.configure("TNotebook", background=COLORES["fondo"], borderwidth=0)
    style.configure(
        "TNotebook.Tab",
        background="#DCE3E0",
        foreground=COLORES["texto"],
        font=("Segoe UI", 10, "bold"),
        padding=(14, 7),
        borderwidth=0,
    )
    style.map(
        "TNotebook.Tab",
        background=[("selected", COLORES["primario"])],
        foreground=[("selected", "#FFFFFF")],
        expand=[("selected", [0, 0, 0, 0])],
    )

    # Combobox limpio sin resaltado azul persistente
    style.map(
        "TCombobox",
        fieldbackground=[("readonly", "#FFFFFF")],
        selectbackground=[("readonly", "#FFFFFF")],
        selectforeground=[("readonly", COLORES["texto"])],
    )

    # Treeview con seleccion institucional suave
    style.configure(
        "Treeview",
        background="#FFFFFF",
        fieldbackground="#FFFFFF",
        foreground=COLORES["texto"],
        font=FUENTES["pequena"],
        rowheight=26,
    )
    style.map(
        "Treeview",
        background=[("selected", COLORES["seleccion_suave"])],
        foreground=[("selected", COLORES["primario_oscuro"])],
    )
    style.configure(
        "Treeview.Heading",
        background=COLORES["primario"],
        foreground="#FFFFFF",
        font=("Segoe UI", 9, "bold"),
    )

    return style
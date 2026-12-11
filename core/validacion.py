
from typing import Any, Dict, Tuple

CATEGORIAS_ALMACEN_VALIDAS = {
    "quimicos_limpieza",
    "papel_higiene",
    "enlatados_aceites",
    "granos_basicos",
    "pan_galletas_cereales",
    "bebidas",
    "bultos_pesados",
}

CATEGORIAS_VENTA_VALIDAS = {
    "pan_galletas_botanas",
    "abarrotes_secos",
    "papel_cuidado_personal",
    "quimicos_limpieza",
    "dulces_venta_cruzada",
    "bebidas_lacteos",
}

PESOS_VALIDOS = {"pesado", "medio", "ligero"}
ROTACIONES_VALIDAS = {"alta", "media", "baja"}
CAMPOS_METADATOS_OBLIGATORIOS = (
    "sistema",
    "nombre_completo",
    "version",
    "fuente_conocimiento",
)


class ErrorValidacionEntrada(ValueError):
    """Error especifico cuando los datos capturados no cumplen las reglas de negocio"""


def validar_metadatos(datos: Any) -> Dict[str, str]:
    """Valida y normaliza la estructura de metadatos de la base de conocimiento"""
    if not isinstance(datos, dict):
        raise ErrorValidacionEntrada("Los metadatos deben ser un objeto JSON")

    faltantes = [c for c in CAMPOS_METADATOS_OBLIGATORIOS if c not in datos]
    if faltantes:
        raise ErrorValidacionEntrada(
            f"Faltan campos obligatorios en metadatos: {', '.join(faltantes)}"
        )

    metadatos_limpios: Dict[str, str] = {}
    for clave, valor in datos.items():
        if not isinstance(clave, str) or not isinstance(valor, str) or not valor.strip():
            raise ErrorValidacionEntrada(
                f"El campo de metadatos '{clave}' debe ser un texto no vacío"
            )
        metadatos_limpios[clave] = valor.strip()

    return metadatos_limpios


def _parsear_entero(valor: Any, nombre_campo: str) -> int:
    if isinstance(valor, bool):
        raise ErrorValidacionEntrada(f"{nombre_campo} debe ser un número entero")
    try:
        texto = str(valor).strip()
        if texto == "":
            raise ValueError
        return int(texto)
    except (ValueError, TypeError) as exc:
        raise ErrorValidacionEntrada(
            f"{nombre_campo} debe ser un número entero válido"
        ) from exc


def validar_hechos_recepcion(
    nombre_producto: str,
    categoria: str,
    formulario_coincide: bool,
    producto_danado: bool,
    dias_caducidad: Any,
    hay_caducados_en_almacen: bool,
    es_liquido_fuerte: bool = False,
    peso_nivel: str = "medio",
) -> Tuple[str, Dict[str, Any]]:
    """Normaliza y valida los hechos del modulo de Recepcion y Almacenamiento"""
    nombre = str(nombre_producto).strip() or "Producto sin nombre"

    if categoria not in CATEGORIAS_ALMACEN_VALIDAS:
        raise ErrorValidacionEntrada(f"Categoría de almacenamiento no válida: {categoria}")

    dias = _parsear_entero(dias_caducidad, "Los días restantes para caducidad")
    if dias < 0:
        raise ErrorValidacionEntrada(
            "Los días restantes para caducidad no pueden ser negativos (use 0 si está vencido)"
        )

    hechos: Dict[str, Any] = {
        "formulario_coincide": bool(formulario_coincide),
        "producto_danado": bool(producto_danado),
        "dias_caducidad": dias,
        "hay_caducados_en_almacen": bool(hay_caducados_en_almacen),
        "categoria": categoria,
    }

    if categoria == "quimicos_limpieza":
        hechos["es_liquido_fuerte"] = bool(es_liquido_fuerte)

    if categoria in ("enlatados_aceites", "granos_basicos"):
        if peso_nivel not in PESOS_VALIDOS:
            raise ErrorValidacionEntrada(f"Nivel de peso no válido: {peso_nivel}")
        hechos["peso_nivel"] = peso_nivel

    return nombre, hechos


def validar_hechos_resurtido(
    nombre_producto: str,
    categoria_venta: str,
    rotacion: str,
    stock_almacen: Any,
    stock_piso: Any,
    stock_minimo_piso: Any,
    dias_caducidad_lote: Any,
    espacios_vacios_frente: bool,
    hay_merma_en_piso: bool,
) -> Tuple[str, Dict[str, Any]]:
    """Normaliza y valida los hechos del modulo de Resurtido PEPS y Piso de Ventas"""
    nombre = str(nombre_producto).strip() or "Producto sin nombre"

    if categoria_venta not in CATEGORIAS_VENTA_VALIDAS:
        raise ErrorValidacionEntrada(f"Sección de piso de ventas no válida: {categoria_venta}")

    if rotacion not in ROTACIONES_VALIDAS:
        raise ErrorValidacionEntrada(f"Nivel de rotación no válido: {rotacion}")

    alm = _parsear_entero(stock_almacen, "La existencia en almacén")
    piso = _parsear_entero(stock_piso, "La existencia en piso de ventas")
    minimo = _parsear_entero(stock_minimo_piso, "La existencia mínima permitida")
    dias = _parsear_entero(dias_caducidad_lote, "Los días de caducidad del lote")

    if alm < 0 or piso < 0 or dias < 0:
        raise ErrorValidacionEntrada(
            "Las existencias y los días de caducidad no pueden ser números negativos"
        )

    if minimo < 1:
        raise ErrorValidacionEntrada(
            "La existencia mínima permitida en anaquel debe ser al menos 1"
        )

    hechos: Dict[str, Any] = {
        "hay_merma_en_piso": bool(hay_merma_en_piso),
        "stock_almacen": alm,
        "stock_piso": piso,
        "stock_minimo_piso": minimo,
        "espacios_vacios_frente": bool(espacios_vacios_frente),
        "dias_caducidad_lote": dias,
        "rotacion": rotacion,
        "categoria_venta": categoria_venta,
    }

    return nombre, hechos
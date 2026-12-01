
from typing import Any, Dict, Tuple

from core.modelos import Condicion

ETIQUETAS_HECHOS: Dict[str, str] = {
    "formulario_coincide": "Coincidencia con formulario de entrega",
    "producto_danado": "Producto con daños físicos o maltrato",
    "dias_caducidad": "Días restantes para caducidad",
    "hay_caducados_en_almacen": "Productos caducados previos en anaquel",
    "categoria": "Categoría de almacenamiento",
    "es_liquido_fuerte": "Químico líquido fuerte o corrosivo",
    "peso_nivel": "Nivel de peso del paquete",
    "estado_recepcion": "Estado de recepción",
    "apto_almacenar": "Apto para ingresar al almacén",
    "prioridad_peps": "Prioridad PEPS",
    "requiere_cuarentena": "Requiere aislamiento en cuarentena",
    "ubicacion_almacen": "Ubicación asignada en almacén",
    "peps_aplicado": "Criterio PEPS aplicado",
    "normativa_verificada": "Normativa de distancias verificada",
    "hay_merma_en_piso": "Merma detectada en piso de ventas",
    "stock_almacen": "Existencia en almacén (unidades)",
    "stock_piso": "Existencia en piso de ventas (unidades)",
    "stock_minimo_piso": "Existencia mínima permitida en anaquel",
    "espacios_vacios_frente": "Espacios vacíos en frentes del anaquel",
    "dias_caducidad_lote": "Días de caducidad del lote más próximo",
    "rotacion": "Nivel de rotación",
    "categoria_venta": "Sección en piso de ventas",
    "accion_merma_piso": "Retiro de merma en exhibición",
    "estado_resurtido": "Dictamen de resurtido",
    "puede_resurtir": "Autorizado para resurtir",
    "urgencia_peps": "Urgencia PEPS por caducidad corta",
    "prioridad_frentes": "Prioridad de frentes en exhibición",
    "alerta_pedido_preventivo": "Alerta preventiva de pedido a proveedor",
    "destino_piso_ventas": "Destino asignado en piso de ventas",
    "protocolo_traslado_emitido": "Protocolo de traslado y frenteo emitido",
}

VALORES_LEGIBLES: Dict[str, str] = {
    "quimicos_limpieza": "Químicos y limpieza",
    "papel_higiene": "Papel higiénico y servilletas",
    "enlatados_aceites": "Enlatados, aceites y conservas",
    "granos_basicos": "Granos básicos y abarrotes secos",
    "pan_galletas_cereales": "Galletas, pan y cereales",
    "bebidas": "Bebidas",
    "bultos_pesados": "Bultos pesados",
    "pan_galletas_botanas": "Pan, galletas y botanas",
    "abarrotes_secos": "Abarrotes secos",
    "papel_cuidado_personal": "Papel higiénico y cuidado personal",
    "dulces_venta_cruzada": "Dulces y venta cruzada",
    "bebidas_lacteos": "Bebidas y lácteos",
    "pesado": "Pesado",
    "medio": "Medio",
    "ligero": "Ligero",
    "alta": "Alta",
    "media": "Media",
    "baja": "Baja",
    "normal": "Normal",
    "aprobado": "Aprobado",
    "pausado": "Pausado por discrepancia",
    "rechazado": "Rechazado y devuelto al proveedor",
    "revision_supervisor": "En revisión por el Supervisor",
    "faltante": "Faltante total en almacén",
    "resurtir": "Resurtido requerido",
    "resurtir_visual": "Resurtido visual complementario",
    "suficiente": "Existencia suficiente",
    "recepcion": "Recepción",
    "resurtido": "Resurtido",
}

SEVERIDADES_LEGIBLES: Dict[str, str] = {
    "critica": "CRÍTICA",
    "advertencia": "ADVERTENCIA",
    "operativa": "OPERATIVA",
    "normativa": "NORMATIVA",
}

OPERADORES_LEGIBLES: Dict[str, str] = {
    "==": "es igual a",
    "!=": "es diferente de",
    "<": "es menor que",
    "<=": "es menor o igual que",
    ">": "es mayor que",
    ">=": "es mayor o igual que",
    "in": "está dentro de",
    "not_in": "no está dentro de",
}


def formatear_valor(valor: Any) -> str:
    """Convierte booleanos y claves tecnicas en texto legible en espanol"""
    if isinstance(valor, bool):
        return "Sí" if valor else "No"
    if isinstance(valor, str):
        return VALORES_LEGIBLES.get(valor, valor)
    return str(valor)


def formatear_hecho(clave: str, valor: Any) -> Tuple[str, str]:
    """Devuelve la pareja etiqueta legible y valor legible"""
    etiqueta = ETIQUETAS_HECHOS.get(clave, clave.replace("_", " ").capitalize())
    return etiqueta, formatear_valor(valor)


def formatear_condicion(cond: Condicion) -> str:
    """Traduce una condicion formal del JSON a lenguaje natural academico"""
    etiqueta = ETIQUETAS_HECHOS.get(cond.hecho, cond.hecho.replace("_", " "))
    op = OPERADORES_LEGIBLES.get(cond.operador, cond.operador)
    if cond.valor_hecho:
        rhs = ETIQUETAS_HECHOS.get(
            cond.valor_hecho, cond.valor_hecho.replace("_", " ")
        )
    else:
        rhs = formatear_valor(cond.valor)
    return f"{etiqueta} {op} {rhs}"
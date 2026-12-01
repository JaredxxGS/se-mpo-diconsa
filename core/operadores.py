
from typing import Any, Callable, Dict

OPERADORES: Dict[str, Callable[[Any, Any], bool]] = {
    "==": lambda a, b: a == b,
    "!=": lambda a, b: a != b,
    "<": lambda a, b: a < b,
    "<=": lambda a, b: a <= b,
    ">": lambda a, b: a > b,
    ">=": lambda a, b: a >= b,
    "in": lambda a, b: a in b,
    "not_in": lambda a, b: a not in b,
}

MODULOS_VALIDOS = {"recepcion", "resurtido"}
SEVERIDADES_VALIDAS = {"critica", "advertencia", "operativa", "normativa"}
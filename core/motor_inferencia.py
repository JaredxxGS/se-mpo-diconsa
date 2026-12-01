"""
Motor de Inferencia con Encadenamiento hacia Adelante (Forward Chaining)
y Subsistema de Explicación para SE-MPO DICONSA
"""

from typing import Any, Callable, Dict, List, Set

from core.cargador_reglas import BaseConocimiento
from core.modelos import Condicion, PasoTraza, Regla, ResultadoInferencia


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

ORDEN_SEVERIDAD: Dict[str, int] = {
    "critica": 4,
    "advertencia": 3,
    "operativa": 2,
    "normativa": 1,
}


class MotorInferencia:
    """
    Evalúa hechos en memoria de trabajo frente a la Base de Conocimiento
    en ciclos iterativos hasta alcanzar saturación (punto fijo)
    """

    def __init__(self, base_conocimiento: BaseConocimiento) -> None:
        self.base_conocimiento = base_conocimiento

    def _evaluar_condicion(
        self, condicion: Condicion, memoria_trabajo: Dict[str, Any]
    ) -> bool:
        """Evalúa una condición individual contra la memoria de trabajo actual"""
        if condicion.hecho not in memoria_trabajo:
            return False

        valor_actual = memoria_trabajo[condicion.hecho]

        if condicion.valor_hecho is not None:
            if condicion.valor_hecho not in memoria_trabajo:
                return False
            valor_esperado = memoria_trabajo[condicion.valor_hecho]
        else:
            valor_esperado = condicion.valor

        funcion_op = OPERADORES.get(condicion.operador)
        if funcion_op is None:
            raise ValueError(f"Operador no soportado: {condicion.operador}")

        return bool(funcion_op(valor_actual, valor_esperado))

    def _regla_satisfecha(
        self, regla: Regla, memoria_trabajo: Dict[str, Any]
    ) -> bool:
        """Verifica conjunción lógica (AND) de todas las condiciones de la regla"""
        return all(
            self._evaluar_condicion(cond, memoria_trabajo)
            for cond in regla.condiciones
        )

    def inferir(
        self,
        modulo: str,
        hechos_iniciales: Dict[str, Any],
        nombre_producto: str = "Producto sin especificar",
        max_ciclos: int = 10,
    ) -> ResultadoInferencia:
        """
        Ejecuta el ciclo Reconocer-Actuar (encadenamiento hacia adelante):
        1. Busca reglas no disparadas cuyas condiciones se cumplan
        2. Resuelve conflictos ordenando por mayor prioridad
        3. Dispara las reglas, inserta hechos derivados y registra la explicación
        4. Repite hasta que no existan nuevas reglas activables
        """
        memoria_trabajo: Dict[str, Any] = dict(hechos_iniciales)
        reglas_modulo = self.base_conocimiento.obtener_reglas(modulo)
        reglas_disparadas: Set[str] = set()

        recomendaciones: List[Dict[str, Any]] = []
        traza: List[PasoTraza] = []
        ciclo = 0

        while ciclo < max_ciclos:
            ciclo += 1
            candidatas = [
                regla
                for regla in reglas_modulo
                if regla.id not in reglas_disparadas
                and self._regla_satisfecha(regla, memoria_trabajo)
            ]

            if not candidatas:
                ciclo -= 1
                break

            # Estrategia de resolución de conflictos: mayor prioridad primero
            candidatas.sort(key=lambda r: r.prioridad, reverse=True)

            for regla in candidatas:
                reglas_disparadas.add(regla.id)
                memoria_trabajo.update(regla.hechos_derivados)

                recomendaciones.append(
                    {
                        "id": regla.id,
                        "nombre": regla.nombre,
                        "severidad": regla.severidad,
                        "prioridad": regla.prioridad,
                        "factor_certeza": regla.factor_certeza,
                        "referencia_manual": regla.referencia_manual,
                        "recomendacion": regla.recomendacion,
                        "ciclo": ciclo,
                    }
                )

                traza.append(
                    PasoTraza(
                        ciclo=ciclo,
                        regla_id=regla.id,
                        nombre_regla=regla.nombre,
                        severidad=regla.severidad,
                        factor_certeza=regla.factor_certeza,
                        referencia_manual=regla.referencia_manual,
                        hechos_derivados=dict(regla.hechos_derivados),
                        explicacion=regla.explicacion,
                    )
                )

        # Ordenar recomendaciones finales por severidad y prioridad
        recomendaciones.sort(
            key=lambda r: (ORDEN_SEVERIDAD.get(r["severidad"], 0), r["prioridad"]),
            reverse=True,
        )

        if recomendaciones:
            principal = recomendaciones[0]
            dictamen_principal = principal["recomendacion"]
            nivel_alerta = principal["severidad"]
            certeza_global = round(
                sum(r["factor_certeza"] for r in recomendaciones) / len(recomendaciones),
                2,
            )
        else:
            dictamen_principal = (
                "No se activó ninguna regla con los hechos proporcionados."
            )
            nivel_alerta = "normativa"
            certeza_global = 0.0

        return ResultadoInferencia(
            modulo=modulo,
            producto=nombre_producto,
            dictamen_principal=dictamen_principal,
            nivel_alerta=nivel_alerta,
            certeza_global=certeza_global,
            recomendaciones=recomendaciones,
            hechos_finales=memoria_trabajo,
            traza_explicacion=traza,
            ciclos_ejecutados=ciclo,
        )
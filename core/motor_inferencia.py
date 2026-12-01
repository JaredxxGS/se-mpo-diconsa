
import logging
from typing import Any, Dict, List, Optional, Set

from core.cargador_reglas import BaseConocimiento
from core.modelos import Condicion, PasoTraza, Regla, ResultadoInferencia
from core.operadores import OPERADORES

logger = logging.getLogger(__name__)

ORDEN_SEVERIDAD: Dict[str, int] = {
    "critica": 4,
    "advertencia": 3,
    "operativa": 2,
    "normativa": 1,
}


class MotorInferencia:
    """
    Evalua hechos en memoria de trabajo frente a la Base de Conocimiento
    en ciclos iterativos con resolucion de conflictos por prioridad,
    grupos de exclusion mutua y detencion por reglas terminales
    """

    def __init__(self, base_conocimiento: BaseConocimiento) -> None:
        self.base_conocimiento = base_conocimiento

    def _evaluar_condicion(
        self, condicion: Condicion, memoria_trabajo: Dict[str, Any]
    ) -> bool:
        """Evalua una condicion individual contra la memoria de trabajo actual"""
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
        """Verifica conjuncion logica AND de todas las condiciones de la regla"""
        return all(
            self._evaluar_condicion(cond, memoria_trabajo)
            for cond in regla.condiciones
        )

    def _buscar_candidatas(
        self,
        reglas_modulo: List[Regla],
        memoria_trabajo: Dict[str, Any],
        reglas_disparadas: Set[str],
        grupos_cerrados: Set[str],
    ) -> List[Regla]:
        """Obtiene reglas elegibles excluyendo ya disparadas y grupos cerrados"""
        candidatas = [
            regla
            for regla in reglas_modulo
            if regla.id not in reglas_disparadas
            and (regla.grupo_exclusion is None or regla.grupo_exclusion not in grupos_cerrados)
            and self._regla_satisfecha(regla, memoria_trabajo)
        ]
        candidatas.sort(key=lambda r: r.prioridad, reverse=True)
        return candidatas

    @staticmethod
    def _calcular_indice_confianza(recomendaciones: List[Dict[str, Any]]) -> float:
        """
        Propagacion conjuntiva de factores de certeza en cadena (producto de factores)
        Refleja la disminucion conservadora de confianza cuando se encadenan reglas con factor menor a 1
        No representa una probabilidad bayesiana calibrada
        """
        if not recomendaciones:
            return 0.0
        acumulado = 1.0
        for rec in recomendaciones:
            acumulado *= float(rec["factor_certeza"])
        return round(acumulado, 2)

    def inferir(
        self,
        modulo: str,
        hechos_iniciales: Dict[str, Any],
        nombre_producto: str = "Producto sin especificar",
        max_ciclos: int = 10,
    ) -> ResultadoInferencia:
        """
        Ejecuta el ciclo Reconocer-Actuar con encadenamiento hacia adelante:
        1) Selecciona reglas no disparadas y fuera de grupos de exclusion cerrados
        2) Ordena candidatas por prioridad descendente
        3) Si se dispara una regla terminal, permite completar otras reglas terminales
           del mismo ciclo pero bloquea toda regla operativa o derivada posterior
        4) Al finalizar valida si quedaron reglas pendientes por limite de ciclos
        """
        memoria_trabajo: Dict[str, Any] = dict(hechos_iniciales)
        reglas_modulo = self.base_conocimiento.obtener_reglas(modulo)
        reglas_disparadas: Set[str] = set()
        grupos_cerrados: Set[str] = set()

        recomendaciones: List[Dict[str, Any]] = []
        traza: List[PasoTraza] = []
        ciclo = 0
        detenido_por_terminal: Optional[str] = None

        while ciclo < max_ciclos:
            candidatas = self._buscar_candidatas(
                reglas_modulo, memoria_trabajo, reglas_disparadas, grupos_cerrados
            )
            if not candidatas:
                break

            ciclo += 1

            for regla in candidatas:
                # Si una regla terminal ya se activo en este ciclo, solo se evaluan otras terminales
                if detenido_por_terminal is not None and not regla.terminal:
                    continue

                # Revalidar grupo de exclusion y condiciones ante cambios previos del ciclo
                if regla.grupo_exclusion is not None and regla.grupo_exclusion in grupos_cerrados:
                    continue
                if not self._regla_satisfecha(regla, memoria_trabajo):
                    continue

                reglas_disparadas.add(regla.id)
                if regla.grupo_exclusion is not None:
                    grupos_cerrados.add(regla.grupo_exclusion)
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
                        "terminal": regla.terminal,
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
                        terminal=regla.terminal,
                    )
                )

                if regla.terminal and detenido_por_terminal is None:
                    detenido_por_terminal = regla.id
                    logger.info(
                        "Flujo detenido en ciclo %d por regla terminal %s (%s)",
                        ciclo,
                        regla.id,
                        nombre_producto,
                    )

            if detenido_por_terminal is not None:
                break

        # Detectar si el ciclo termino por alcanzar max_ciclos con reglas aun elegibles
        limite_alcanzado = False
        if detenido_por_terminal is None and ciclo >= max_ciclos:
            pendientes = self._buscar_candidatas(
                reglas_modulo, memoria_trabajo, reglas_disparadas, grupos_cerrados
            )
            if pendientes:
                limite_alcanzado = True
                logger.warning(
                    "Se alcanzo el limite de %d ciclos con %d reglas pendientes",
                    max_ciclos,
                    len(pendientes),
                )

        recomendaciones.sort(
            key=lambda r: (ORDEN_SEVERIDAD.get(r["severidad"], 0), r["prioridad"]),
            reverse=True,
        )

        if recomendaciones:
            principal = recomendaciones[0]
            dictamen_principal = principal["recomendacion"]
            nivel_alerta = principal["severidad"]
            indice_confianza = self._calcular_indice_confianza(recomendaciones)
        else:
            dictamen_principal = (
                "No se activó ninguna regla con los hechos proporcionados"
            )
            nivel_alerta = "normativa"
            indice_confianza = 0.0

        return ResultadoInferencia(
            modulo=modulo,
            producto=nombre_producto,
            dictamen_principal=dictamen_principal,
            nivel_alerta=nivel_alerta,
            indice_confianza=indice_confianza,
            recomendaciones=recomendaciones,
            hechos_finales=memoria_trabajo,
            traza_explicacion=traza,
            ciclos_ejecutados=ciclo,
            limite_ciclos_alcanzado=limite_alcanzado,
            detenido_por_regla_terminal=detenido_por_terminal,
        )
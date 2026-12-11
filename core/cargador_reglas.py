
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

from core.modelos import Condicion, Regla
from core.operadores import MODULOS_VALIDOS, OPERADORES, SEVERIDADES_VALIDAS
from core.validacion import ErrorValidacionEntrada, validar_metadatos

logger = logging.getLogger(__name__)

CAMPOS_OBLIGATORIOS_REGLA = (
    "id",
    "modulo",
    "nombre",
    "prioridad",
    "severidad",
    "factor_certeza",
    "referencia_manual",
    "condiciones",
    "recomendacion",
    "explicacion",
)


class ErrorBaseConocimiento(Exception):
    """Excepcion estructurada para fallos de lectura o validacion del JSON"""


class BaseConocimiento:
    """Administra las reglas de produccion cargadas desde un directorio modular o archivo JSON"""

    def __init__(self, ruta_base: Path) -> None:
        self.ruta_base = Path(ruta_base)
        self.metadatos: Dict[str, str] = {}
        self._reglas: List[Regla] = []
        self.cargar()

    def _validar_condicion(self, raw: Any, etiqueta_regla: str, indice: int) -> Condicion:
        if not isinstance(raw, dict):
            raise ErrorBaseConocimiento(
                f"{etiqueta_regla}: la condición #{indice} debe ser un objeto JSON"
            )

        hecho = raw.get("hecho")
        operador = raw.get("operador")

        if not isinstance(hecho, str) or not hecho.strip():
            raise ErrorBaseConocimiento(
                f"{etiqueta_regla}: la condición #{indice} requiere una clave 'hecho' válida"
            )

        if operador not in OPERADORES:
            raise ErrorBaseConocimiento(
                f"{etiqueta_regla}: operador desconocido '{operador}' en condición #{indice}"
            )

        if "valor" not in raw and "valor_hecho" not in raw:
            raise ErrorBaseConocimiento(
                f"{etiqueta_regla}: la condición #{indice} debe incluir 'valor' o 'valor_hecho'"
            )

        valor_hecho = raw.get("valor_hecho")
        if valor_hecho is not None and not isinstance(valor_hecho, str):
            raise ErrorBaseConocimiento(
                f"{etiqueta_regla}: 'valor_hecho' debe ser texto en condición #{indice}"
            )

        return Condicion(
            hecho=hecho,
            operador=operador,
            valor=raw.get("valor"),
            valor_hecho=valor_hecho,
        )

    def _validar_regla(self, item: Any, indice: int, ids_vistos: Set[str]) -> Regla:
        if not isinstance(item, dict):
            raise ErrorBaseConocimiento(f"Regla #{indice}: debe ser un objeto JSON")

        regla_id = item.get("id")
        etiqueta = f"Regla #{indice}" + (f" ({regla_id})" if regla_id else "")

        faltantes = [c for c in CAMPOS_OBLIGATORIOS_REGLA if c not in item]
        if faltantes:
            raise ErrorBaseConocimiento(
                f"{etiqueta}: faltan campos obligatorios: {', '.join(faltantes)}"
            )

        if not isinstance(regla_id, str) or not regla_id.strip():
            raise ErrorBaseConocimiento(f"Regla #{indice}: 'id' debe ser un texto no vacío")
        if regla_id in ids_vistos:
            raise ErrorBaseConocimiento(f"{etiqueta}: identificador de regla duplicado")
        ids_vistos.add(regla_id)

        modulo = item["modulo"]
        if modulo not in MODULOS_VALIDOS:
            raise ErrorBaseConocimiento(
                f"{etiqueta}: módulo no válido '{modulo}' (permitidos: {', '.join(sorted(MODULOS_VALIDOS))})"
            )

        severidad = item["severidad"]
        if severidad not in SEVERIDADES_VALIDAS:
            raise ErrorBaseConocimiento(
                f"{etiqueta}: severidad no válida '{severidad}' (permitidas: {', '.join(sorted(SEVERIDADES_VALIDAS))})"
            )

        prioridad = item["prioridad"]
        if isinstance(prioridad, bool) or not isinstance(prioridad, int) or prioridad < 0:
            raise ErrorBaseConocimiento(
                f"{etiqueta}: 'prioridad' debe ser un entero mayor o igual a 0"
            )

        factor = item["factor_certeza"]
        if isinstance(factor, bool) or not isinstance(factor, (int, float)) or not (0.0 < float(factor) <= 1.0):
            raise ErrorBaseConocimiento(
                f"{etiqueta}: 'factor_certeza' debe estar entre 0 y 1 (excluyendo 0)"
            )

        conds_raw = item["condiciones"]
        if not isinstance(conds_raw, list) or len(conds_raw) == 0:
            raise ErrorBaseConocimiento(
                f"{etiqueta}: 'condiciones' debe ser una lista con al menos una condición"
            )
        condiciones = [
            self._validar_condicion(c, etiqueta, idx_c)
            for idx_c, c in enumerate(conds_raw, start=1)
        ]

        derivados = item.get("hechos_derivados", {})
        if not isinstance(derivados, dict):
            raise ErrorBaseConocimiento(
                f"{etiqueta}: 'hechos_derivados' debe ser un objeto JSON"
            )

        terminal = item.get("terminal", False)
        if not isinstance(terminal, bool):
            raise ErrorBaseConocimiento(f"{etiqueta}: 'terminal' debe ser booleano")

        grupo_exclusion = item.get("grupo_exclusion")
        if grupo_exclusion is not None and not isinstance(grupo_exclusion, str):
            raise ErrorBaseConocimiento(f"{etiqueta}: 'grupo_exclusion' debe ser texto o nulo")

        return Regla(
            id=regla_id,
            modulo=modulo,
            nombre=str(item["nombre"]),
            prioridad=prioridad,
            severidad=severidad,
            factor_certeza=float(factor),
            referencia_manual=str(item["referencia_manual"]),
            condiciones=condiciones,
            hechos_derivados=dict(derivados),
            recomendacion=str(item["recomendacion"]),
            explicacion=str(item["explicacion"]),
            terminal=terminal,
            grupo_exclusion=grupo_exclusion,
        )

    def _leer_json(self, ruta: Path) -> Any:
        try:
            with ruta.open("r", encoding="utf-8") as archivo:
                return json.load(archivo)
        except json.JSONDecodeError as exc:
            raise ErrorBaseConocimiento(
                f"JSON inválido en {ruta} (línea {exc.lineno}, columna {exc.colno}): {exc.msg}"
            ) from exc
        except OSError as exc:
            raise ErrorBaseConocimiento(f"No se pudo leer el archivo {ruta}: {exc}") from exc

    def _validar_bloque_reglas(
        self, datos: Any, origen: Path, ids_vistos: Set[str], modulo_esperado: Optional[str] = None
    ) -> List[Regla]:
        if not isinstance(datos, dict) or not isinstance(datos.get("reglas"), list):
            raise ErrorBaseConocimiento(
                f"Estructura JSON inválida en {origen}: debe contener una lista en la clave 'reglas'"
            )

        reglas: List[Regla] = []
        for idx, item in enumerate(datos["reglas"], start=1):
            regla = self._validar_regla(item, idx, ids_vistos)
            if modulo_esperado is not None and regla.modulo != modulo_esperado:
                raise ErrorBaseConocimiento(
                    f"Regla {regla.id} en {origen.name}: su módulo '{regla.modulo}' no coincide con el archivo '{modulo_esperado}'"
                )
            reglas.append(regla)
        return reglas

    def _cargar_desde_directorio(self, ruta_dir: Path) -> Tuple[Dict[str, str], List[Regla]]:
        ruta_metadatos = ruta_dir / "metadatos.json"
        if not ruta_metadatos.exists():
            raise ErrorBaseConocimiento(
                f"Archivo de metadatos inexistente: {ruta_metadatos}"
            )

        datos_metadatos = self._leer_json(ruta_metadatos)
        try:
            metadatos = validar_metadatos(datos_metadatos)
        except ErrorValidacionEntrada as exc:
            raise ErrorBaseConocimiento(f"Metadatos inválidos en {ruta_metadatos}: {exc}") from exc

        ruta_reglas = ruta_dir / "reglas"
        if not ruta_reglas.is_dir():
            raise ErrorBaseConocimiento(
                f"Directorio de reglas inexistente: {ruta_reglas}"
            )

        archivos_reglas = sorted(ruta_reglas.glob("*.json"))
        if not archivos_reglas:
            raise ErrorBaseConocimiento(
                f"No se encontraron archivos de reglas (*.json) en {ruta_reglas}"
            )

        ids_vistos: Set[str] = set()
        reglas_validadas: List[Regla] = []
        for archivo in archivos_reglas:
            datos = self._leer_json(archivo)
            reglas_validadas.extend(
                self._validar_bloque_reglas(datos, archivo, ids_vistos, modulo_esperado=archivo.stem)
            )

        return metadatos, reglas_validadas

    def _cargar_desde_archivo(self, ruta_archivo: Path) -> Tuple[Dict[str, str], List[Regla]]:
        datos = self._leer_json(ruta_archivo)
        ids_vistos: Set[str] = set()
        reglas_validadas = self._validar_bloque_reglas(datos, ruta_archivo, ids_vistos)
        metadatos_raw = datos.get("metadatos", {})
        if not isinstance(metadatos_raw, dict):
            raise ErrorBaseConocimiento(
                f"Estructura JSON inválida en {ruta_archivo}: 'metadatos' debe ser un objeto JSON"
            )
        metadatos = {str(k): str(v) for k, v in metadatos_raw.items()}
        return metadatos, reglas_validadas

    def cargar(self) -> None:
        """Lee y valida la base de conocimiento desde un directorio modular o archivo JSON"""
        if not self.ruta_base.exists():
            raise ErrorBaseConocimiento(
                f"Ruta de base de conocimiento inexistente: {self.ruta_base}"
            )

        if self.ruta_base.is_dir():
            metadatos, reglas_validadas = self._cargar_desde_directorio(self.ruta_base)
        else:
            metadatos, reglas_validadas = self._cargar_desde_archivo(self.ruta_base)

        # Actualizacion atomica: si algo fallo arriba, se conserva el estado previo
        self.metadatos = metadatos
        self._reglas = reglas_validadas
        logger.info("Base de conocimiento cargada: %d reglas desde %s", len(self._reglas), self.ruta_base)

    def obtener_reglas(self, modulo: Optional[str] = None) -> List[Regla]:
        """Devuelve todas las reglas o las filtradas por modulo operativo"""
        if modulo is None:
            return list(self._reglas)
        return [r for r in self._reglas if r.modulo == modulo]

    def resumen_estadistico(self) -> Tuple[int, Dict[str, int]]:
        """Retorna el total de reglas y su conteo por modulo"""
        conteo: Dict[str, int] = {}
        for regla in self._reglas:
            conteo[regla.modulo] = conteo.get(regla.modulo, 0) + 1
        return len(self._reglas), conteo
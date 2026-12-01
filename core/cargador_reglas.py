"""
Módulo de adquisición y carga de la Base de Conocimiento
"""

import json
from pathlib import Path
from typing import Dict, List, Tuple

from core.modelos import Condicion, Regla


class BaseConocimiento:
    """Administra las reglas de producción cargadas desde un archivo JSON externo"""

    def __init__(self, ruta_json: Path) -> None:
        self.ruta_json = Path(ruta_json)
        self.metadatos: Dict[str, str] = {}
        self._reglas: List[Regla] = []
        self.cargar()

    def cargar(self) -> None:
        """Lee y valida el archivo JSON de reglas"""
        if not self.ruta_json.exists():
            raise FileNotFoundError(
                f"No se encontró la base de conocimiento en: {self.ruta_json}"
            )

        with self.ruta_json.open("r", encoding="utf-8") as archivo:
            datos = json.load(archivo)

        self.metadatos = datos.get("metadatos", {})
        self._reglas = []

        for item in datos.get("reglas", []):
            condiciones = [
                Condicion(
                    hecho=c["hecho"],
                    operador=c["operador"],
                    valor=c.get("valor"),
                    valor_hecho=c.get("valor_hecho"),
                )
                for c in item["condiciones"]
            ]
            regla = Regla(
                id=item["id"],
                modulo=item["modulo"],
                nombre=item["nombre"],
                prioridad=int(item["prioridad"]),
                severidad=item["severidad"],
                factor_certeza=float(item["factor_certeza"]),
                referencia_manual=item["referencia_manual"],
                condiciones=condiciones,
                hechos_derivados=dict(item.get("hechos_derivados", {})),
                recomendacion=item["recomendacion"],
                explicacion=item["explicacion"],
            )
            self._reglas.append(regla)

    def obtener_reglas(self, modulo: str | None = None) -> List[Regla]:
        """Devuelve todas las reglas o las filtradas por módulo operativo"""
        if modulo is None:
            return list(self._reglas)
        return [r for r in self._reglas if r.modulo == modulo]

    def resumen_estadistico(self) -> Tuple[int, Dict[str, int]]:
        """Retorna el total de reglas y su conteo por módulo"""
        conteo: Dict[str, int] = {}
        for regla in self._reglas:
            conteo[regla.modulo] = conteo.get(regla.modulo, 0) + 1
        return len(self._reglas), conteo
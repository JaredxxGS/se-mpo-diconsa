"""
Modelos de dominio para el Sistema Experto SE-MPO DICONSA
Representa las estructuras de reglas, pasos de traza y resultados de inferencia
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class Condicion:
    """Representa una cláusula individual dentro del antecedente (SI) de una regla"""

    hecho: str
    operador: str
    valor: Any = None
    valor_hecho: Optional[str] = None


@dataclass(frozen=True)
class Regla:
    """Representa una regla de producción SI-ENTONCES en la Base de Conocimiento"""

    id: str
    modulo: str
    nombre: str
    prioridad: int
    severidad: str
    factor_certeza: float
    referencia_manual: str
    condiciones: List[Condicion]
    hechos_derivados: Dict[str, Any]
    recomendacion: str
    explicacion: str


@dataclass
class PasoTraza:
    """Registro de auditoría de una regla activada"""

    ciclo: int
    regla_id: str
    nombre_regla: str
    severidad: str
    factor_certeza: float
    referencia_manual: str
    hechos_derivados: Dict[str, Any]
    explicacion: str


@dataclass
class ResultadoInferencia:
    """Salida consolidada producida por el Motor de Inferencia"""

    modulo: str
    producto: str
    dictamen_principal: str
    nivel_alerta: str
    certeza_global: float
    recomendaciones: List[Dict[str, Any]] = field(default_factory=list)
    hechos_finales: Dict[str, Any] = field(default_factory=dict)
    traza_explicacion: List[PasoTraza] = field(default_factory=list)
    ciclos_ejecutados: int = 0
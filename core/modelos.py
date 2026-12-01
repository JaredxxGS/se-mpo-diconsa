
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional


@dataclass(frozen=True)
class Condicion:
    """Representa una clausula individual dentro del antecedente SI de una regla"""

    hecho: str
    operador: str
    valor: Any = None
    valor_hecho: Optional[str] = None


@dataclass(frozen=True)
class Regla:
    """Representa una regla de produccion SI-ENTONCES en la Base de Conocimiento"""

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
    terminal: bool = False
    grupo_exclusion: Optional[str] = None


@dataclass
class PasoTraza:
    """Registro de auditoria de una regla activada en el Modulo de Explicacion"""

    ciclo: int
    regla_id: str
    nombre_regla: str
    severidad: str
    factor_certeza: float
    referencia_manual: str
    hechos_derivados: Dict[str, Any]
    explicacion: str
    terminal: bool = False


@dataclass
class ResultadoInferencia:
    """Salida consolidada producida por el Motor de Inferencia"""

    modulo: str
    producto: str
    dictamen_principal: str
    nivel_alerta: str
    indice_confianza: float
    recomendaciones: List[Dict[str, Any]] = field(default_factory=list)
    hechos_finales: Dict[str, Any] = field(default_factory=dict)
    traza_explicacion: List[PasoTraza] = field(default_factory=list)
    ciclos_ejecutados: int = 0
    limite_ciclos_alcanzado: bool = False
    detenido_por_regla_terminal: Optional[str] = None
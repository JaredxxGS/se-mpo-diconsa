
import json
from pathlib import Path

import pytest

from core.cargador_reglas import BaseConocimiento
from core.motor_inferencia import MotorInferencia

RUTA_BASE = Path(__file__).resolve().parent.parent / "data" / "base_conocimiento.json"


@pytest.fixture
def motor() -> MotorInferencia:
    bc = BaseConocimiento(RUTA_BASE)
    return MotorInferencia(bc)


def test_lote_caducado_es_terminal_y_bloquea_almacen(motor: MotorInferencia) -> None:
    res = motor.inferir(
        modulo="recepcion",
        nombre_producto="Leche Vencida",
        hechos_iniciales={
            "formulario_coincide": True,
            "producto_danado": False,
            "dias_caducidad": 0,
            "hay_caducados_en_almacen": True,
            "categoria": "bebidas",
        },
    )

    ids = [r["id"] for r in res.recomendaciones]
    assert ids == ["R-REC-03"]
    assert res.detenido_por_regla_terminal == "R-REC-03"
    assert res.hechos_finales["apto_almacenar"] is False
    assert res.hechos_finales["estado_recepcion"] == "rechazado"
    assert res.indice_confianza == 1.0
    assert not any(rid.startswith("R-ALM-") for rid in ids)


def test_dano_fisico_es_terminal_y_bloquea_almacen(motor: MotorInferencia) -> None:
    res = motor.inferir(
        modulo="recepcion",
        nombre_producto="Aceite Vegetal Golpeado",
        hechos_iniciales={
            "formulario_coincide": True,
            "producto_danado": True,
            "dias_caducidad": 180,
            "hay_caducados_en_almacen": False,
            "categoria": "enlatados_aceites",
            "peso_nivel": "pesado",
        },
    )

    ids = [r["id"] for r in res.recomendaciones]
    assert ids == ["R-REC-02"]
    assert res.detenido_por_regla_terminal == "R-REC-02"
    assert res.hechos_finales["apto_almacenar"] is False
    assert res.indice_confianza == 1.0


def test_multiples_causas_rechazo_en_recepcion(motor: MotorInferencia) -> None:
    res = motor.inferir(
        modulo="recepcion",
        nombre_producto="Lote Danado y Caducado",
        hechos_iniciales={
            "formulario_coincide": True,
            "producto_danado": True,
            "dias_caducidad": 0,
            "hay_caducados_en_almacen": False,
            "categoria": "granos_basicos",
            "peso_nivel": "medio",
        },
    )

    ids = {r["id"] for r in res.recomendaciones}
    assert ids == {"R-REC-02", "R-REC-03"}
    assert res.detenido_por_regla_terminal in {"R-REC-02", "R-REC-03"}
    assert res.ciclos_ejecutados == 1


def test_stock_cero_es_terminal_y_bloquea_resurtido(motor: MotorInferencia) -> None:
    res = motor.inferir(
        modulo="resurtido",
        nombre_producto="Frijol Negro",
        hechos_iniciales={
            "hay_merma_en_piso": False,
            "stock_almacen": 0,
            "stock_piso": 1,
            "stock_minimo_piso": 5,
            "espacios_vacios_frente": True,
            "dias_caducidad_lote": 30,
            "rotacion": "alta",
            "categoria_venta": "abarrotes_secos",
        },
    )

    ids = [r["id"] for r in res.recomendaciones]
    assert ids == ["R-RES-02"]
    assert res.detenido_por_regla_terminal == "R-RES-02"
    assert res.hechos_finales["puede_resurtir"] is False
    assert not any(rid.startswith("R-PV-") for rid in ids)


def test_stock_cero_con_merma_emite_ambas_criticas_y_detiene(motor: MotorInferencia) -> None:
    res = motor.inferir(
        modulo="resurtido",
        nombre_producto="Leche sin Reserva",
        hechos_iniciales={
            "hay_merma_en_piso": True,
            "stock_almacen": 0,
            "stock_piso": 1,
            "stock_minimo_piso": 5,
            "espacios_vacios_frente": True,
            "dias_caducidad_lote": 5,
            "rotacion": "alta",
            "categoria_venta": "bebidas_lacteos",
        },
    )

    ids = [r["id"] for r in res.recomendaciones]
    assert ids == ["R-RES-01", "R-RES-02"]
    assert res.detenido_por_regla_terminal == "R-RES-02"


def test_encadenamiento_hechos_derivados_y_certeza_recepcion(motor: MotorInferencia) -> None:
    res = motor.inferir(
        modulo="recepcion",
        nombre_producto="Cloro Cloralex 1 litro",
        hechos_iniciales={
            "formulario_coincide": True,
            "producto_danado": False,
            "dias_caducidad": 12,
            "hay_caducados_en_almacen": True,
            "categoria": "quimicos_limpieza",
            "es_liquido_fuerte": True,
        },
    )

    ids = {r["id"] for r in res.recomendaciones}
    assert ids == {"R-REC-04", "R-REC-06", "R-ALM-01", "R-ALM-12", "R-ALM-13"}
    assert res.ciclos_ejecutados == 2
    assert res.limite_ciclos_alcanzado is False
    # Propagacion multiplicativa: 0.95 (R-REC-04) * 0.95 (R-ALM-12) = 0.9025 -> 0.90
    assert res.indice_confianza == 0.90


def test_encadenamiento_resurtido_normal_es_operativo(motor: MotorInferencia) -> None:
    res = motor.inferir(
        modulo="resurtido",
        nombre_producto="Arroz Morelos 1 kilogramo",
        hechos_iniciales={
            "hay_merma_en_piso": False,
            "stock_almacen": 12,
            "stock_piso": 2,
            "stock_minimo_piso": 5,
            "espacios_vacios_frente": True,
            "dias_caducidad_lote": 45,
            "rotacion": "alta",
            "categoria_venta": "abarrotes_secos",
        },
    )

    ids = {r["id"] for r in res.recomendaciones}
    assert ids == {"R-RES-03", "R-RES-07", "R-PV-02", "R-PV-07"}
    assert res.nivel_alerta == "operativa"
    assert res.ciclos_ejecutados == 2
    assert res.indice_confianza == 0.95


def test_detecta_limite_de_ciclos_alcanzado(motor: MotorInferencia) -> None:
    res = motor.inferir(
        modulo="recepcion",
        nombre_producto="Cloro Cloralex",
        hechos_iniciales={
            "formulario_coincide": True,
            "producto_danado": False,
            "dias_caducidad": 90,
            "hay_caducados_en_almacen": False,
            "categoria": "quimicos_limpieza",
            "es_liquido_fuerte": True,
        },
        max_ciclos=1,
    )

    assert res.ciclos_ejecutados == 1
    assert res.limite_ciclos_alcanzado is True


def test_exclusividad_mutua_impide_regla_conflictiva(tmp_path: Path) -> None:
    reglas_test = {
        "metadatos": {"sistema": "TEST"},
        "reglas": [
            {
                "id": "R-TEST-1",
                "modulo": "recepcion",
                "nombre": "Prioridad alta",
                "prioridad": 90,
                "severidad": "operativa",
                "factor_certeza": 1.0,
                "referencia_manual": "Prueba",
                "condiciones": [{"hecho": "activo", "operador": "==", "valor": True}],
                "hechos_derivados": {"estado": "primero"},
                "recomendacion": "Primera decision",
                "explicacion": "Debe ganar por prioridad",
                "terminal": False,
                "grupo_exclusion": "estado_unico",
            },
            {
                "id": "R-TEST-2",
                "modulo": "recepcion",
                "nombre": "Prioridad baja incompatible",
                "prioridad": 40,
                "severidad": "operativa",
                "factor_certeza": 1.0,
                "referencia_manual": "Prueba",
                "condiciones": [{"hecho": "activo", "operador": "==", "valor": True}],
                "hechos_derivados": {"estado": "segundo"},
                "recomendacion": "Segunda decision conflictiva",
                "explicacion": "No debe dispararse por grupo de exclusion",
                "terminal": False,
                "grupo_exclusion": "estado_unico",
            },
        ],
    }
    archivo = tmp_path / "reglas.json"
    archivo.write_text(json.dumps(reglas_test), encoding="utf-8")

    motor_local = MotorInferencia(BaseConocimiento(archivo))
    res = motor_local.inferir("recepcion", {"activo": True}, "Prueba")

    assert [r["id"] for r in res.recomendaciones] == ["R-TEST-1"]
    assert res.hechos_finales["estado"] == "primero"
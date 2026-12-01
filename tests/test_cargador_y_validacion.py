
import json
from pathlib import Path

import pytest

from core.cargador_reglas import BaseConocimiento, ErrorBaseConocimiento
from core.validacion import (
    ErrorValidacionEntrada,
    validar_hechos_recepcion,
    validar_hechos_resurtido,
)


def _regla_valida(regla_id: str = "R-01") -> dict:
    return {
        "id": regla_id,
        "modulo": "recepcion",
        "nombre": "Regla base",
        "prioridad": 50,
        "severidad": "operativa",
        "factor_certeza": 1.0,
        "referencia_manual": "Pagina 1",
        "condiciones": [{"hecho": "x", "operador": "==", "valor": 1}],
        "hechos_derivados": {},
        "recomendacion": "Accion de prueba",
        "explicacion": "Justificacion de prueba",
    }


def test_archivo_inexistente_lanza_error_especifico(tmp_path: Path) -> None:
    with pytest.raises(ErrorBaseConocimiento, match="inexistente"):
        BaseConocimiento(tmp_path / "no_existe.json")


def test_json_invalido_lanza_error_especifico(tmp_path: Path) -> None:
    archivo = tmp_path / "roto.json"
    archivo.write_text("{json invalido", encoding="utf-8")
    with pytest.raises(ErrorBaseConocimiento, match="JSON inválido"):
        BaseConocimiento(archivo)


def test_operador_desconocido_reporta_id_de_regla(tmp_path: Path) -> None:
    regla = _regla_valida("R-OP-MAL")
    regla["condiciones"][0]["operador"] = "???"
    archivo = tmp_path / "op.json"
    archivo.write_text(json.dumps({"reglas": [regla]}), encoding="utf-8")

    with pytest.raises(ErrorBaseConocimiento, match="R-OP-MAL"):
        BaseConocimiento(archivo)


def test_campo_obligatorio_faltante_reporta_id(tmp_path: Path) -> None:
    regla = _regla_valida("R-SIN-REC")
    del regla["recomendacion"]
    archivo = tmp_path / "falta.json"
    archivo.write_text(json.dumps({"reglas": [regla]}), encoding="utf-8")

    with pytest.raises(ErrorBaseConocimiento, match="R-SIN-REC"):
        BaseConocimiento(archivo)


def test_recarga_json_actualiza_reglas_en_caliente(tmp_path: Path) -> None:
    archivo = tmp_path / "dinamico.json"
    archivo.write_text(json.dumps({"reglas": [_regla_valida("R-1")]}), encoding="utf-8")

    bc = BaseConocimiento(archivo)
    assert len(bc.obtener_reglas()) == 1

    archivo.write_text(
        json.dumps({"reglas": [_regla_valida("R-1"), _regla_valida("R-2")]}),
        encoding="utf-8",
    )
    bc.cargar()
    assert len(bc.obtener_reglas()) == 2


def test_validacion_recepcion_rechaza_caducidad_negativa() -> None:
    with pytest.raises(ErrorValidacionEntrada):
        validar_hechos_recepcion(
            nombre_producto="Cloro",
            categoria="quimicos_limpieza",
            formulario_coincide=True,
            producto_danado=False,
            dias_caducidad=-5,
            hay_caducados_en_almacen=False,
        )


def test_validacion_resurtido_rechaza_negativos_y_minimo_cero() -> None:
    with pytest.raises(ErrorValidacionEntrada):
        validar_hechos_resurtido(
            nombre_producto="Arroz",
            categoria_venta="abarrotes_secos",
            rotacion="alta",
            stock_almacen=-1,
            stock_piso=2,
            stock_minimo_piso=5,
            dias_caducidad_lote=30,
            espacios_vacios_frente=False,
            hay_merma_en_piso=False,
        )

    with pytest.raises(ErrorValidacionEntrada):
        validar_hechos_resurtido(
            nombre_producto="Arroz",
            categoria_venta="abarrotes_secos",
            rotacion="alta",
            stock_almacen=10,
            stock_piso=2,
            stock_minimo_piso=0,
            dias_caducidad_lote=30,
            espacios_vacios_frente=False,
            hay_merma_en_piso=False,
        )
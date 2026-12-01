
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from core.cargador_reglas import BaseConocimiento
from core.motor_inferencia import MotorInferencia


def main() -> None:
    ruta = RAIZ / "data" / "base_conocimiento.json"
    bc = BaseConocimiento(ruta)
    motor = MotorInferencia(bc)

    total, por_modulo = bc.resumen_estadistico()
    print(f"Base cargada: {total} reglas -> {por_modulo}\n")

    # Escenario 1: Recepcion de cloro liquido con caducidad proxima y merma previa
    res1 = motor.inferir(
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
    print(
        f"=== ESCENARIO 1 ({res1.producto}) | Ciclos: {res1.ciclos_ejecutados} "
        f"| Indice de confianza: {res1.indice_confianza * 100:.0f}% ==="
    )
    for rec in res1.recomendaciones:
        print(
            f"  [Ciclo {rec['ciclo']}][{rec['id']}][{rec['severidad'].upper()}] "
            f"{rec['recomendacion']}"
        )

    # Escenario 2: Resurtido de arroz con existencia baja y reserva critica en almacen
    res2 = motor.inferir(
        modulo="resurtido",
        nombre_producto="Arroz Morelos 1 kilogramo",
        hechos_iniciales={
            "hay_merma_en_piso": False,
            "stock_almacen": 4,
            "stock_piso": 2,
            "stock_minimo_piso": 5,
            "espacios_vacios_frente": True,
            "dias_caducidad_lote": 45,
            "rotacion": "alta",
            "categoria_venta": "abarrotes_secos",
        },
    )
    print(
        f"\n=== ESCENARIO 2 ({res2.producto}) | Ciclos: {res2.ciclos_ejecutados} "
        f"| Indice de confianza: {res2.indice_confianza * 100:.0f}% ==="
    )
    for rec in res2.recomendaciones:
        print(
            f"  [Ciclo {rec['ciclo']}][{rec['id']}][{rec['severidad'].upper()}] "
            f"{rec['recomendacion']}"
        )


if __name__ == "__main__":
    main()
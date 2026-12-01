"""
Punto de entrada principal para el sistema
Inicializador de la Base de Conocimiento y del Motor de Inferencia
"""

from pathlib import Path
from tkinter import messagebox
import tkinter as tk

from core.cargador_reglas import BaseConocimiento
from core.motor_inferencia import MotorInferencia
from ui.ventana_principal import VentanaPrincipal


def main() -> None:
    ruta_reglas = Path(__file__).resolve().parent / "data" / "base_conocimiento.json"
    try:
        base_conocimiento = BaseConocimiento(ruta_reglas)
    except Exception as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Error al iniciar SE-MPO DICONSA",
            f"No se pudo cargar la Base de Conocimiento:\n{exc}",
        )
        return

    motor = MotorInferencia(base_conocimiento)
    app = VentanaPrincipal(base_conocimiento, motor)
    app.mainloop()


if __name__ == "__main__":
    main()
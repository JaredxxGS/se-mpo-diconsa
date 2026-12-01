
import logging
import sys
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

from core.cargador_reglas import BaseConocimiento
from core.motor_inferencia import MotorInferencia
from ui.ventana_principal import VentanaPrincipal


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )
    ruta_reglas = Path(__file__).resolve().parent / "data" / "base_conocimiento.json"
    try:
        base_conocimiento = BaseConocimiento(ruta_reglas)
    except Exception as exc:
        try:
            root = tk.Tk()
            root.withdraw()
            messagebox.showerror(
                "Error al iniciar SE-MPO DICONSA",
                f"No se pudo cargar la Base de Conocimiento:\n{exc}",
            )
            root.destroy()
        except tk.TclError:
            print(f"Error al cargar la Base de Conocimiento: {exc}", file=sys.stderr)
        sys.exit(1)

    motor = MotorInferencia(base_conocimiento)

    try:
        app = VentanaPrincipal(base_conocimiento, motor)
        app.mainloop()
    except tk.TclError as exc:
        print(
            "No hay un entorno grafico disponible para abrir Tkinter\n"
            f"Detalle tecnico: {exc}\n"
            "Puedes probar el motor de inferencia en consola con: python test_motor.py",
            file=sys.stderr,
        )
        sys.exit(1)


if __name__ == "__main__":
    main()
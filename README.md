# SE-MPO DICONSA

Sistema Experto basado en reglas (`SI–ENTONCES`) con encadenamiento hacia adelante (*Forward Chaining*) y módulo de explicación, desarrollado a partir del **Manual de Procedimientos Operativos DICONSA–SEGALMEX Versión 2** para automatizar la recepción de proveedores, clasificación en almacén y resurtido bajo criterio PEPS.

## Requisitos
- Python 3.8 o superior
- Tkinter (incluido en instalaciones estándar de Python en Windows y macOS; en Debian/Ubuntu instalar `python3-tk`)
- `pytest` (opcional, solo para ejecutar la suite de pruebas automatizadas)

## Estructura modular
```text
se-mpo-diconsa/
├── data/
│   └── base_conocimiento.json     # 34 reglas SI-ENTONCES trazadas al manual
├── core/
│   ├── operadores.py              # Operadores y dominios validos
│   ├── modelos.py                 # Clases de dominio del sistema experto
│   ├── validacion.py              # Normalizacion y validacion desacoplada
│   ├── cargador_reglas.py         # Carga y validacion robusta del JSON
│   └── motor_inferencia.py        # Forward chaining, exclusion mutua y corte terminal
├── ui/
│   ├── estilos.py                 # Tema institucional ttk
│   ├── scroll_frame.py            # Contenedor con desplazamiento vertical
│   ├── formato_hechos.py          # Traduccion a lenguaje natural academico
│   ├── panel_resultados.py        # Dictamen, traza de explicacion y memoria de trabajo
│   ├── tab_recepcion.py           # Modulo 1: Recepcion y Almacenamiento
│   ├── tab_resurtido.py           # Modulo 2: Resurtido PEPS y Piso de Ventas
│   ├── tab_reglas.py              # Modulo 3: Visor de la Base de Conocimiento
│   └── ventana_principal.py       # Ventana raiz
├── tests/
│   ├── test_motor_inferencia.py   # Pruebas automatizadas del motor
│   ├── test_cargador_y_validacion.py
│   └── prueba_consola.py          # Verificacion rapida sin interfaz grafica
├── main.py
├── requirements.txt
└── LICENSE
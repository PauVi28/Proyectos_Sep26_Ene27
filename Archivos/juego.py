#!/usr/bin/env python3
"""juego.py

Punto de entrada de Batalla Naval. Se abre con doble clic o con:

    python juego.py

Todo se maneja con ventanas (no hace falta la terminal):
  1) Ventana de inicio (inicio.py): nombre del jugador y modo
     (contra la CPU, crear partida en red o unirse a una).
  2) Ventana del juego (interfaz.py). Al cerrarla se vuelve al inicio.
"""

import os
import sys

# Si se abre con doble clic en Windows (pythonw) no hay terminal: sin esto, los print()
# de server.py y client.py darían error.
if sys.stdout is None:
    sys.stdout = open(os.devnull, "w")
if sys.stderr is None:
    sys.stderr = open(os.devnull, "w")

try:
    import inicio
    import interfaz
except ImportError as error:
    mensaje = ("No se pudo cargar la ventana del juego: " + str(error) + "\n\n"
               "- Windows/Mac: reinstala Python desde python.org marcando 'tcl/tk and IDLE'.\n"
               "- Linux (Debian/Ubuntu): sudo apt install python3-tk")
    print(mensaje)
    raise SystemExit(1)


def main():
    while True:
        eleccion = inicio.mostrar()
        if eleccion is None:  # cerró la ventana de inicio
            return
        interfaz.abrir_ventana(eleccion["modo"], eleccion["conexion"], eleccion["soy_anfitrion"],
                               eleccion["nombre"], eleccion["nombre_rival"])


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass

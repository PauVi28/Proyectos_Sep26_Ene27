# pantallas/marcador.py
# Marcador (victorias de Snoopy, del Barón y empates).
# Se guarda en datos/marcador.json para que no se pierda al cerrar el juego.

import json                                              # para leer y escribir archivos .json
import os                                                # para armar la ruta del archivo
from pantallas import comun

RUTA = os.path.join(comun.CARPETA, "datos", "marcador.json")   # python_juego/datos/marcador.json
datos = {"snoopy": 0, "baron": 0, "empates": 0}          # el marcador mientras se juega
CLAVES = {"X": "snoopy", "O": "baron", "EMPATE": "empates"}   # resultado -> casilla del marcador


def cargar():                                            # lee el marcador guardado
    global datos
    try:
        with open(RUTA, "r", encoding="utf-8") as archivo:
            datos = json.load(archivo)                   # el .json se convierte en diccionario
    except Exception:                                    # si no existe o está dañado, empieza en cero
        datos = {"snoopy": 0, "baron": 0, "empates": 0}


def guardar():                                           # escribe el marcador en el archivo
    with open(RUTA, "w", encoding="utf-8") as archivo:   # "w" = escribir (reemplaza lo anterior)
        json.dump(datos, archivo, indent=2)              # el diccionario se convierte en .json


def sumar(resultado):                                    # resultado: "X", "O" o "EMPATE"
    clave = CLAVES[resultado]                            # ej.: "X" -> "snoopy"
    datos[clave] = datos[clave] + 1                      # le sumamos 1
    guardar()                                            # se guarda cada vez que termina una partida

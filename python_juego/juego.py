# juego.py
# LÓGICA del Tres en Raya: el tablero, los turnos, quién ganó y guardar la partida en historial.csv.
# No dibuja nada; la pantalla de partida (pantallas/partida.py) usa estas funciones.

import os                                                # para armar la ruta del archivo
from datetime import date                                # para la fecha de hoy

CARPETA = os.path.dirname(os.path.abspath(__file__))     # carpeta de este archivo: python_juego/
RUTA_CSV = os.path.join(CARPETA, "historial.csv")        # python_juego/historial.csv

tablero = []                                             # matriz 3x3 (se llena en nuevo_juego)
jugadas = 0                                              # cuántas fichas se han puesto (de 0 a 9)


def nuevo_juego():                                       # deja el tablero vacío para empezar
    global tablero, jugadas
    tablero = [["", "", ""],                             # "" = casilla vacía
               ["", "", ""],                             # tablero[fila][columna]
               ["", "", ""]]
    jugadas = 0


def turno_actual():                                      # ¿a quién le toca?
    if jugadas % 2 == 0:                                 # jugadas pares (0, 2, 4...) -> Snoopy
        return "X"
    else:                                                # jugadas impares -> Barón
        return "O"


def poner_ficha(fila, columna):                          # pone la ficha del turno en esa casilla
    global jugadas
    if tablero[fila][columna] != "":                     # si ya tiene ficha, no se hace nada
        return "ocupada"
    tablero[fila][columna] = turno_actual()
    jugadas = jugadas + 1
    return "ok"


def gano(turno):                                         # True si 'turno' ("X" u "O") hizo 3 en raya
    for i in range(3):
        if tablero[i][0] == turno and tablero[i][1] == turno and tablero[i][2] == turno:   # fila i
            return True
        if tablero[0][i] == turno and tablero[1][i] == turno and tablero[2][i] == turno:   # columna i
            return True
    if tablero[0][0] == turno and tablero[1][1] == turno and tablero[2][2] == turno:       # diagonal \
        return True
    if tablero[0][2] == turno and tablero[1][1] == turno and tablero[2][0] == turno:       # diagonal /
        return True
    return False                                         # ninguna de las 8 líneas


def guardar_partida(nombre_x, nombre_o, resultado):      # agrega una línea al final de historial.csv
    with open(RUTA_CSV, "r", encoding="utf-8") as archivo:   # "r" = leer
        id_partida = len(archivo.readlines())            # líneas que ya hay = número de la partida nueva
    with open(RUTA_CSV, "a", encoding="utf-8") as archivo:   # "a" = agregar al final sin borrar
        archivo.write(str(id_partida) + "," + nombre_x + "," + nombre_o + "," + resultado + "," + str(date.today()) + "\n")

import os
import csv
import subprocess
from datetime import datetime

FILAS = 6
COLUMNAS = 7

DIRECTORIO_SCRIPT = os.path.dirname(os.path.abspath(__file__))
RUTA_HISTORIAL = os.path.join(DIRECTORIO_SCRIPT, "historial.csv")

def crear_tablero():
    tablero = []
    for i in range(FILAS):
        fila = []
        for j in range(COLUMNAS):
            fila.append(".")
        tablero.append(fila)
    return tablero

def guardar_resultado_csv(jugador1, jugador2, ganador, turnos_totales, ruta=RUTA_HISTORIAL):
    id_partida = 1
    existe = os.path.exists(ruta)

    if existe:
        with open(ruta, mode="r", encoding="utf-8") as f:
            lineas = [fila for fila in csv.reader(f) if fila]
            if len(lineas) > 1:
                try:
                    id_partida = int(lineas[-1][0]) + 1
                except (ValueError, IndexError):
                    id_partida = len(lineas)

    fecha_hoy = datetime.now().strftime("%Y-%m-%d")

    with open(ruta, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not existe or os.path.getsize(ruta) == 0:
            writer.writerow(["id_partida", "jugador1", "jugador2", "ganador", "turnos_totales", "fecha"])
        writer.writerow([id_partida, jugador1, jugador2, ganador, turnos_totales, fecha_hoy])

def colocar_ficha(tablero, col, jugador, ganador, empate, turnos_totales, nombre_x, nombre_o, resultado_registrado, pila_movimientos):
    if ganador != "." or empate:
        return jugador, ganador, empate, turnos_totales, resultado_registrado

    f = FILAS - 1
    while f >= 0 and tablero[f][col] != ".":
        f = f - 1

    if f < 0:
        return jugador, ganador, empate, turnos_totales, resultado_registrado

    tablero[f][col] = jugador
    pila_movimientos.append((f, col, jugador))
    turnos_totales += 1

    direcciones = [(0, 1), (1, 0), (1, 1), (1, -1)]

    for df, dc in direcciones:
        cantidad = 1

        for sentido in [1, -1]:
            i = f + df * sentido
            j = col + dc * sentido

            while (0 <= i < FILAS and 0 <= j < COLUMNAS
                   and tablero[i][j] == jugador):
                cantidad += 1
                i += df * sentido
                j += dc * sentido

        if cantidad >= 4:
            ganador = jugador
            if not resultado_registrado:
                nombre_ganador = nombre_x if ganador == "X" else (nombre_o if ganador == "O" else "Empate")
                guardar_resultado_csv(nombre_x, nombre_o, nombre_ganador, turnos_totales)
                resultado_registrado = True
            return jugador, ganador, empate, turnos_totales, resultado_registrado

    lleno = True
    for i in range(FILAS):
        for j in range(COLUMNAS):
            if tablero[i][j] == ".":
                lleno = False

    if lleno:
        empate = True
        if not resultado_registrado:
            nombre_ganador = "Empate"
            guardar_resultado_csv(nombre_x, nombre_o, nombre_ganador, turnos_totales)
            resultado_registrado = True
    else:
        jugador = "O" if jugador == "X" else "X"

    return jugador, ganador, empate, turnos_totales, resultado_registrado

def deshacer_jugada(tablero, pila_movimientos, turnos_totales, jugador_actual):
    if not pila_movimientos:
        return jugador_actual, ".", False, turnos_totales, False

    f, col, jug = pila_movimientos.pop()
    tablero[f][col] = "."
    turnos_totales -= 1

    return jug, ".", False, turnos_totales, False


NOMBRES_EJECUTABLE = ["ranking", "main", "programa", "a"]


CARPETAS_CPP = ["../cpp_datos", "cpp_datos", "../cpp_datos/build", "../cpp_datos/bin", "."]
CARPETAS_RANKING = [".", "../python_juego", "python_juego", "../cpp_datos", "cpp_datos"]

TIEMPO_MAXIMO_CPP = 10


def rutas_posibles(nombres, carpetas):
    rutas = []
    for base in [DIRECTORIO_SCRIPT, os.getcwd()]:
        for carpeta in carpetas:
            for nombre in nombres:
                rutas.append(os.path.normpath(os.path.join(base, carpeta, nombre)))
    return rutas


def primera_que_existe(rutas):
    for ruta in rutas:
        if os.path.isfile(ruta):
            return ruta
    return None


def buscar_ejecutable_cpp():
    nombres = []
    for nombre in NOMBRES_EJECUTABLE:
        nombres.append(nombre + ".exe")
        nombres.append(nombre)
    nombres.append("a.out")
    return primera_que_existe(rutas_posibles(nombres, CARPETAS_CPP))


def buscar_ranking_csv():
    return primera_que_existe(rutas_posibles(["ranking.csv"], CARPETAS_RANKING))


def ejecutar_cpp():
    ejecutable = buscar_ejecutable_cpp()
    if ejecutable is None:
        return False, "NO SE ENCONTRO EL PROGRAMA DE C++\nCOMPILALO Y PONLO EN CPP_DATOS"

    try:
        resultado = subprocess.run([ejecutable], cwd=DIRECTORIO_SCRIPT,
                                   capture_output=True, timeout=TIEMPO_MAXIMO_CPP)
    except subprocess.TimeoutExpired:
        return False, "EL PROGRAMA DE C++ TARDO DEMASIADO"
    except OSError:
        return False, "NO SE PUDO EJECUTAR EL PROGRAMA DE C++"

    if resultado.returncode != 0:
        return False, "EL PROGRAMA DE C++ TERMINO CON ERROR"
    return True, ""


def leer_ranking_csv(ruta):
    try:
        with open(ruta, mode="r", encoding="utf-8", newline="") as f:
            filas = [fila for fila in csv.reader(f)]
    except (OSError, UnicodeDecodeError):
        return [], "NO SE PUDO LEER RANKING.CSV"

    ranking = []
    for fila in filas[1:]:
        if len(fila) < 5:
            continue
        try:
            ranking.append((int(fila[0]), fila[1], int(fila[2]), int(fila[3]), float(fila[4])))
        except ValueError:
            continue

    if len(ranking) == 0:
        return [], "TODAVIA NO HAY PARTIDAS\nJUEGA UNA PARA VER EL RANKING"
    return ranking, ""


def actualizar_ranking():
    if not os.path.exists(RUTA_HISTORIAL):
        return [], "TODAVIA NO HAY PARTIDAS\nJUEGA UNA PARA VER EL RANKING"

    ok, mensaje = ejecutar_cpp()
    if not ok:
        return [], mensaje

    ruta = buscar_ranking_csv()
    if ruta is None:
        return [], "NO SE ENCONTRO RANKING.CSV"
    return leer_ranking_csv(ruta)

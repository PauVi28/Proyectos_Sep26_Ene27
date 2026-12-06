import os
import subprocess
from datetime import datetime

RUTA = os.path.dirname(os.path.abspath(__file__))
ARCHIVO_HISTORIAL = os.path.join(RUTA, "historial.csv")
CARPETA_CPP = os.path.join(RUTA, "..", "cpp_datos")

MAPA_INICIAL = [
    [3,4,0,0,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0],
    [0,1,0,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,0,1,0,1,1,1,0],
    [0,1,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,1,0,1,0,1,0],
    [0,1,0,1,1,1,1,1,0,1,1,1,1,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,1,1,0,1,0,1,0,1,0,1,0],
    [0,1,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,1,0,1,0,0,0,1,0,1,0,1,0,0,0,1,0,1,0,1,0,1,0],
    [0,1,0,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1,0,1,1,1,1,1,0,1,0,1,0,1,1,1,1,1,0,1,0,1,0],
    [0,1,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,1,0,0,0,1,0,0,0,1,0,1,0],
    [0,1,1,1,0,1,1,1,1,1,1,1,0,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,0,1,1,1,0,1,0],
    [0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0],
    [0,1,0,1,1,1,1,1,1,1,0,1,0,1,1,1,0,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1,0,1,0,1,1,1,1],
    [0,1,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,1,0,0,0],
    [1,1,0,1,0,1,0,1,1,1,1,1,1,1,0,1,0,1,0,1,0,1,1,1,1,1,1,1,0,1,1,1,1,1,0,1,0,1,0],
    [0,0,0,1,0,1,0,0,0,1,0,0,0,1,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,1,0],
    [0,1,1,1,1,1,1,1,0,1,0,1,1,1,0,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,0,1,1,1,1,1,1,1,0],
    [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,1,0],
    [1,1,1,1,1,1,0,1,1,1,1,1,0,0,1,1,0,1,1,1,0,1,0,1,0,1,1,1,1,1,1,1,0,1,0,1,0,1,0],
    [0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1,0,1,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,1,0,0,0],
    [0,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1,0,1,0,1,0,1,1,1,1,1,1,1,0,1,1,1,1,1,0,1,0,1,1],
    [0,1,0,0,0,1,0,0,0,1,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,1,0],
    [0,1,0,1,0,1,0,1,1,1,0,1,0,1,1,1,0,1,1,1,1,1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,0,1,0],
    [0,0,0,1,0,1,0,0,0,0,0,1,0,0,0,1,0,1,0,0,0,1,0,0,0,1,0,1,0,1,0,1,0,1,0,1,0,0,0],
    [0,1,1,1,1,1,1,1,1,1,1,1,1,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,0,1,1,1,0,1,0,1,1,1,0],
    [0,0,0,1,0,0,0,0,0,0,0,0,0,1,0,1,0,0,0,1,0,1,0,1,0,0,0,1,0,1,0,0,0,1,0,0,0,0,0],
    [1,0,1,1,0,1,1,1,1,1,1,1,0,1,0,1,1,1,1,1,0,1,0,1,1,1,1,1,0,1,0,1,1,1,1,1,0,1,1],
    [0,0,0,0,0,1,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,1,0],
    [0,1,0,1,1,1,1,1,1,1,0,1,0,1,1,1,1,1,0,1,1,1,1,1,1,1,0,1,0,1,1,1,1,1,0,1,0,1,0],
    [0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,1,0,0,0],
    [0,1,1,1,0,1,0,1,0,1,1,1,0,1,0,1,1,1,1,1,1,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,1,1,1],
    [0,0,0,1,0,1,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    [1,1,0,1,1,1,0,1,0,1,1,1,1,1,1,1,0,1,1,1,1,1,0,1,1,1,1,1,1,1,1,1,1,1,1,1,0,1,0],
    [0,1,0,0,0,1,0,1,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1,0,1,0,0,0,0,0,1,0,1,0],
    [0,1,1,1,0,1,0,1,1,1,0,1,1,1,0,1,0,1,0,1,1,1,1,1,1,1,0,1,0,1,0,1,1,1,1,1,0,1,1],
    [0,1,0,0,0,1,0,0,0,1,0,1,0,1,0,1,0,1,0,1,0,0,0,1,0,0,0,1,0,1,0,1,0,0,0,1,0,0,0],
    [0,1,0,1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,0,1,0,1,0,1,0,1,1,1,0],
    [0,1,0,1,0,0,0,1,0,0,0,1,0,1,0,0,0,1,0,0,0,1,0,1,0,1,0,0,0,1,0,1,0,1,0,1,0,1,0],
    [0,1,0,1,1,1,1,1,1,1,1,1,0,1,1,1,0,1,1,1,1,1,0,1,1,1,0,1,0,1,0,1,0,1,0,1,0,1,0],
    [0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,1,0,0,0,1,0,0,0,0,0,1,0,0,0,0,0,1,0,1,0,0,0],
    [0,1,0,1,0,1,0,1,0,1,0,1,1,1,0,1,0,1,0,1,0,1,0,1,1,1,1,1,1,1,1,1,1,1,0,1,1,1,0],
    [0,1,0,0,0,1,0,1,0,0,0,1,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,5],
]

FILAS = len(MAPA_INICIAL)
COLUMNAS = len(MAPA_INICIAL[0])
INICIO_J1 = (0, 0)
INICIO_J2 = (0, 1)
META = (38, 38)

MAPA_NORMAL = [
    [3,4,0,0,0,1,0,0,0,0,0,1,0,0,0],
    [1,0,1,1,1,1,0,1,1,1,0,1,0,1,0],
    [0,0,0,0,0,0,0,0,0,1,0,0,0,1,0],
    [1,1,0,1,1,1,1,1,0,1,1,1,0,1,0],
    [0,0,0,0,0,0,0,1,0,0,0,0,0,1,0],
    [0,1,1,1,1,1,0,1,1,1,1,1,0,0,0],
    [0,0,0,0,0,1,0,0,0,0,0,1,1,1,0],
    [1,1,1,1,0,1,1,1,1,1,0,0,0,0,1],
    [0,0,0,0,0,0,0,0,0,1,0,1,1,1,0],
    [0,1,1,1,1,1,1,1,0,0,0,0,0,0,5],
]

ARCHIVO_HISTORIAL_NORMAL = os.path.join(RUTA, "historial_normal.csv")

NIVELES = {
    "normal": {
        "nombre": "Normal",
        "mapa": MAPA_NORMAL,
        "filas": len(MAPA_NORMAL),
        "columnas": len(MAPA_NORMAL[0]),
        "inicio_j1": (0, 0),
        "inicio_j2": (0, 1),
        "meta": (9, 14),
        "historial": ARCHIVO_HISTORIAL_NORMAL,
    },
    "dificil": {
        "nombre": "Difícil",
        "mapa": MAPA_INICIAL,
        "filas": FILAS,
        "columnas": COLUMNAS,
        "inicio_j1": INICIO_J1,
        "inicio_j2": INICIO_J2,
        "meta": META,
        "historial": ARCHIVO_HISTORIAL, 
    },
}


SEGUNDOS_CUENTA = 3


def obtener_nivel(nivel):
    return NIVELES[nivel]


def es_transitable(fila, columna, nivel="normal"):
    datos = NIVELES[nivel]
    if fila < 0 or fila >= datos["filas"]:
        return False
    if columna < 0 or columna >= datos["columnas"]:
        return False
    if datos["mapa"][fila][columna] == 1:
        return False
    return True


def mover_jugador(posicion, movimiento, otra_posicion, nivel="normal"):
    nueva_fila = posicion[0] + movimiento[0]
    nueva_columna = posicion[1] + movimiento[1]
    nueva_posicion = (nueva_fila, nueva_columna)

    if not es_transitable(nueva_fila, nueva_columna, nivel):
        return posicion

    meta = NIVELES[nivel]["meta"]
    if nueva_posicion == otra_posicion and nueva_posicion != meta:
        return posicion

    return nueva_posicion


def comprobar_resultado(posicion_j1, posicion_j2, nivel="normal"):
    meta = NIVELES[nivel]["meta"]
    j1_llego = (posicion_j1 == meta)
    j2_llego = (posicion_j2 == meta)

    if j1_llego and j2_llego:
        return "EMPATE"
    if j1_llego:
        return "JUGADOR 1"
    if j2_llego:
        return "JUGADOR 2"
    return None


def cuenta_regresiva(tiempo_inicio, tiempo_actual):
    pasado = int(tiempo_actual - tiempo_inicio)
    faltan = SEGUNDOS_CUENTA - pasado
    if faltan < 0:
        faltan = 0
    return faltan


MAX_NOMBRE = 12


def limpiar_nombre(texto, defecto):
    for prohibido in (",", "|", "\n", "\r", "\t", '"'):
        texto = texto.replace(prohibido, "")
    texto = texto.strip()[:MAX_NOMBRE].strip()
    if texto == "":
        return defecto
    return texto


def leer_nombres(ruta):
    nombres = []
    with open(ruta, "r", encoding="utf-8") as archivo:
        lineas = archivo.readlines()[1:]   
    for linea in lineas:
        partes = linea.strip("\r\n").split(",")
        if len(partes) == 6:
            nombres.append((partes[1], partes[2]))
    return nombres


def guardar_resultado(jugador1, jugador2, resultado, tiempo, limite, nivel="normal"):
    jugador1 = limpiar_nombre(jugador1, "Jugador 1")
    jugador2 = limpiar_nombre(jugador2, "Jugador 2")
    ruta = NIVELES[nivel]["historial"]
    archivo_nuevo = (not os.path.exists(ruta)
                     or os.path.getsize(ruta) == 0)

    archivo = open(ruta, "a", encoding="utf-8")

    if archivo_nuevo:
        archivo.write("fecha,jugador1,jugador2,resultado,tiempo_segundos,limite_segundos\n")

    fecha = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    linea = fecha + "," + jugador1 + "," + jugador2 + "," + resultado + ","
    linea = linea + str(round(tiempo, 2)) + "," + str(limite) + "\n"
    archivo.write(linea)
    archivo.close()


def obtener_ranking(nivel="normal"):
    programa = os.path.join(CARPETA_CPP, "ranking.exe")
    if not os.path.exists(programa):
        programa = os.path.join(CARPETA_CPP, "ranking")
    if not os.path.exists(programa):
        return None

    ruta = NIVELES[nivel]["historial"]
    if not os.path.exists(ruta):
        return []  

    try:
        salida = subprocess.run([programa, ruta],
                                capture_output=True, text=True)
    except OSError:
        return None

    nombres = leer_nombres(ruta)

    ranking = []
    for linea in salida.stdout.splitlines():
        partes = linea.strip().split("|")
        if len(partes) == 5:
            partida = {
                "puesto": int(partes[0]),
                "id": int(partes[1]),
                "resultado": partes[2],
                "tiempo": float(partes[3]),
                "fecha": partes[4],
                "jugador1": "Jugador 1",
                "jugador2": "Jugador 2",
            }
            posicion = partida["id"] - 1
            if 0 <= posicion < len(nombres):
                partida["jugador1"] = nombres[posicion][0]
                partida["jugador2"] = nombres[posicion][1]
            ranking.append(partida)
    return ranking
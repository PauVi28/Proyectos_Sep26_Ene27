"""game_logic.py
Lógica pura del juego Batalla Naval: tableros de 10x10, colocación y
validación de barcos, validación de disparos y utilidades de red
compartidas por server.py y client.py.
Este módulo no pide datos por pantalla (excepto mostrar_tableros),
así que se puede reutilizar tal cual cuando se agregue la interfaz gráfica.
"""
import json
import random
import socket
import string

TAMANO = 10
LETRAS = string.ascii_uppercase[:TAMANO]  # A..J (filas)

AGUA = "~"
BARCO = "B"
TOCADO = "X"
FALLO = "o"
# (nombre, largo)
FLOTA = [
    ("Portaaviones", 5),
    ("Acorazado", 4),
    ("Crucero", 3),
    ("Submarino", 3),
    ("Destructor", 2),
]
# Resultados posibles de un disparo
R_AGUA = "agua"
R_TOCADO = "tocado"
R_HUNDIDO = "hundido"
R_REPETIDO = "repetido"
R_INVALIDO = "invalido"

def dentro_del_tablero(fila, col):
    return 0 <= fila < TAMANO and 0 <= col < TAMANO


def parsear_coordenada(texto):
    """Convierte 'B5' en (fila, col) = (1, 4). Devuelve None si es inválida."""
    texto = texto.strip().upper().replace(" ", "")
    if len(texto) < 2 or texto[0] not in LETRAS or not texto[1:].isdigit():
        return None
    fila = LETRAS.index(texto[0])
    col = int(texto[1:]) - 1
    if not dentro_del_tablero(fila, col):
        return None
    return fila, col


def nombre_coordenada(fila, col):
    return f"{LETRAS[fila]}{col + 1}"


class Tablero:
    """Tablero propio: guarda los barcos y recibe los disparos del rival."""
    def __init__(self):
        self.celdas = [[AGUA] * TAMANO for _ in range(TAMANO)]
        self.barcos = {}  # nombre -> set de coordenadas aún sin tocar
        self.disparos_recibidos = set()

    def _coordenadas(self, fila, col, largo, horizontal):
        if horizontal:
            return [(fila, col + i) for i in range(largo)]
        return [(fila + i, col) for i in range(largo)]

    def puede_colocar(self, fila, col, largo, horizontal):
        coords = self._coordenadas(fila, col, largo, horizontal)
        return all(
            dentro_del_tablero(f, c) and self.celdas[f][c] == AGUA
            for f, c in coords
        )

    def colocar_barco(self, nombre, fila, col, largo, horizontal):
        """Coloca un barco. Devuelve True si fue válido, False si no."""
        if nombre in self.barcos or not self.puede_colocar(fila, col, largo, horizontal):
            return False
        coords = self._coordenadas(fila, col, largo, horizontal)
        for f, c in coords:
            self.celdas[f][c] = BARCO
        self.barcos[nombre] = set(coords)
        return True

    def quitar_barco(self, nombre):
        """Quita un barco ya colocado (para deshacer). Devuelve True si existía."""
        coords = self.barcos.pop(nombre, None)
        if coords is None:
            return False
        for f, c in coords:
            self.celdas[f][c] = AGUA
        return True

    def flota_completa(self):
        """True si ya se colocaron todos los barcos de la flota."""
        return len(self.barcos) == len(FLOTA)

    def colocar_flota_aleatoria(self):
        """Reinicia el tablero y coloca toda la flota al azar."""
        self.__init__()
        for nombre, largo in FLOTA:
            while True:
                fila = random.randrange(TAMANO)
                col = random.randrange(TAMANO)
                if self.colocar_barco(nombre, fila, col, largo, random.choice([True, False])):
                    break

    def recibir_disparo(self, fila, col):
        """Procesa un disparo. Devuelve (resultado, nombre_del_barco_o_None)."""
        if not dentro_del_tablero(fila, col):
            return R_INVALIDO, None
        if (fila, col) in self.disparos_recibidos:
            return R_REPETIDO, None
        self.disparos_recibidos.add((fila, col))

        if self.celdas[fila][col] == BARCO:
            self.celdas[fila][col] = TOCADO
            for nombre, restantes in self.barcos.items():
                if (fila, col) in restantes:
                    restantes.discard((fila, col))
                    if not restantes:
                        return R_HUNDIDO, nombre
                    return R_TOCADO, nombre
        self.celdas[fila][col] = FALLO
        return R_AGUA, None

    def flota_hundida(self):
        return bool(self.barcos) and all(not r for r in self.barcos.values())

class Seguimiento:
    """Lo que sabemos del tablero rival (solo nuestros disparos)."""
    def __init__(self):
        self.celdas = [[AGUA] * TAMANO for _ in range(TAMANO)]

    def ya_disparado(self, fila, col):
        return self.celdas[fila][col] != AGUA

    def registrar(self, fila, col, resultado):
        self.celdas[fila][col] = FALLO if resultado == R_AGUA else TOCADO

class CPU:
    """IA sencilla: dispara al azar y, tras un tocado, prueba las casillas vecinas."""
    def __init__(self):
        self.disponibles = [(f, c) for f in range(TAMANO) for c in range(TAMANO)]
        random.shuffle(self.disponibles)
        self.objetivos = []

    def elegir(self):
        while self.objetivos:
            f, c = self.objetivos.pop()
            if (f, c) in self.disponibles:
                self.disponibles.remove((f, c))
                return f, c
        return self.disponibles.pop()

    def informar(self, fila, col, resultado):
        if resultado == R_TOCADO:
            for df, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                vecino = (fila + df, col + dc)
                if vecino in self.disponibles:
                    self.objetivos.append(vecino)

def mostrar_tableros(propio, seguimiento):
    """Imprime en la terminal el tablero propio y el del rival, lado a lado."""
    cabecera = "   " + " ".join(f"{i + 1:>2}" for i in range(TAMANO))
    print(f"\n{'TU FLOTA':<33}    {'TUS DISPAROS'}")
    print(f"{cabecera}    {cabecera}")
    for f in range(TAMANO):
        izq = " ".join(f"{c:>2}" for c in propio.celdas[f])
        der = " ".join(f"{c:>2}" for c in seguimiento.celdas[f])
        print(f" {LETRAS[f]} {izq}     {LETRAS[f]} {der}")
    print()
# ---------------------------------------------------------------------------
# Protocolo de red: un mensaje JSON por línea sobre un socket TCP.
# Lo usan server.py (Jugador 1) y client.py (Jugador 2).
# ---------------------------------------------------------------------------
class Conexion:
    def __init__(self, sock):
        self.sock = sock
        self._lector = sock.makefile("r", encoding="utf-8")

    def enviar(self, mensaje):
        datos = json.dumps(mensaje) + "\n"
        self.sock.sendall(datos.encode("utf-8"))

    def recibir(self):
        """Devuelve un dict, o None si el otro jugador se desconectó."""
        try:
            linea = self._lector.readline()
        except (OSError, ValueError):
            return None
        if not linea:
            return None
        return json.loads(linea)

    def cerrar(self):
        """Cierra la conexión (y despierta a quien esté esperando en recibir)."""
        try:
            self.sock.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            self._lector.close()
            self.sock.close()
        except OSError:
            pass
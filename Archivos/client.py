"""client.py

Jugador 2: se conecta al servidor del Jugador 1 mediante IP y puerto.
"""

import socket

from game_logic import Conexion

PUERTO_POR_DEFECTO = 5000

def conectar(ip, puerto=PUERTO_POR_DEFECTO, tiempo_espera=10):
    """Devuelve una Conexion, o None si no se pudo conectar."""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    sock.settimeout(tiempo_espera)
    try:
        sock.connect((ip, puerto))
    except (OSError, socket.timeout) as error:
        print(f"No se pudo conectar a {ip}:{puerto} ({error})")
        sock.close()
        return None
    sock.settimeout(None)  # modo bloqueante durante la partida
    print(f"Conectado a {ip}:{puerto}")
    return Conexion(sock)

"""server.py

Jugador 1 (anfitrión): abre un socket servidor TCP y espera al Jugador 2.
"""

import socket

from game_logic import Conexion

PUERTO_POR_DEFECTO = 5000


def obtener_ip_local():
    """IP de la red local para que el Jugador 2 sepa a dónde conectarse."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))  # no envía datos, solo elige la interfaz
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def obtener_ips_locales():
    """Todas las IP de esta computadora (una por adaptador de red), la principal primero.

    Si la PC tiene varios adaptadores (por ejemplo Wi-Fi, cable, una máquina virtual),
    el otro jugador solo puede conectarse a la IP del adaptador que comparte red con él;
    por eso se muestran todas. El servidor escucha en todos los adaptadores a la vez."""
    ips = []
    principal = obtener_ip_local()
    if principal != "127.0.0.1":
        ips.append(principal)
    try:
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if ip not in ips and not ip.startswith(("127.", "169.254.")):
                ips.append(ip)
    except OSError:
        pass
    return ips or ["127.0.0.1"]


def iniciar_servidor(puerto=PUERTO_POR_DEFECTO, host="0.0.0.0", cancelar=None):
    """Bloquea hasta que un cliente se conecta. Devuelve una Conexion.

    Si se pasa un threading.Event en 'cancelar' y se activa mientras se espera,
    devuelve None (así la ventana de inicio puede cancelar la espera)."""
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((host, puerto))
    servidor.listen(1)

    print(f"Servidor listo. Pásale al Jugador 2 una de estas IP: {', '.join(obtener_ips_locales())}  puerto: {puerto}")
    print("Esperando al Jugador 2... (Ctrl+C para cancelar)")

    try:
        if cancelar is not None:
            servidor.settimeout(0.3)
        while True:
            try:
                sock, direccion = servidor.accept()
                break
            except socket.timeout:
                if cancelar is not None and cancelar.is_set():
                    return None
    finally:
        servidor.close()
    sock.settimeout(None)

    print(f"Jugador 2 conectado desde {direccion[0]}")
    return Conexion(sock)

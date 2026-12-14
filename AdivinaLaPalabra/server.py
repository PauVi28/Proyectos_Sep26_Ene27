import json
import socket
import threading
from game_logic import PUERTO


def obtener_ip_local():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


class ServidorJuego:
    def __init__(self, on_cliente_conectado, on_mensaje, on_error, on_desconexion):
        self.on_cliente_conectado = on_cliente_conectado
        self.on_mensaje = on_mensaje
        self.on_error = on_error
        self.on_desconexion = on_desconexion

        self.server_sock = None
        self.client_sock = None
        self.esperando = False
        self.conectado = False
        self.lock_envio = threading.Lock()

    def iniciar(self):
        if self.esperando or self.conectado:
            return
        self.esperando = True
        threading.Thread(target=self._esperar_cliente, daemon=True).start()

    def _esperar_cliente(self):
        srv = None
        try:
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(("0.0.0.0", PUERTO))
            srv.listen(1)
            self.server_sock = srv

            conn, _ = srv.accept()
            if not self.esperando:
                conn.close()
                return

            conn.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            self.client_sock = conn
            self.conectado = True
            self.esperando = False

            self._cerrar_socket(srv)
            self.server_sock = None

            self.on_cliente_conectado()
            threading.Thread(target=self._escuchar, daemon=True).start()
        except OSError as err:
            if self.esperando:
                self.esperando = False
                self.on_error(f"No se pudo abrir la sala:\n{err}")
        finally:
            if srv and srv is self.server_sock and not self.conectado:
                self._cerrar_socket(srv)
                self.server_sock = None

    def enviar(self, datos):
        if not self.client_sock or not self.conectado:
            return
        try:
            with self.lock_envio:
                trama = json.dumps(datos, ensure_ascii=False) + "\n"
                self.client_sock.sendall(trama.encode("utf-8"))
        except OSError:
            self._notificar_desconexion()

    def _escuchar(self):
        buffer = ""
        canal = self.client_sock
        try:
            while self.conectado and canal:
                trozo = canal.recv(4096)
                if not trozo:
                    self._notificar_desconexion()
                    break
                buffer += trozo.decode("utf-8")
                while "\n" in buffer:
                    linea, buffer = buffer.split("\n", 1)
                    if linea.strip():
                        msg = json.loads(linea)
                        self.on_mensaje(msg)
        except OSError:
            self._notificar_desconexion()

    def _notificar_desconexion(self):
        if not self.conectado:
            return
        self.conectado = False
        self.on_desconexion()

    @staticmethod
    def _cerrar_socket(s):
        if not s:
            return
        try:
            s.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        try:
            s.close()
        except OSError:
            pass

    def cerrar(self):
        self.esperando = False
        self.conectado = False
        self._cerrar_socket(self.client_sock)
        self._cerrar_socket(self.server_sock)
        self.client_sock = None
        self.server_sock = None

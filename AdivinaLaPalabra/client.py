import json
import socket
import threading
from game_logic import PUERTO


class ClienteJuego:
    def __init__(self, on_conectado, on_mensaje, on_error, on_desconexion):
        self.on_conectado = on_conectado
        self.on_mensaje = on_mensaje
        self.on_error = on_error
        self.on_desconexion = on_desconexion

        self.sock = None
        self.intentando = False
        self.conectado = False
        self.lock_envio = threading.Lock()

    def conectar(self, ip):
        if self.intentando or self.conectado:
            return
        self.intentando = True
        threading.Thread(target=self._conectar_hilo, args=(ip,), daemon=True).start()

    def _conectar_hilo(self, ip):
        cli = None
        try:
            cli = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            cli.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
            cli.settimeout(10)
            cli.connect((ip, PUERTO))
            cli.settimeout(None)

            if not self.intentando:
                cli.close()
                return

            self.sock = cli
            self.conectado = True
            self.intentando = False

            self.on_conectado()
            threading.Thread(target=self._escuchar, daemon=True).start()
        except socket.timeout:
            if self.intentando:
                self.intentando = False
                self.on_error("No hubo respuesta. Revisa que la IP sea correcta y que la sala siga abierta.")
        except OSError as err:
            if self.intentando:
                self.intentando = False
                self.on_error(f"No se pudo entrar a {ip}:\n{err}")
        finally:
            if cli and not self.conectado:
                self._cerrar_socket(cli)

    def enviar(self, datos):
        if not self.sock or not self.conectado:
            return
        try:
            with self.lock_envio:
                trama = json.dumps(datos, ensure_ascii=False) + "\n"
                self.sock.sendall(trama.encode("utf-8"))
        except OSError:
            self._notificar_desconexion()

    def _escuchar(self):
        buffer = ""
        canal = self.sock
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
        self.intentando = False
        self.conectado = False
        self._cerrar_socket(self.sock)
        self.sock = None

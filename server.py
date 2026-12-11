"""Servidor TCP y protocolo JSON delimitado por saltos de línea."""
import json
import socket
from game_logic import PUERTO,TIMEOUT_CONEXION,TIMEOUT_JUGADA,MAX_INVALIDAS,Local,jugar,pedir_si_no,puntaje

class Conexion:
    def __init__(self,sock):
        self.sock=sock
        self.sock.setsockopt(socket.IPPROTO_TCP,socket.TCP_NODELAY,1)
        self.buf=b''
    def enviar(self,obj):
        try: self.sock.sendall((json.dumps(obj,ensure_ascii=False)+'\n').encode('utf-8'))
        except OSError as e: raise ConnectionError('Se perdió la conexión.') from e
    def recibir(self,timeout=None):
        self.sock.settimeout(timeout)
        while b'\n' not in self.buf:
            try: datos=self.sock.recv(4096)
            except socket.timeout as e: raise TimeoutError('Tiempo de espera agotado.') from e
            except OSError as e: raise ConnectionError('Se perdió la conexión.') from e
            if not datos: raise ConnectionError('La otra parte cerró la conexión.')
            self.buf+=datos
            if len(self.buf)>1048576: raise ValueError('Mensaje demasiado grande')
        linea,self.buf=self.buf.split(b'\n',1)
        try: msg=json.loads(linea.decode('utf-8'))
        except (UnicodeError,ValueError) as e: raise ValueError('JSON inválido') from e
        if not isinstance(msg,dict): raise ValueError('JSON inválido')
        return msg
    def cerrar(self):
        try: self.sock.close()
        except OSError: pass

class Remoto:
    remoto=True
    def __init__(self,conn): self.nombre='Jugador 2'; self.conn=conn
    def mostrar(self,mano,casa_visible,tu_turno):
        self.conn.enviar({'tipo':'ESTADO','estado':'TURNO_J2' if tu_turno else 'ESPERA','mano':list(mano),'puntaje':puntaje(mano),'casa_visible':casa_visible})
    def pedir_jugada(self,mano,casa_visible):
        self.mostrar(mano,casa_visible,True)
        for intento in range(MAX_INVALIDAS):
            try:
                msg=self.conn.recibir(TIMEOUT_JUGADA)
                if msg.get('tipo')=='JUGADA' and msg.get('accion') in ('HIT','STAND'): return msg['accion']
            except ValueError: pass
            self.conn.enviar({'tipo':'ERROR','motivo':'JUGADA_INVALIDA','reintentar':intento<MAX_INVALIDAS-1})
        return 'STAND'
    def fin_ronda(self,res): self.conn.enviar(dict(res,tipo='FIN_RONDA'))
    def quiere_otra(self):
        try:
            msg=self.conn.recibir(TIMEOUT_JUGADA)
            return msg.get('tipo')=='CONTROL' and msg.get('accion')=='OTRA_RONDA'
        except (TimeoutError,ConnectionError,ValueError): return False
    def cerrar(self): self.conn.cerrar()

def modo_servidor(puerto=PUERTO):
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
        srv.bind(('0.0.0.0',puerto)); srv.listen(1)
        print(f'Servidor esperando en puerto {puerto}...')
        sock,addr=srv.accept()
    print('Cliente conectado:',addr)
    j2=Remoto(Conexion(sock))
    try:
        j2.conn.enviar({'tipo':'CONEXION_OK'})
        jugar(Local('Jugador 1'),j2)
    finally: j2.cerrar()

if __name__=='__main__':
    import sys
    modo_servidor(int(sys.argv[1]) if len(sys.argv)>1 else PUERTO)

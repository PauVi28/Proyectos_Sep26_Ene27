"""Cliente de consola, compatible con el servidor de consola original."""
import socket
from game_logic import PUERTO,leer_jugada,mostrar_mano,mostrar_resultado,pedir_si_no
from server import Conexion

def modo_cliente(host='192.168.50.10',puerto=PUERTO):
    conn=Conexion(socket.create_connection((host,puerto),timeout=10))
    try:
        if conn.recibir().get('tipo')!='CONEXION_OK': raise ConnectionError('Respuesta inesperada')
        while True:
            msg=conn.recibir(); tipo=msg.get('tipo')
            if tipo=='ESTADO':
                mostrar_mano(msg['mano'],msg['puntaje'],msg['casa_visible'])
                if msg['estado']=='TURNO_J2': conn.enviar({'tipo':'JUGADA','accion':leer_jugada()})
            elif tipo=='ERROR':
                if msg.get('reintentar'): conn.enviar({'tipo':'JUGADA','accion':leer_jugada()})
            elif tipo=='FIN_RONDA':
                mostrar_resultado(msg)
                otra=pedir_si_no('¿Otra ronda? [s/n]: ')
                conn.enviar({'tipo':'CONTROL','accion':'OTRA_RONDA' if otra else 'SALIR'})
                if not otra: break
    finally: conn.cerrar()

if __name__=='__main__':
    import sys
    modo_cliente(sys.argv[1] if len(sys.argv)>1 else '192.168.50.10',int(sys.argv[2]) if len(sys.argv)>2 else PUERTO)

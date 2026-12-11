"""Entrada alternativa de compatibilidad: usar juego.py para interfaz gráfica."""
from juego import main
from server import Conexion
from game_logic import nuevo_mazo,puntaje,resolver
if __name__=='__main__': main()

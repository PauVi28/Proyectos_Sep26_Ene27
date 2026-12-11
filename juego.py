#!/usr/bin/env python3
"""Blackjack 21 por red - Eduardo Tituaña, Gabriel Díaz, Stalyn Ojeda.
Uso:
  python juego.py gui-servidor [puerto]
  python juego.py gui-cliente <ip-servidor> [puerto]
  python juego.py servidor [puerto]  (consola)
  python juego.py cliente <ip-servidor> [puerto]  (consola)
"""
import sys
import tkinter as tk
from game_logic import PUERTO,Local,jugar
from server import modo_servidor
from client import modo_cliente
from interfaz_tk import ejecutar_servidor_gui,ejecutar_cliente_gui

def main():
    args=sys.argv[1:]
    if not args:
        print(__doc__)
        print('1) Servidor gráfico\n2) Cliente gráfico\n3) Servidor consola\n4) Cliente consola')
        op=input('Elige [1/2/3/4]: ').strip()
        args={'1':['gui-servidor'],'2':['gui-cliente','192.168.50.10'],
              '3':['servidor'],'4':['cliente','192.168.50.10']}.get(op,[])
    if not args: return
    modo=args[0]
    if modo in ('gui-servidor','gui-cliente'):
        root=tk.Tk()
        if modo=='gui-servidor': ejecutar_servidor_gui(root,int(args[1]) if len(args)>1 else PUERTO)
        else: ejecutar_cliente_gui(root,args[1] if len(args)>1 else '192.168.50.10',int(args[2]) if len(args)>2 else PUERTO)
        root.mainloop()
    elif modo=='servidor': modo_servidor(int(args[1]) if len(args)>1 else PUERTO)
    elif modo=='cliente': modo_cliente(args[1] if len(args)>1 else '192.168.50.10',int(args[2]) if len(args)>2 else PUERTO)
    elif modo=='local': jugar(Local('Jugador 1'),Local('Jugador 2'))
    else: print(__doc__)

if __name__=='__main__': main()

# juego.py
# Programa principal de Conecta 4. Se ejecuta con: python juego.py

import tkinter as tk

import interfaz   # aqui estan las pantallas (menu, registro, tablero...)

ventana = tk.Tk()             # creamos la ventana
interfaz.iniciar(ventana)     # dibuja el menu principal
ventana.mainloop()            # mantiene la ventana abierta
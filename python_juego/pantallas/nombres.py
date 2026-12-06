# pantallas/nombres.py
# PANTALLA 2: cada jugador escribe su nombre (Snoopy = X, Barón Rojo = O).

import tkinter as tk                                     # para las casillas de texto
from tkinter import messagebox                           # para las ventanitas de aviso
from pantallas import comun

CASILLA_SNOOPY = (153, 472, 316, 511)                    # casilla blanca dibujada: (x1, y1, x2, y2)
CASILLA_BARON = (711, 472, 876, 512)
BOTONES = {"volar": (422, 578, 608, 620)}                # botón ¡A VOLAR!
MAX_LETRAS = 14                                          # máximo de letras por nombre


def crear_casilla(lienzo, zona):                         # pone una casilla de texto encima de la dibujada
    x1, y1, x2, y2 = zona
    casilla = tk.Entry(lienzo, bd=0, justify="center", bg="white", fg=comun.CAFE_OSCURO,
                       font=("Georgia", -20, "bold"))    # sin borde, blanca y con letra café
    lienzo.create_window((x1 + x2) / 2, (y1 + y2) / 2, window=casilla,   # la metemos al centro de la casilla
                         width=x2 - x1 - 12, height=y2 - y1 - 8)
    return casilla


def crear(ventana, ir_a):
    lienzo = comun.crear_pantalla(ventana, "pantalla_nombres.png")   # pantalla con su fondo
    casilla_x = crear_casilla(lienzo, CASILLA_SNOOPY)
    casilla_o = crear_casilla(lienzo, CASILLA_BARON)

    def comenzar():                                      # revisa los nombres y empieza la partida
        nombre_x = casilla_x.get().strip()               # get() lee lo escrito, strip() quita espacios de los lados
        nombre_o = casilla_o.get().strip()

        if nombre_x == "" or nombre_o == "":
            messagebox.showwarning("Faltan nombres", "Escriban el nombre de los dos jugadores.")
        elif "," in nombre_x or "," in nombre_o:         # la coma separa las columnas de historial.csv
            messagebox.showwarning("Nombre no válido", "Los nombres no pueden llevar comas.")
        elif len(nombre_x) > MAX_LETRAS or len(nombre_o) > MAX_LETRAS:
            messagebox.showwarning("Nombre muy largo", "Máximo " + str(MAX_LETRAS) + " letras por nombre.")
        elif nombre_x == nombre_o:
            messagebox.showwarning("Nombres iguales", "Los dos jugadores deben tener nombres distintos.")
        else:                                            # todo bien: guardamos los nombres y a jugar
            comun.jugadores["X"] = nombre_x
            comun.jugadores["O"] = nombre_o
            ir_a("partida")

    def al_clic(evento):                                 # clic en ¡A VOLAR!
        if comun.zona_tocada(BOTONES, evento.x, evento.y) == "volar":
            comenzar()

    lienzo.bind("<Button-1>", al_clic)
    comun.poner_manito(lienzo, BOTONES)
    casilla_x.bind("<Return>", lambda evento: casilla_o.focus_set())   # Enter en Snoopy -> pasa al Barón
    casilla_o.bind("<Return>", lambda evento: comenzar())             # Enter en el Barón -> empieza
    lienzo.al_mostrar = casilla_x.focus_set              # al abrir, el cursor empieza en la casilla de Snoopy
    return lienzo

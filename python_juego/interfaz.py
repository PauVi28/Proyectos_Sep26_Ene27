# interfaz.py
# PROGRAMA PRINCIPAL del juego: este es el archivo que se ejecuta para jugar.
# Crea la ventana, crea las 4 pantallas y cambia de una a otra.

import tkinter as tk                                     # librería para hacer ventanas

from pantallas import comun, sonidos                     # tamaño, colores y sonido
from pantallas import inicio, nombres, partida, ranking  # las 4 pantallas


# ========== 1. LA VENTANA ==========
ventana = tk.Tk()                                        # crea la ventana
ventana.title("Snoopy vs. Barón Rojo")                   # título de arriba de la ventana
ventana.resizable(False, False)                          # no se puede agrandar (todo está medido para 1024 x 650)

ancho_pantalla = ventana.winfo_screenwidth()             # ancho del monitor
x = (ancho_pantalla - comun.ANCHO) // 2                  # lo que sobra, dividido en 2 = ventana centrada
if x < 0:                                                # si el monitor es más angosto que el juego...
    x = 0                                                # ...la pegamos a la izquierda

medidas = str(comun.ANCHO) + "x" + str(comun.ALTO)       # "1024x650" (ancho x alto)
posicion = "+" + str(x) + "+0"                           # "+448+0" (distancia a la izquierda y arriba)
ventana.geometry(medidas + posicion)                     # le da a la ventana su tamaño y su lugar


# ========== 2. LA MÚSICA DE CADA PANTALLA ==========
MUSICA = {"inicio": "musica_menu.ogg",                   # diccionario: pantalla -> canción
          "nombres": "musica_menu.ogg",
          "ranking": "musica_menu.ogg",
          "partida": "musica_partida.ogg"}


# ========== 3. CAMBIAR DE PANTALLA ==========
pantallas = {}                                           # aquí se guardan las 4 pantallas (se llena en la parte 4)


def ir_a(nombre):
    """Muestra la pantalla 'nombre' ("inicio", "nombres", "partida" o "ranking")."""
    for pantalla in pantallas.values():                  # recorre las 4 pantallas...
        pantalla.pack_forget()                           # ...y las esconde

    pantalla_nueva = pantallas[nombre]                   # busca la pantalla que pidieron
    pantalla_nueva.pack()                                # la muestra
    sonidos.cambiar_musica(MUSICA[nombre])               # pone su música
    pantalla_nueva.al_mostrar()                          # la pantalla se prepara (ej.: la partida limpia el tablero)


# ========== 4. CREAR LAS 4 PANTALLAS ==========
# Cada pantalla recibe la ventana y la función ir_a, para que sus botones puedan cambiar de pantalla
pantallas["inicio"] = inicio.crear(ventana, ir_a)        # pantalla 1: menú principal
pantallas["nombres"] = nombres.crear(ventana, ir_a)      # pantalla 2: escribir los nombres
pantallas["partida"] = partida.crear(ventana, ir_a)      # pantalla 3: el tablero
pantallas["ranking"] = ranking.crear(ventana, ir_a)      # pantalla 4: el ranking (C++)


# ========== 5. EMPEZAR EL JUEGO ==========
ir_a("inicio")                                           # el juego empieza en el menú principal
ventana.mainloop()                                       # deja la ventana abierta esperando clics

# pantallas/ranking.py
# PANTALLA 4: ranking de jugadores.
# Python NO calcula el ranking: ejecuta el programa de C++ (ya compilado), que lee historial.csv,
# suma los puntos, los ordena y los imprime. Aquí solo leemos lo que imprimió y lo escribimos en la tabla.

import os                                                # para armar la ruta del programa
import subprocess                                        # para ejecutar el programa de C++
from tkinter import messagebox                           # ventanita de error
from pantallas import comun

PROYECTO = os.path.dirname(comun.CARPETA)                # carpeta ProyectoJuego/
PROGRAMA_CPP = os.path.join(PROYECTO, "cpp_datos", "build", "ranking.exe")   # el C++ ya compilado
BOTONES = {"volver": (432, 560, 592, 612)}               # botón VOLVER: (x1, y1, x2, y2)


def leer_ranking():                                      # ejecuta el C++ y devuelve [(nombre, puntos), ...]
    try:
        salida = subprocess.run([PROGRAMA_CPP], cwd=os.path.dirname(PROGRAMA_CPP),   # cwd = se ejecuta desde build/
                                capture_output=True, text=True, encoding="utf-8",    # guardamos lo que imprime
                                errors="replace", timeout=5, check=True)
    except Exception:                                    # no está compilado, tardó mucho o falló
        messagebox.showerror("Error en el ranking", "No se pudo ejecutar el programa de C++.\n"
                             "Compílalo primero en cpp_datos/build (mira el README).")
        return []

    jugadores = []
    for linea in salida.stdout.splitlines():             # cada línea se ve así: "1. Tevo - 26 puntos"
        if linea.startswith("---"):                      # aquí empiezan las partidas recientes: ya no sirve
            break
        if ". " in linea and " - " in linea:
            sin_puesto = linea.split(". ", 1)[1]         # "Tevo - 26 puntos"
            nombre, puntos = sin_puesto.rsplit(" - ", 1) # "Tevo" y "26 puntos"
            jugadores.append((nombre, puntos.split()[0]))   # ("Tevo", "26")
    return jugadores


def crear(ventana, ir_a):
    lienzo = comun.crear_pantalla(ventana, "pantalla_inicio.png")    # de fondo, el menú principal...
    velo = comun.cargar_imagen("velo_resultado.png", comun.ANCHO, comun.ALTO)
    lienzo.create_image(0, 0, image=velo, anchor="nw")   # ...oscurecido con el velo...
    tabla = comun.cargar_imagen("pantalla_ranking.png", comun.ANCHO, comun.ALTO)
    lienzo.create_image(comun.ANCHO / 2, comun.ALTO / 2, image=tabla)   # ...y encima la tabla del ranking

    def al_mostrar():                                    # cada vez que se abre: pide el ranking y escribe las filas
        lienzo.delete("filas")                           # borramos las filas de la vez anterior
        primeros = leer_ranking()[:8]                    # en la tabla solo caben 8
        for i in range(len(primeros)):
            nombre, puntos = primeros[i]
            y = 225 + 40 * i                             # la primera fila va en y = 225 y cada una baja 40 px
            letra = comun.ajustar_letra(nombre, "Georgia", 20, 372)
            lienzo.create_text(308, y, text=nombre, font=letra, fill=comun.CAFE_OSCURO, anchor="w", tags="filas")
            lienzo.create_text(780, y, text=puntos, font=("Georgia", -20, "bold"), fill=comun.CAFE_OSCURO, tags="filas")

    def al_clic(evento):                                 # clic en VOLVER -> menú principal
        if comun.zona_tocada(BOTONES, evento.x, evento.y) == "volver":
            ir_a("inicio")

    lienzo.bind("<Button-1>", al_clic)
    comun.poner_manito(lienzo, BOTONES)
    lienzo.al_mostrar = al_mostrar
    return lienzo

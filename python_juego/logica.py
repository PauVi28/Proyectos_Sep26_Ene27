# logica.py
# VERSIÓN DE CONSOLA del Tres en Raya: se juega escribiendo números, sin ventanas.
# Usa la MISMA lógica que la interfaz gráfica (las funciones de juego.py); aquí solo se pregunta y se muestra.

import juego                                             # tablero, turnos, quién ganó y guardar

nombres = {"X": input("Nombre del jugador X: "),         # X = Snoopy
           "O": input("Nombre del jugador O: ")}         # O = Barón Rojo
juego.nuevo_juego()                                      # tablero vacío
ganador = "EMPATE"                                       # si nadie hace 3 en raya, queda en empate

while juego.jugadas < 9:                                 # como máximo se ponen 9 fichas
    turno = juego.turno_actual()                         # "X" u "O"
    for linea in juego.tablero:                          # muestra el tablero, una fila por línea
        print(linea)
    print("Turno de", nombres[turno])

    try:                                                 # intenta convertir lo escrito a número
        fila = int(input("Fila (escribe el número 0, 1 o 2): "))
        columna = int(input("Columna (escribe el número 0, 1 o 2): "))
    except ValueError:                                   # si escribió letras o "dos", no se cae
        print("Escribe solo el número 0, 1 o 2")
        continue                                         # vuelve a pedir la jugada

    if fila < 0 or fila > 2 or columna < 0 or columna > 2:
        print("Esa casilla no existe")
    elif juego.poner_ficha(fila, columna) == "ocupada":  # si está libre, poner_ficha ya puso la ficha
        print("Casilla ocupada")
    elif juego.gano(turno):                              # ¿hizo 3 en raya con esa ficha?
        ganador = turno
        break                                            # se acaba la partida

for linea in juego.tablero:                              # tablero final
    print(linea)
if ganador == "EMPATE":
    print("¡Empate!")
else:
    print("Ganó", nombres[ganador])

juego.guardar_partida(nombres["X"], nombres["O"], ganador)   # agrega la partida a historial.csv
print("Partida guardada en historial.csv")

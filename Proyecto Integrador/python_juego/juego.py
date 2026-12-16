import sys
import pygame

from logica import FILAS, crear_tablero, colocar_ficha, deshacer_jugada, actualizar_ranking
import interfaz

FPS = 60
VELOCIDAD_CAIDA = 8
MAX_NOMBRE = 12
LETRAS_PERMITIDAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789 "


def partida_nueva():
    tablero = crear_tablero()
    jugador = "X"
    ganador = "."
    empate = False
    turnos_totales = 0
    resultado_registrado = False
    pila_movimientos = []
    return tablero, jugador, ganador, empate, turnos_totales, resultado_registrado, pila_movimientos


def fila_libre(tablero, columna):
    fila = FILAS - 1
    while fila >= 0 and tablero[fila][columna] != ".":
        fila = fila - 1
    return fila


def texto_del_titulo(jugador, ganador, empate, nombre1, nombre2):
    if ganador == "X":
        return "GANA " + nombre1 + "!", interfaz.DORADO
    if ganador == "O":
        return "GANA " + nombre2 + "!", interfaz.DORADO
    if empate:
        return "EMPATE!", interfaz.DORADO
    if jugador == "X":
        return "TURNO DE " + nombre1, interfaz.BLANCO
    return "TURNO DE " + nombre2, interfaz.BLANCO


def main():
    pygame.init()
    ventana, lienzo = interfaz.crear_ventana()
    recursos = interfaz.cargar_recursos()
    reloj = pygame.time.Clock()

    estado = "tutorial"

    jugador_eligiendo = 1
    nombre_escrito = ""
    color_elegido = 0
    color_bloqueado = -1
    nombre1 = "JUGADOR 1"
    color1 = 0
    nombre2 = "JUGADOR 2"
    color2 = 1


    tablero, jugador, ganador, empate, turnos_totales, resultado_registrado, pila_movimientos = partida_nueva()


    mostrar_ranking = False
    ranking = []
    mensaje_ranking = ""


    cayendo = False
    ficha_x = 0
    ficha_y = 0
    ficha_y_final = 0
    ficha_columna = 0
    ficha_jugador = "X"

    while True:
        reloj.tick(FPS)
        
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            hizo_clic = evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1
            apreto_enter = evento.type == pygame.KEYDOWN and evento.key in (pygame.K_RETURN, pygame.K_KP_ENTER)
            apreto_escape = evento.type == pygame.KEYDOWN and evento.key == pygame.K_ESCAPE
            if hizo_clic:
                x = evento.pos[0] // interfaz.ESCALA
                y = evento.pos[1] // interfaz.ESCALA

            if mostrar_ranking:
                if apreto_enter or apreto_escape or (hizo_clic and interfaz.dentro(x, y, interfaz.PLAY_RANKING)):
                    mostrar_ranking = False

            elif estado == "tutorial":
                if apreto_enter or (hizo_clic and interfaz.dentro(x, y, interfaz.PLAY_TUTORIAL)):
                    estado = "seleccion"

            elif estado == "seleccion":
                confirmar = apreto_enter

                if hizo_clic:
                    indice = interfaz.color_en(x, y)
                    if indice != -1 and indice != color_bloqueado:
                        color_elegido = indice
                    if interfaz.dentro(x, y, interfaz.PLAY_SELECCION):
                        confirmar = True

                if evento.type == pygame.KEYDOWN and not apreto_enter:
                    if evento.key == pygame.K_BACKSPACE:
                        nombre_escrito = nombre_escrito[:-1]
                    else:
                        letra = evento.unicode.upper()
                        if len(letra) == 1 and letra in LETRAS_PERMITIDAS and len(nombre_escrito) < MAX_NOMBRE:
                            nombre_escrito = nombre_escrito + letra

                if confirmar:
                    nombre = nombre_escrito.strip()
                    if jugador_eligiendo == 1:
                        if nombre == "":
                            nombre = "JUGADOR 1"
                        nombre1 = nombre
                        color1 = color_elegido
                        jugador_eligiendo = 2
                        nombre_escrito = ""
                        color_bloqueado = color1
                        if color1 == 0:
                            color_elegido = 1
                        else:
                            color_elegido = 0
                    else:
                        if nombre == "":
                            nombre = "JUGADOR 2"
                        if nombre == nombre1:
                            nombre = nombre[:MAX_NOMBRE - 2] + " 2"
                        nombre2 = nombre
                        color2 = color_elegido
                        tablero, jugador, ganador, empate, turnos_totales, resultado_registrado, pila_movimientos = partida_nueva()
                        estado = "juego"

            elif estado == "juego" and hizo_clic:
                terminada = ganador != "." or empate

                if interfaz.dentro(x, y, interfaz.BOTON_RANKING):
                    if not cayendo:
                        ranking, mensaje_ranking = actualizar_ranking()
                        mostrar_ranking = True

                elif interfaz.dentro(x, y, interfaz.BOTON_REINICIAR):
                    tablero, jugador, ganador, empate, turnos_totales, resultado_registrado, pila_movimientos = partida_nueva()
                    cayendo = False

                elif interfaz.dentro(x, y, interfaz.BOTON_DESHACER):
                    if not cayendo and not terminada and len(pila_movimientos) > 0:
                        jugador, ganador, empate, turnos_totales, resultado_registrado = deshacer_jugada(
                            tablero, pila_movimientos, turnos_totales, jugador)

                elif not cayendo and not terminada:
                    columna = interfaz.columna_en(x, y)
                    if columna != -1:
                        fila = fila_libre(tablero, columna)
                        if fila != -1:
                            cayendo = True
                            ficha_columna = columna
                            ficha_x, ficha_y_final = interfaz.pos_ficha(columna, fila)
                            ficha_y = interfaz.TABLERO_Y - interfaz.FICHA
                            ficha_jugador = jugador


        if cayendo:
            ficha_y = ficha_y + VELOCIDAD_CAIDA
            if ficha_y >= ficha_y_final:

                cayendo = False
                ya_estaba_registrado = resultado_registrado
                jugador, ganador, empate, turnos_totales, resultado_registrado = colocar_ficha(
                    tablero, ficha_columna, jugador, ganador, empate, turnos_totales,
                    nombre1, nombre2, resultado_registrado, pila_movimientos)
                if resultado_registrado and not ya_estaba_registrado:

                    ranking, mensaje_ranking = actualizar_ranking()


        interfaz.dibujar_fondo(lienzo, recursos)
        interfaz.dibujar_fichas(lienzo, recursos, tablero, color1, color2)

        if cayendo:
            if ficha_jugador == "X":
                interfaz.dibujar_ficha_cayendo(lienzo, recursos, color1, ficha_x, ficha_y)
            else:
                interfaz.dibujar_ficha_cayendo(lienzo, recursos, color2, ficha_x, ficha_y)

        if estado == "juego":
            interfaz.dibujar_cajas(lienzo, recursos, nombre1, color1, nombre2, color2)
            texto, color = texto_del_titulo(jugador, ganador, empate, nombre1, nombre2)
            interfaz.dibujar_titulo(lienzo, recursos, texto, color)
            if mostrar_ranking:
                interfaz.dibujar_ranking(lienzo, recursos, ranking, mensaje_ranking)
        elif estado == "tutorial":
            interfaz.dibujar_tutorial(lienzo, recursos)
        else:
            interfaz.dibujar_seleccion(lienzo, recursos, jugador_eligiendo,
                                       nombre_escrito, color_elegido, color_bloqueado)

        interfaz.mostrar(ventana, lienzo)


if __name__ == "__main__":
    main()

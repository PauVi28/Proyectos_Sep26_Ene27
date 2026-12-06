import os
import pygame
import time
from logica import (mover_jugador, comprobar_resultado, guardar_resultado,
                    obtener_ranking, cuenta_regresiva, obtener_nivel,
                    limpiar_nombre, MAX_NOMBRE)
import interfaz

DURACION_PARTIDA = 180      
PAUSA_FINAL = 2

RUTA_LATIDO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "latido.ogg")


def iniciar_latido():
    if not pygame.mixer.get_init():
        pygame.mixer.init()
    if os.path.exists(RUTA_LATIDO):
        pygame.mixer.music.load(RUTA_LATIDO)
        pygame.mixer.music.set_volume(0.7)
        pygame.mixer.music.play()
    else:
        print("No se encontro el audio:", RUTA_LATIDO)


def detener_latido():
    if pygame.mixer.get_init():
        pygame.mixer.music.stop()


def jugar():
    interfaz.iniciar()

    pantalla = "menu"
    nivel = "normal"            
    nivel_ranking = "normal"    

    texto_j1 = ""               
    texto_j2 = ""
    campo = 1                   
    nombre_j1 = "Jugador 1"    
    nombre_j2 = "Jugador 2"

    datos = obtener_nivel(nivel)
    posicion_j1 = datos["inicio_j1"]
    posicion_j2 = datos["inicio_j2"]
    inicio = time.time()
    inicio_cuenta = 0
    resultado = None
    tiempo_final = 0
    momento_fin = 0
    ranking = []
    botones = {}
    jugando = True
    reloj = pygame.time.Clock()

    while jugando:
        if pantalla == "menu":
            botones = interfaz.dibujar_menu()
        elif pantalla == "niveles":
            botones = interfaz.dibujar_niveles()
        elif pantalla == "reglas":
            botones = interfaz.dibujar_reglas(nivel)
        elif pantalla == "nombres":
            botones = interfaz.dibujar_nombres(texto_j1, texto_j2, campo)
        elif pantalla == "cuenta":
            faltan = cuenta_regresiva(inicio_cuenta, time.time())
            if faltan > 0:
                interfaz.dibujar_cuenta(faltan)
            else:
                datos = obtener_nivel(nivel)
                posicion_j1 = datos["inicio_j1"]
                posicion_j2 = datos["inicio_j2"]
                inicio = time.time()
                resultado = None
                tiempo_final = 0
                momento_fin = 0
                if nivel == "dificil":     
                    iniciar_latido()
                pantalla = "juego"
        elif pantalla == "final":
            botones = interfaz.dibujar_pantalla_final(
                ranking, resultado, nivel, nombre_j1, nombre_j2)
        elif pantalla == "ranking":
            botones = interfaz.dibujar_ranking(ranking, nivel_ranking)

        if pantalla == "juego":
            if resultado is None:
                transcurrido = time.time() - inicio
            else:
                transcurrido = tiempo_final
            restante = DURACION_PARTIDA - transcurrido

        nueva = pantalla

        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                jugando = False

            clic = (evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1)
            tecla = None
            if evento.type == pygame.KEYDOWN:
                tecla = evento.key

            if pantalla == "menu":
                if tecla == pygame.K_j or (clic and botones["jugar"].collidepoint(evento.pos)):
                    nueva = "niveles"
                elif tecla == pygame.K_r or (clic and botones["ranking"].collidepoint(evento.pos)):
                    nivel_ranking = "normal"
                    ranking = obtener_ranking(nivel_ranking)
                    nueva = "ranking"
                elif tecla == pygame.K_ESCAPE or (clic and botones["salir"].collidepoint(evento.pos)):
                    jugando = False

            elif pantalla == "niveles":
                if tecla == pygame.K_1 or (clic and botones["normal"].collidepoint(evento.pos)):
                    nivel = "normal"
                    nueva = "reglas"
                elif tecla == pygame.K_2 or (clic and botones["dificil"].collidepoint(evento.pos)):
                    nivel = "dificil"
                    nueva = "reglas"
                elif tecla == pygame.K_ESCAPE or (clic and botones["volver"].collidepoint(evento.pos)):
                    nueva = "menu"

            elif pantalla == "reglas":
                if tecla == pygame.K_RETURN or (clic and botones["continuar"].collidepoint(evento.pos)):
                    nueva = "nombres"
                elif tecla == pygame.K_ESCAPE or (clic and botones["volver"].collidepoint(evento.pos)):
                    nueva = "niveles"

            elif pantalla == "nombres":
                empezar = False
                if clic and botones["caja1"].collidepoint(evento.pos):
                    campo = 1
                elif clic and botones["caja2"].collidepoint(evento.pos):
                    campo = 2
                elif clic and botones["comenzar"].collidepoint(evento.pos):
                    empezar = True
                elif clic and botones["volver"].collidepoint(evento.pos):
                    nueva = "reglas"
                elif tecla == pygame.K_ESCAPE:
                    nueva = "reglas"
                elif tecla == pygame.K_TAB:
                    campo = 2 if campo == 1 else 1
                elif tecla == pygame.K_RETURN:
                    if campo == 1:
                        campo = 2
                    else:
                        empezar = True
                elif tecla == pygame.K_BACKSPACE:
                    if campo == 1:
                        texto_j1 = texto_j1[:-1]
                    else:
                        texto_j2 = texto_j2[:-1]
                elif tecla is not None:
                    letra = evento.unicode
                    if letra != "" and letra.isprintable() and letra not in ",|":
                        if campo == 1 and len(texto_j1) < MAX_NOMBRE:
                            texto_j1 = texto_j1 + letra
                        elif campo == 2 and len(texto_j2) < MAX_NOMBRE:
                            texto_j2 = texto_j2 + letra

                if empezar:
                    nombre_j1 = limpiar_nombre(texto_j1, "Jugador 1")
                    nombre_j2 = limpiar_nombre(texto_j2, "Jugador 2")
                    inicio_cuenta = time.time()
                    nueva = "cuenta"

            elif pantalla == "juego":
                if evento.type == pygame.KEYDOWN and resultado is None:
                    # Jugador 1: W A S D
                    if evento.key == pygame.K_w:
                        posicion_j1 = mover_jugador(posicion_j1, (-1, 0), posicion_j2, nivel)
                    if evento.key == pygame.K_s:
                        posicion_j1 = mover_jugador(posicion_j1, (1, 0), posicion_j2, nivel)
                    if evento.key == pygame.K_a:
                        posicion_j1 = mover_jugador(posicion_j1, (0, -1), posicion_j2, nivel)
                    if evento.key == pygame.K_d:
                        posicion_j1 = mover_jugador(posicion_j1, (0, 1), posicion_j2, nivel)

                    # Jugador 2: flechas
                    if evento.key == pygame.K_UP:
                        posicion_j2 = mover_jugador(posicion_j2, (-1, 0), posicion_j1, nivel)
                    if evento.key == pygame.K_DOWN:
                        posicion_j2 = mover_jugador(posicion_j2, (1, 0), posicion_j1, nivel)
                    if evento.key == pygame.K_LEFT:
                        posicion_j2 = mover_jugador(posicion_j2, (0, -1), posicion_j1, nivel)
                    if evento.key == pygame.K_RIGHT:
                        posicion_j2 = mover_jugador(posicion_j2, (0, 1), posicion_j1, nivel)

            elif pantalla == "final":
                if tecla == pygame.K_RETURN or (clic and botones["volver_jugar"].collidepoint(evento.pos)):
                    nueva = "nombres"
                elif tecla == pygame.K_ESCAPE or (clic and botones["menu_principal"].collidepoint(evento.pos)):
                    nueva = "menu"

            elif pantalla == "ranking":
                if clic and botones["normal"].collidepoint(evento.pos):
                    if nivel_ranking != "normal":
                        nivel_ranking = "normal"
                        ranking = obtener_ranking(nivel_ranking)
                elif clic and botones["dificil"].collidepoint(evento.pos):
                    if nivel_ranking != "dificil":
                        nivel_ranking = "dificil"
                        ranking = obtener_ranking(nivel_ranking)
                elif tecla in (pygame.K_TAB, pygame.K_LEFT, pygame.K_RIGHT):
                    nivel_ranking = "dificil" if nivel_ranking == "normal" else "normal"
                    ranking = obtener_ranking(nivel_ranking)
                elif tecla == pygame.K_ESCAPE or (clic and botones["volver"].collidepoint(evento.pos)):
                    nueva = "menu"

        if pantalla == "juego":
            if resultado is None:
                resultado = comprobar_resultado(posicion_j1, posicion_j2, nivel)

                if resultado is not None:
                    tiempo_final = transcurrido
                elif nivel == "dificil" and restante <= 0:   
                    resultado = "SIN GANADOR"
                    tiempo_final = DURACION_PARTIDA

                if resultado is not None:
                    detener_latido()
                    guardar_resultado(nombre_j1, nombre_j2, resultado,
                                      tiempo_final, DURACION_PARTIDA, nivel)
                    momento_fin = time.time()

            if resultado is None:
                mensaje = ""
            elif resultado == "SIN GANADOR":
                mensaje = "TIEMPO AGOTADO: PIERDEN AMBOS"
            elif resultado == "JUGADOR 1":
                mensaje = "GANO " + nombre_j1.upper()
            elif resultado == "JUGADOR 2":
                mensaje = "GANO " + nombre_j2.upper()
            else:
                mensaje = resultado

            interfaz.dibujar_juego(posicion_j1, posicion_j2, restante, mensaje, nivel)

            if resultado is not None:
                if time.time() - momento_fin >= PAUSA_FINAL:
                    ranking = obtener_ranking(nivel)
                    nueva = "final"
                    
        if nueva == "nombres" and pantalla != "nombres":
            texto_j1 = ""
            texto_j2 = ""
            campo = 1

        pantalla = nueva

        if pantalla != "juego":
            reloj.tick(60)

    detener_latido()
    interfaz.cerrar()


jugar()
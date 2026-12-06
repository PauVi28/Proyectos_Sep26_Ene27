import pygame
from logica import obtener_nivel

ANCHO = 585
ALTO_MAPA = 585
ALTO = ALTO_MAPA + 60

NEGRO = (30, 35, 45)
BLANCO = (245, 247, 250)
AZUL = (45, 120, 230)
ROJO = (230, 75, 75)
VERDE = (45, 180, 100)
GRIS = (190, 198, 208)
GRIS_TEXTO = (110, 118, 130)
VERDE_CLARO = (215, 243, 226)

ventana = None
reloj = None


def iniciar():
    global ventana, reloj
    pygame.init()
    ventana = pygame.display.set_mode((ANCHO, ALTO))
    pygame.display.set_caption("Laberinto para dos jugadores")
    reloj = pygame.time.Clock()


def cerrar():
    pygame.quit()


def dibujar_juego(posicion_j1, posicion_j2, restante, mensaje, nivel="normal"):
    datos = obtener_nivel(nivel)
    mapa = datos["mapa"]
    filas = datos["filas"]
    columnas = datos["columnas"]
    meta = datos["meta"]

    celda = ANCHO // columnas
    ancho_mapa = columnas * celda
    alto_mapa = filas * celda
    desp_x = (ANCHO - ancho_mapa) // 2
    desp_y = (ALTO_MAPA - alto_mapa) // 2

    fuente = pygame.font.SysFont("Arial", 22, bold=True)
    fuente_pequena = pygame.font.SysFont("Arial", 17)

    ventana.fill(BLANCO)

    for fila in range(filas):
        for columna in range(columnas):
            x = desp_x + columna * celda
            y = desp_y + fila * celda
            if mapa[fila][columna] == 1:
                color = NEGRO
            else:
                color = BLANCO
            pygame.draw.rect(ventana, color, (x, y, celda, celda))
            pygame.draw.rect(ventana, GRIS, (x, y, celda, celda), 1)

    margen = max(3, celda // 5)
    mx = desp_x + meta[1] * celda
    my = desp_y + meta[0] * celda
    pygame.draw.rect(ventana, VERDE, (mx + margen, my + margen,
                                      celda - 2 * margen, celda - 2 * margen))

    radio = celda // 3
    x1 = desp_x + posicion_j1[1] * celda + celda // 2
    y1 = desp_y + posicion_j1[0] * celda + celda // 2
    pygame.draw.circle(ventana, AZUL, (x1, y1), radio)

    x2 = desp_x + posicion_j2[1] * celda + celda // 2
    y2 = desp_y + posicion_j2[0] * celda + celda // 2
    pygame.draw.circle(ventana, ROJO, (x2, y2), radio)

    barra_y = ALTO - 60
    pygame.draw.rect(ventana, (225, 230, 238), (0, barra_y, ANCHO, 70))

    if nivel == "dificil":
        segundos = int(restante)
        if segundos < 0:
            segundos = 0
        texto = fuente.render("Tiempo: " + str(segundos) + " s", True, NEGRO)
    else:
        texto = fuente_pequena.render("Sin límite de tiempo", True, NEGRO)
    ventana.blit(texto, (12, barra_y + 8))

    ayuda = fuente_pequena.render("Azul: W A S D | Rojo: flechas", True, NEGRO)
    ventana.blit(ayuda, (220, barra_y + 12))

    nombre = fuente_pequena.render("Nivel " + datos["nombre"], True, GRIS_TEXTO)
    ventana.blit(nombre, (ANCHO - nombre.get_width() - 12, barra_y + 38))

    if mensaje != "":
        aviso = fuente.render(mensaje, True, VERDE)
        ventana.blit(aviso, (12, barra_y + 34))

    pygame.display.flip()
    reloj.tick(60)


def dibujar_titulo(texto):
    fuente = pygame.font.SysFont("Arial", 30, bold=True)
    imagen = fuente.render(texto, True, NEGRO)

    ventana.blit(
        imagen,
        (ANCHO // 2 - imagen.get_width() // 2, 35)
    )


def dibujar_boton(texto, rectangulo, color=AZUL, tamano=22):
    pygame.draw.rect(
        ventana, color, rectangulo, border_radius=10
    )

    pygame.draw.rect(
        ventana, NEGRO, rectangulo, 2, border_radius=10
    )

    fuente = pygame.font.SysFont("Arial", tamano, bold=True)
    imagen = fuente.render(texto, True, BLANCO)

    ventana.blit(
        imagen,
        (
            rectangulo.centerx - imagen.get_width() // 2,
            rectangulo.centery - imagen.get_height() // 2
        )
    )


def dibujar_texto(texto, x, y, tamano=20, color=NEGRO):
    fuente = pygame.font.SysFont("Arial", tamano)
    imagen = fuente.render(texto, True, color)
    ventana.blit(imagen, (x, y))


def dibujar_menu():
    ventana.fill(BLANCO)

    dibujar_titulo("LABERINTO PARA DOS JUGADORES")

    dibujar_texto(
        "¡Demuestra quién encuentra primero la salida!",
        55, 120, 17, GRIS_TEXTO
    )

    boton_jugar = pygame.Rect(ANCHO // 2 - 110, 220, 220, 55)
    boton_ranking = pygame.Rect(ANCHO // 2 - 110, 310, 220, 55)
    boton_salir = pygame.Rect(ANCHO // 2 - 110, 400, 220, 55)

    dibujar_boton("JUGAR", boton_jugar, AZUL)
    dibujar_boton("RANKING", boton_ranking, VERDE)
    dibujar_boton("SALIR", boton_salir, ROJO)

    dibujar_texto(
        "Reglas: J = Jugar | R = Ranking | ESC = Salir",
        45, 530, 16, GRIS_TEXTO
    )

    pygame.display.flip()

    return {
        "jugar": boton_jugar,
        "ranking": boton_ranking,
        "salir": boton_salir
    }


def dibujar_niveles():
    ventana.fill(BLANCO)

    dibujar_titulo("SELECCIONA UN NIVEL")

    dibujar_texto(
        "Escoge la dificultad de la partida",
        115, 115, 18, GRIS_TEXTO
    )

    boton_normal = pygame.Rect(ANCHO // 2 - 115, 220, 230, 65)
    boton_dificil = pygame.Rect(ANCHO // 2 - 115, 330, 230, 65)
    boton_volver = pygame.Rect(ANCHO // 2 - 100, 510, 200, 50)

    dibujar_boton("NORMAL", boton_normal, VERDE)
    dibujar_boton("DIFICIL", boton_dificil, ROJO)
    dibujar_boton("VOLVER", boton_volver, AZUL)

    dibujar_texto("1 = Normal | 2 = Difícil", 145, 440, 16, GRIS_TEXTO)

    pygame.display.flip()

    return {
        "normal": boton_normal,
        "dificil": boton_dificil,
        "volver": boton_volver
    }


def dibujar_reglas(nivel="normal"):
    ventana.fill(BLANCO)

    dibujar_titulo("REGLAS DEL JUEGO")

    if nivel == "normal":
        reglas = [
            "OBJETIVO:",
            "Llegar a la meta antes que el otro jugador.",
            "",
            "CONTROLES:",
            "Jugador 1 (azul): W, A, S, D.",
            "Jugador 2 (rojo): Flechas del teclado.",
            "",
            "TIEMPO:",
            "Este nivel no tiene límite de tiempo.",
            "",
            "EMPATE:",
            "Si ambos llegan al mismo tiempo, hay empate."
        ]
    else:
        reglas = [
            "OBJETIVO:",
            "Llegar a la meta antes que el otro jugador.",
            "",
            "CONTROLES:",
            "Jugador 1 (azul): W, A, S, D.",
            "Jugador 2 (rojo): Flechas del teclado.",
            "",
            "TIEMPO LIMITE:",
            "La partida dura 3 minutos.",
            "",
            "EMPATE:",
            "Si ambos llegan al mismo tiempo, hay empate.",
            "",
            "SIN GANADOR:",
            "Si se acaba el tiempo, pierden ambos."
        ]

    y = 115

    for linea in reglas:
        if linea.endswith(":"):
            dibujar_texto(linea, 35, y, 19, AZUL)
        else:
            dibujar_texto(linea, 35, y, 17, NEGRO)

        y += 29

    boton_continuar = pygame.Rect(ANCHO // 2 - 110, 555, 220, 50)
    boton_volver = pygame.Rect(15, 555, 100, 50)

    dibujar_boton("CONTINUAR", boton_continuar, VERDE, 19)
    dibujar_boton("VOLVER", boton_volver, AZUL, 17)

    pygame.display.flip()

    return {
        "continuar": boton_continuar,
        "volver": boton_volver
    }


def dibujar_nombres(texto_j1, texto_j2, campo):
    ventana.fill(BLANCO)

    dibujar_titulo("NOMBRES DE LOS JUGADORES")

    caja1 = pygame.Rect(ANCHO // 2 - 150, 190, 300, 50)
    caja2 = pygame.Rect(ANCHO // 2 - 150, 290, 300, 50)
    boton_comenzar = pygame.Rect(ANCHO // 2 - 110, 430, 220, 55)
    boton_volver = pygame.Rect(ANCHO // 2 - 100, 510, 200, 50)

    cursor = (pygame.time.get_ticks() // 500) % 2 == 0

    dibujar_texto("Jugador 1 (azul, W A S D):", caja1.x, caja1.y - 28, 18, AZUL)
    dibujar_texto("Jugador 2 (rojo, flechas):", caja2.x, caja2.y - 28, 18, ROJO)

    fuente = pygame.font.SysFont("Arial", 24, bold=True)
    cajas = [
        (caja1, texto_j1, "Jugador 1", AZUL, 1),
        (caja2, texto_j2, "Jugador 2", ROJO, 2),
    ]
    for caja, texto, vacio, color, numero in cajas:
        activa = (campo == numero)
        pygame.draw.rect(ventana, (255, 255, 255), caja, border_radius=8)
        if activa:
            pygame.draw.rect(ventana, color, caja, 3, border_radius=8)
        else:
            pygame.draw.rect(ventana, GRIS, caja, 2, border_radius=8)

        if texto == "" and not activa:
            imagen = fuente.render(vacio, True, GRIS)
        else:
            mostrado = texto
            if activa and cursor:
                mostrado = mostrado + "|"
            imagen = fuente.render(mostrado, True, NEGRO)
        ventana.blit(imagen, (caja.x + 12, caja.centery - imagen.get_height() // 2))

    dibujar_texto("TAB: cambiar de casilla  |  ENTER: continuar",
                  ANCHO // 2 - 170, 360, 16, GRIS_TEXTO)
    dibujar_texto("Máximo 12 letras. Si lo dejas vacío se usa Jugador 1 / 2",
                  ANCHO // 2 - 200, 385, 15, GRIS_TEXTO)

    dibujar_boton("COMENZAR", boton_comenzar, VERDE, 19)
    dibujar_boton("VOLVER", boton_volver, AZUL, 18)

    pygame.display.flip()

    return {
        "caja1": caja1,
        "caja2": caja2,
        "comenzar": boton_comenzar,
        "volver": boton_volver
    }


def dibujar_cuenta(faltan):
    ventana.fill(BLANCO)

    dibujar_titulo("¡PREPARENSE!")

    if faltan > 0:
        numero = str(faltan)
    else:
        numero = "¡YA!"

    fuente = pygame.font.SysFont("Arial", 160, bold=True)
    imagen = fuente.render(numero, True, AZUL)

    ventana.blit(
        imagen,
        (ANCHO // 2 - imagen.get_width() // 2,
         ALTO // 2 - imagen.get_height() // 2)
    )

    dibujar_texto(
        "La partida empieza en unos segundos",
        120, 520, 17, GRIS_TEXTO
    )

    pygame.display.flip()


def dibujar_filas_ranking(ranking, y, maximo, resaltar_ultima):
    fuente_fila = pygame.font.SysFont("Arial", 21, bold=True)
    fuente_fecha = pygame.font.SysFont("Arial", 15)

    id_actual = 0
    if ranking is not None:
        for partida in ranking:
            if partida["id"] > id_actual:
                id_actual = partida["id"]

    if ranking is None:
        aviso = fuente_fila.render("No se pudo generar el ranking.", True, ROJO)
        ventana.blit(aviso, (20, y))
        aviso = fuente_fila.render("Compila cpp_datos (ver README).", True, ROJO)
        ventana.blit(aviso, (20, y + 30))
    elif len(ranking) == 0:
        aviso = fuente_fila.render("Todavía no hay partidas.", True, GRIS_TEXTO)
        ventana.blit(aviso, (20, y))
    else:
        cantidad = 0
        for partida in ranking:
            if cantidad == maximo:
                break

            if resaltar_ultima and partida["id"] == id_actual:
                pygame.draw.rect(ventana, VERDE_CLARO, (10, y - 4, ANCHO - 20, 50))

            texto = str(partida["puesto"]) + ". Partida " + str(partida["id"])
            imagen = fuente_fila.render(texto, True, NEGRO)
            ventana.blit(imagen, (20, y))

            j1 = partida["jugador1"]
            j2 = partida["jugador2"]

            if partida["resultado"] == "JUGADOR 1":
                nombre = j1
                color = AZUL
            elif partida["resultado"] == "JUGADOR 2":
                nombre = j2
                color = ROJO
            elif partida["resultado"] == "EMPATE":
                nombre = "Empate"
                color = VERDE
            else:
                nombre = "Sin ganador"
                color = GRIS_TEXTO
            imagen = fuente_fila.render(nombre, True, color)
            ventana.blit(imagen, (230, y))

            if partida["resultado"] != "SIN GANADOR":
                tiempo = str(round(partida["tiempo"], 2)) + " s"
            else:
                tiempo = "-"
            imagen = fuente_fila.render(tiempo, True, NEGRO)
            ventana.blit(imagen, (ANCHO - 20 - imagen.get_width(), y))

            detalle = partida["fecha"] + "   |   " + j1 + " vs " + j2
            imagen = fuente_fecha.render(detalle, True, GRIS_TEXTO)
            ventana.blit(imagen, (20, y + 26))

            y = y + 52
            cantidad = cantidad + 1


def dibujar_ranking(ranking, nivel_ranking="normal"):
    fuente_titulo = pygame.font.SysFont("Arial", 30, bold=True)
    fuente_fecha = pygame.font.SysFont("Arial", 15)

    ventana.fill(BLANCO)

    titulo = fuente_titulo.render("RANKING DEL LABERINTO", True, NEGRO)
    ventana.blit(titulo, (ANCHO // 2 - titulo.get_width() // 2, 15))

    tab_normal = pygame.Rect(ANCHO // 2 - 190, 62, 180, 38)
    tab_dificil = pygame.Rect(ANCHO // 2 + 10, 62, 180, 38)

    if nivel_ranking == "normal":
        dibujar_boton("NORMAL", tab_normal, VERDE, 18)
        dibujar_boton("DIFICIL", tab_dificil, GRIS_TEXTO, 18)
    else:
        dibujar_boton("NORMAL", tab_normal, GRIS_TEXTO, 18)
        dibujar_boton("DIFICIL", tab_dificil, ROJO, 18)

    dibujar_filas_ranking(ranking, 115, 8, False)

    boton_volver = pygame.Rect(190, 570, 190, 55)
    dibujar_boton("VOLVER", boton_volver, AZUL, 18)

    ayuda = fuente_fecha.render("TAB para cambiar de nivel | ESC para volver",
                                True, GRIS_TEXTO)
    ventana.blit(ayuda, (ANCHO // 2 - ayuda.get_width() // 2, ALTO - 25))

    pygame.display.flip()

    return {
        "volver": boton_volver,
        "normal": tab_normal,
        "dificil": tab_dificil
    }


def dibujar_pantalla_final(ranking, resultado, nivel="normal",
                           nombre_j1="Jugador 1", nombre_j2="Jugador 2"):
    ventana.fill(BLANCO)

    dibujar_titulo("FIN DE LA PARTIDA")

    if resultado == "JUGADOR 1":
        texto = "¡GANO " + nombre_j1.upper() + "!"
        tamano = 22
        color = AZUL
    elif resultado == "JUGADOR 2":
        texto = "¡GANO " + nombre_j2.upper() + "!"
        tamano = 22
        color = ROJO
    elif resultado == "EMPATE":
        texto = "¡LA PARTIDA TERMINO EN EMPATE!"
        tamano = 19
        color = VERDE
    else:
        texto = "SIN GANADOR: TIEMPO AGOTADO"
        tamano = 19
        color = GRIS_TEXTO

    fuente = pygame.font.SysFont("Arial", tamano, bold=True)
    imagen = fuente.render(texto, True, color)
    ventana.blit(imagen, (ANCHO // 2 - imagen.get_width() // 2, 95))

    nombre = obtener_nivel(nivel)["nombre"].upper()
    dibujar_texto("RANKING DE PARTIDAS - " + nombre, 20, 150, 19, AZUL)

    dibujar_filas_ranking(ranking, 190, 7, True)

    boton_rejugar = pygame.Rect(25, 570, 235, 55)
    boton_menu = pygame.Rect(325, 570, 235, 55)

    dibujar_boton("VOLVER A JUGAR", boton_rejugar, VERDE, 18)
    dibujar_boton("VOLVER AL MENU", boton_menu, AZUL, 18)

    pygame.display.flip()

    return {
        "volver_jugar": boton_rejugar,
        "menu_principal": boton_menu
    }
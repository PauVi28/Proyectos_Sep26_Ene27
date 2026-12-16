import os
import pygame

from logica import FILAS, COLUMNAS

ANCHO = 640
ALTO = 360
ESCALA = 2

CARPETA = os.path.dirname(os.path.abspath(__file__))

BLANCO = (255, 255, 255)
SOMBRA = (57, 33, 49)
DORADO = (255, 209, 64)

TABLERO_X = 186
TABLERO_Y = 64
TABLERO_ANCHO = 268
TABLERO_ALTO = 231
FICHA = 32
PASO = 37
MARGEN = 7

BOTON_DESHACER = (205, 302, 81, 56)
BOTON_REINICIAR = (307, 302, 129, 56)
PLAY_TUTORIAL = (257, 264, 132, 54)
PLAY_SELECCION = (255, 247, 132, 54)
BOTON_RANKING = (549, 320, 88, 37)
PLAY_RANKING = (259, 269, 132, 54)

CIRCULOS = [(215, 201), (252, 201), (290, 201), (327, 201), (364, 201), (400, 201)]

CAJA1 = (14, 21, 157, 65)
CAJA2 = (469, 20, 157, 65)


def crear_ventana():
    pygame.display.set_caption("Conecta 4")
    ventana = pygame.display.set_mode((ANCHO * ESCALA, ALTO * ESCALA))
    lienzo = pygame.Surface((ANCHO, ALTO))
    return ventana, lienzo


def cargar_imagen(nombre):
    ruta = os.path.join(CARPETA, nombre)
    return pygame.image.load(ruta).convert_alpha()


def cargar_recursos():
    recursos = {}
    recursos["fondo"] = cargar_imagen("fondoxd.png")
    recursos["tablero"] = cargar_imagen("tablero.png")
    recursos["botones"] = cargar_imagen("botones.png")
    recursos["ventana1"] = cargar_imagen("ventana1.png")
    recursos["ventana2"] = cargar_imagen("ventana2.png")

    imagen_boton = cargar_imagen("boton_ranking.png")
    recursos["boton_ranking"] = imagen_boton.subsurface(BOTON_RANKING)
    recursos["ventana_ranking"] = cargar_imagen("ventana_ranking.png")


    recursos["fichas"] = []
    for nombre in ["ROJO.png", "VERDE.png", "NARANJA.png", "AZUL.png", "MORADO.png", "ROSADO.png"]:
        recursos["fichas"].append(cargar_imagen(nombre))

    ruta_fuente = os.path.join(CARPETA, "04B_30__.TTF")
    recursos["fuente8"] = pygame.font.Font(ruta_fuente, 8)
    recursos["fuente16"] = pygame.font.Font(ruta_fuente, 16)


    velo = pygame.Surface((ANCHO, ALTO))
    velo.set_alpha(110)
    velo.fill((15, 4, 10))
    recursos["velo"] = velo
    return recursos


def dentro(x, y, rectangulo):
    rx, ry, ancho, alto = rectangulo
    return rx <= x < rx + ancho and ry <= y < ry + alto


def color_en(x, y):
    for i in range(len(CIRCULOS)):
        cx, cy = CIRCULOS[i]
        if dentro(x, y, (cx, cy, FICHA, FICHA)):
            return i
    return -1


def columna_en(x, y):
    if x < TABLERO_X or x >= TABLERO_X + TABLERO_ANCHO:
        return -1
    if y >= TABLERO_Y + TABLERO_ALTO:
        return -1
    columna = (x - TABLERO_X - MARGEN + 2) // PASO
    if columna < 0 or columna >= COLUMNAS:
        return -1
    return columna


def pos_ficha(columna, fila):
    x = TABLERO_X + MARGEN + columna * PASO
    y = TABLERO_Y + MARGEN + fila * PASO
    return x, y


def elegir_fuente(recursos, texto, maximo):
    if len(texto) <= maximo:
        return recursos["fuente16"]
    return recursos["fuente8"]


def escribir(lienzo, fuente, texto, x, y_centro, color):
    imagen = fuente.render(texto, False, color)
    lienzo.blit(imagen, (x, y_centro - imagen.get_height() // 2))


def escribir_centrado(lienzo, fuente, texto, x_centro, y_centro, color, sombra=None):
    imagen = fuente.render(texto, False, color)
    x = x_centro - imagen.get_width() // 2
    y = y_centro - imagen.get_height() // 2
    if sombra is not None:
        imagen_sombra = fuente.render(texto, False, sombra)
        lienzo.blit(imagen_sombra, (x + 1, y + 1))
    lienzo.blit(imagen, (x, y))


def dibujar_fondo(lienzo, recursos):
    lienzo.blit(recursos["fondo"], (0, 0))
    lienzo.blit(recursos["tablero"], (TABLERO_X, TABLERO_Y))
    lienzo.blit(recursos["botones"], (0, 0))
    lienzo.blit(recursos["boton_ranking"], (BOTON_RANKING[0], BOTON_RANKING[1]))


def dibujar_fichas(lienzo, recursos, tablero, color1, color2):
    for fila in range(FILAS):
        for columna in range(COLUMNAS):
            celda = tablero[fila][columna]
            if celda == "X":
                lienzo.blit(recursos["fichas"][color1], pos_ficha(columna, fila))
            elif celda == "O":
                lienzo.blit(recursos["fichas"][color2], pos_ficha(columna, fila))


def dibujar_ficha_cayendo(lienzo, recursos, color, x, y):
    lienzo.blit(recursos["fichas"][color], (x, int(y)))


def dibujar_caja(lienzo, recursos, caja, nombre, color):
    x, y, ancho, alto = caja
    lienzo.blit(recursos["fichas"][color], (x + 8, y + alto // 2 - FICHA // 2))
    fuente = elegir_fuente(recursos, nombre, 6)
    escribir(lienzo, fuente, nombre, x + 8 + FICHA + 8, y + alto // 2, BLANCO)


def dibujar_cajas(lienzo, recursos, nombre1, color1, nombre2, color2):
    dibujar_caja(lienzo, recursos, CAJA1, nombre1, color1)
    dibujar_caja(lienzo, recursos, CAJA2, nombre2, color2)


def dibujar_titulo(lienzo, recursos, texto, color):
    fuente = elegir_fuente(recursos, texto, 15)
    escribir_centrado(lienzo, fuente, texto, ANCHO // 2, 22, color, SOMBRA)


def dibujar_tutorial(lienzo, recursos):
    lienzo.blit(recursos["velo"], (0, 0))
    lienzo.blit(recursos["ventana1"], (0, 0))


def dibujar_seleccion(lienzo, recursos, numero, nombre, color_elegido, color_bloqueado):
    lienzo.blit(recursos["velo"], (0, 0))
    lienzo.blit(recursos["ventana2"], (0, 0))

    escribir_centrado(lienzo, recursos["fuente16"], "JUGADOR " + str(numero), ANCHO // 2, 17, BLANCO, SOMBRA)

    if color_bloqueado != -1:
        cx, cy = CIRCULOS[color_bloqueado]
        pygame.draw.circle(lienzo, (40, 20, 30), (cx + 16, cy + 16), 17)

    escribir(lienzo, recursos["fuente16"], nombre, 201, 158, BLANCO)

    cx, cy = CIRCULOS[color_elegido]
    flecha = [(cx + 10, cy - 9), (cx + 22, cy - 9), (cx + 16, cy - 2)]
    pygame.draw.polygon(lienzo, BLANCO, flecha)


def dibujar_ranking(lienzo, recursos, ranking, mensaje):
    lienzo.blit(recursos["velo"], (0, 0))
    lienzo.blit(recursos["ventana_ranking"], (0, 0))
    escribir_centrado(lienzo, recursos["fuente16"], "RANKING", ANCHO // 2, 58, DORADO, SOMBRA)

    if len(ranking) == 0:
        y = 140
        for linea in mensaje.split("\n"):
            escribir_centrado(lienzo, recursos["fuente8"], linea, ANCHO // 2, y, BLANCO)
            y = y + 16
        return

    gris = (214, 160, 150)
    escribir_centrado(lienzo, recursos["fuente8"], "LOS 5 MEJORES JUGADORES", ANCHO // 2, 80, gris)

    escribir(lienzo, recursos["fuente8"], "JUGADOR", 118, 102, gris)
    escribir(lienzo, recursos["fuente8"], "VICT.", 330, 102, gris)
    escribir(lienzo, recursos["fuente8"], "PART.", 410, 102, gris)
    escribir(lienzo, recursos["fuente8"], "PROM.", 490, 102, gris)

    for i in range(min(5, len(ranking))):
        posicion, nombre, victorias, partidas, promedio = ranking[i]
        y = 128 + i * 28
        if i == 0:
            color = DORADO
        else:
            color = BLANCO
        fuente = recursos["fuente16"]
        escribir(lienzo, fuente, str(posicion) + ".", 76, y, color)
        escribir(lienzo, fuente, nombre[:12].upper(), 118, y, color)
        escribir(lienzo, fuente, str(victorias), 330, y, color)
        escribir(lienzo, fuente, str(partidas), 410, y, color)
        escribir(lienzo, fuente, format(promedio, ".1f"), 490, y, color)


def mostrar(ventana, lienzo):
    grande = pygame.transform.scale(lienzo, (ANCHO * ESCALA, ALTO * ESCALA))
    ventana.blit(grande, (0, 0))
    pygame.display.flip()

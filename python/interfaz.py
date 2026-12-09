import pygame

from logica import VIDAS_POR_NIVEL

# Tamano de la ventana en pixeles. Cada nivel tiene un tamano de matriz distinto
# (7x7, 9x9, 11x11), asi que el tamano de cada celda se calcula: VENTANA // n.
VENTANA = 640

# Colores de las casillas del mapa
COLORES = {
    0: (200, 245, 200),  # Pasillo
    1: (60, 60, 60),     # Pared
    2: (255, 220, 0),    # Llave
    3: (0, 180, 0)       # Puerta
}

AZUL = (15, 80, 100)        # Jugador
BLANCO = (255, 255, 255)
NEGRO = (0, 0, 0)
ROJO = (200, 30, 30)        # Monstruo
AMARILLO = (255, 220, 0)    # Menus: negro, amarillo y blanco

# Fuentes para escribir texto en la ventana
pygame.font.init()
FUENTE_TITULO = pygame.font.SysFont(None, 52)
FUENTE = pygame.font.SysFont(None, 32)
FUENTE_MEDIA = pygame.font.SysFont(None, 28)
FUENTE_PEQUENA = pygame.font.SysFont(None, 24)

# Botones (rectangulos). Se usan para dibujarlos y para saber si el mouse hizo clic en ellos.
BOTON_CENTRO = pygame.Rect(190, 400, 260, 50)       # paneles con un solo boton
BOTON_IZQUIERDA = pygame.Rect(60, 400, 250, 50)     # paneles con dos botones
BOTON_DERECHA = pygame.Rect(330, 400, 250, 50)
BOTON_JUGAR = pygame.Rect(60, 548, 250, 55)         # menu principal
BOTON_SALIR = pygame.Rect(330, 548, 250, 55)
BOTON_EMPEZAR = pygame.Rect(190, 565, 260, 50)      # pantalla del apodo

# Pestanas del ranking del menu: Nivel 1, Nivel 2 y Nivel 3
TABS = [
    pygame.Rect(120, 130, 120, 40),
    pygame.Rect(260, 130, 120, 40),
    pygame.Rect(400, 130, 120, 40)
]


def texto_centrado(pantalla, texto, fuente, color, y):
    """Escribe un texto centrado horizontalmente en la altura y."""

    imagen = fuente.render(texto, True, color)
    pantalla.blit(imagen, ((VENTANA - imagen.get_width()) // 2, y))


def dibujar_boton(pantalla, rectangulo, texto, relleno=None, color_texto=BLANCO):
    """Dibuja un boton con su texto en el centro."""

    if relleno is None:
        relleno = COLORES[3]

    pygame.draw.rect(pantalla, relleno, rectangulo)
    pygame.draw.rect(pantalla, BLANCO, rectangulo, 3)

    imagen = FUENTE.render(texto, True, color_texto)
    x = rectangulo.x + (rectangulo.w - imagen.get_width()) // 2
    y = rectangulo.y + (rectangulo.h - imagen.get_height()) // 2
    pantalla.blit(imagen, (x, y))


# ---------------------------------------------------------------------------
# MENU PRINCIPAL con el ranking
# ---------------------------------------------------------------------------

def dibujar_menu(pantalla, nivel_ranking, ranking, aviso=""):
    """
    Pantalla inicial. Muestra el ranking de mejores tiempos del nivel elegido.
    ranking es una lista [[apodo, tiempo], ...] ya ordenada de menor a mayor tiempo.
    """

    pantalla.fill(NEGRO)

    texto_centrado(pantalla, "LABERINTO DE LA LLAVE", FUENTE_TITULO, AMARILLO, 25)
    texto_centrado(pantalla, "Escapa de los monstruos", FUENTE, BLANCO, 75)
    texto_centrado(pantalla, "RANKING - MEJORES TIEMPOS", FUENTE, BLANCO, 105)

    # Pestanas de los niveles
    for i in range(3):
        if nivel_ranking == i + 1:
            dibujar_boton(pantalla, TABS[i], "Nivel " + str(i + 1), AMARILLO, NEGRO)
        else:
            dibujar_boton(pantalla, TABS[i], "Nivel " + str(i + 1), NEGRO, BLANCO)

    # Cuadro de la tabla
    tabla = pygame.Rect(60, 185, VENTANA - 120, 340)
    pygame.draw.rect(pantalla, NEGRO, tabla)
    pygame.draw.rect(pantalla, AMARILLO, tabla, 3)

    if len(ranking) == 0:
        texto_centrado(pantalla, "Todavia no hay partidas ganadas", FUENTE, BLANCO, 330)
        texto_centrado(pantalla, "en este nivel. Se el primero!", FUENTE, BLANCO, 365)
    else:
        # Encabezado de la tabla
        pantalla.blit(FUENTE.render("Pos", True, AMARILLO), (85, 200))
        pantalla.blit(FUENTE.render("Apodo", True, AMARILLO), (160, 200))
        tiempo_titulo = FUENTE.render("Tiempo", True, AMARILLO)
        pantalla.blit(tiempo_titulo, (575 - tiempo_titulo.get_width(), 200))

        # Los 8 mejores
        for i in range(min(8, len(ranking))):
            y = 240 + i * 34

            pantalla.blit(FUENTE.render(str(i + 1), True, BLANCO), (95, y))
            pantalla.blit(FUENTE.render(ranking[i][0], True, BLANCO), (160, y))

            tiempo = FUENTE.render(str(ranking[i][1]) + " s", True, BLANCO)
            pantalla.blit(tiempo, (575 - tiempo.get_width(), y))

    dibujar_boton(pantalla, BOTON_JUGAR, "JUGAR", AMARILLO, NEGRO)
    dibujar_boton(pantalla, BOTON_SALIR, "SALIR", NEGRO, BLANCO)

    if aviso != "":
        texto_centrado(pantalla, aviso, FUENTE_PEQUENA, ROJO, 530)

    texto_centrado(pantalla, "1 2 3: nivel   F: buscar jugador   Enter: jugar   Esc: salir", FUENTE_PEQUENA, BLANCO, 615)


# ---------------------------------------------------------------------------
# BUSQUEDA de un jugador (la hace el motor de C++, resultados en busqueda.csv)
# ---------------------------------------------------------------------------

def dibujar_busqueda(pantalla, texto, filas, mensaje, milisegundos):
    """
    Caja para escribir un apodo y tabla con las coincidencias.
    filas = [[nivel, posicion, apodo, tiempo], ...]. Si no hay filas se muestra el mensaje.
    """

    pantalla.fill(NEGRO)

    texto_centrado(pantalla, "BUSCAR JUGADOR", FUENTE_TITULO, AMARILLO, 25)

    caja = pygame.Rect(60, 95, VENTANA - 120, 55)
    pygame.draw.rect(pantalla, NEGRO, caja)
    pygame.draw.rect(pantalla, AMARILLO, caja, 3)

    cursor = "|" if (milisegundos // 500) % 2 == 0 else ""
    pantalla.blit(FUENTE.render(texto + cursor, True, BLANCO), (caja.x + 12, caja.y + 15))

    tabla = pygame.Rect(60, 185, VENTANA - 120, 340)
    pygame.draw.rect(pantalla, AMARILLO, tabla, 3)

    if len(filas) == 0:
        if mensaje == "":
            mensaje = "Escribe un apodo y pulsa Enter"
        texto_centrado(pantalla, mensaje, FUENTE, BLANCO, 340)
    else:
        pantalla.blit(FUENTE.render("Nivel", True, AMARILLO), (85, 200))
        pantalla.blit(FUENTE.render("Pos", True, AMARILLO), (200, 200))
        pantalla.blit(FUENTE.render("Apodo", True, AMARILLO), (290, 200))
        titulo = FUENTE.render("Tiempo", True, AMARILLO)
        pantalla.blit(titulo, (575 - titulo.get_width(), 200))

        for i in range(min(8, len(filas))):
            y = 240 + i * 34
            pantalla.blit(FUENTE.render(str(filas[i][0]), True, BLANCO), (100, y))
            pantalla.blit(FUENTE.render(str(filas[i][1]), True, BLANCO), (205, y))
            pantalla.blit(FUENTE.render(filas[i][2], True, BLANCO), (290, y))
            tiempo = FUENTE.render(str(filas[i][3]) + " s", True, BLANCO)
            pantalla.blit(tiempo, (575 - tiempo.get_width(), y))

    texto_centrado(pantalla, "Enter: buscar     Esc: volver al menu", FUENTE_PEQUENA, BLANCO, 615)


# ---------------------------------------------------------------------------
# PANTALLA DEL APODO con los controles
# ---------------------------------------------------------------------------

def dibujar_pantalla_apodo(pantalla, apodo, error, milisegundos):
    """Pide el apodo y muestra los controles y el objetivo del juego."""

    pantalla.fill(NEGRO)

    texto_centrado(pantalla, "DIME TU APODO", FUENTE_TITULO, AMARILLO, 25)

    # Caja donde se ve lo que se escribe
    caja = pygame.Rect(60, 95, VENTANA - 120, 55)
    pygame.draw.rect(pantalla, NEGRO, caja)
    pygame.draw.rect(pantalla, AMARILLO, caja, 3)

    # El "|" parpadea cada medio segundo
    cursor = ""
    if (milisegundos // 500) % 2 == 0:
        cursor = "|"

    pantalla.blit(FUENTE.render(apodo + cursor, True, BLANCO), (caja.x + 12, caja.y + 15))

    if error != "":
        texto_centrado(pantalla, error, FUENTE, BLANCO, 160)

    # Controles
    texto_centrado(pantalla, "CONTROLES", FUENTE, AMARILLO, 210)

    controles = [
        ["Flechas o W A S D", "moverte por el laberinto"],
        ["Z", "deshacer la ultima jugada"],
        ["R", "reiniciar el nivel"],
        ["Esc", "volver al menu"]
    ]

    for i in range(len(controles)):
        y = 250 + i * 32
        pantalla.blit(FUENTE_MEDIA.render(controles[i][0], True, AMARILLO), (70, y))
        pantalla.blit(FUENTE_MEDIA.render(controles[i][1], True, BLANCO), (300, y))

    # Objetivo
    texto_centrado(pantalla, "OBJETIVO", FUENTE, AMARILLO, 395)
    texto_centrado(pantalla, "Recoge la llave y llega a la puerta", FUENTE_MEDIA, BLANCO, 430)
    texto_centrado(pantalla, "Los monstruos te persiguen, no dejes que te atrapen", FUENTE_MEDIA, BLANCO, 460)
    texto_centrado(pantalla, "Tienes " + str(VIDAS_POR_NIVEL) + " vidas por nivel", FUENTE_MEDIA, BLANCO, 490)

    dibujar_boton(pantalla, BOTON_EMPEZAR, "EMPEZAR", AMARILLO, NEGRO)


# ---------------------------------------------------------------------------
# JUEGO
# ---------------------------------------------------------------------------

def dibujar(pantalla, mapa, jugador, monstruos, tiene_llave, nivel, segundos, vidas, mensaje):
    """Dibuja el laberinto, el jugador, los monstruos y los textos."""

    n = len(mapa)
    celda = VENTANA // n

    pantalla.fill((255, 255, 255))

    # Dibujar las celdas del laberinto
    for fila in range(n):
        for columna in range(n):

            rectangulo = pygame.Rect(columna * celda, fila * celda, celda, celda)

            pygame.draw.rect(pantalla, COLORES[mapa[fila][columna]], rectangulo)
            pygame.draw.rect(pantalla, (100, 100, 100), rectangulo, 1)

    # Dibujar a los monstruos (triangulos rojos)
    margen = celda // 5

    for m in monstruos:
        x = m[1] * celda
        y = m[0] * celda

        triangulo = [
            (x + celda // 2, y + margen),              # punta de arriba
            (x + margen, y + celda - margen),          # esquina de abajo a la izquierda
            (x + celda - margen, y + celda - margen)   # esquina de abajo a la derecha
        ]

        pygame.draw.polygon(pantalla, ROJO, triangulo)

    # Dibujar al jugador
    x = jugador[1] * celda + celda // 2
    y = jugador[0] * celda + celda // 2

    pygame.draw.circle(pantalla, AZUL, (x, y), celda // 3)

    # Fila de arriba (es pared): llave, vidas, tiempo y nivel
    y_texto = celda // 2 - 10

    if tiene_llave:
        texto = FUENTE.render("Llave: SI", True, COLORES[2])
    else:
        texto = FUENTE.render("Llave: NO", True, BLANCO)

    pantalla.blit(texto, (10, y_texto))

    texto_vidas = FUENTE.render("Vidas: " + str(vidas), True, (255, 120, 120))
    pantalla.blit(texto_vidas, (150, y_texto))

    texto_tiempo = FUENTE.render("Tiempo: " + str(segundos), True, BLANCO)
    pantalla.blit(texto_tiempo, (290, y_texto))

    texto_nivel = FUENTE.render("Nivel: " + str(nivel), True, BLANCO)
    pantalla.blit(texto_nivel, (n * celda - texto_nivel.get_width() - 10, y_texto))

    # Fila de abajo (es pared): mensaje o ayuda de teclas
    y_abajo = (n - 1) * celda + celda // 2 - 10

    if mensaje != "":
        texto_mensaje = FUENTE.render(mensaje, True, COLORES[2])
    else:
        texto_mensaje = FUENTE.render("Z: deshacer     R: reiniciar     Esc: menu", True, BLANCO)

    pantalla.blit(texto_mensaje, ((VENTANA - texto_mensaje.get_width()) // 2, y_abajo))


def dibujar_panel(pantalla, titulo, color, lineas, botones):
    """
    Dibuja un panel encima del juego (te atrapo, perdiste, ganaste...).
    lineas: lista de textos. botones: lista de [rectangulo, texto].
    """

    fondo = pygame.Rect(40, 150, VENTANA - 80, 330)
    pygame.draw.rect(pantalla, NEGRO, fondo)
    pygame.draw.rect(pantalla, color, fondo, 4)

    texto_centrado(pantalla, titulo, FUENTE_TITULO, color, 175)

    y = 250
    for linea in lineas:
        texto_centrado(pantalla, linea, FUENTE, BLANCO, y)
        y = y + 38

    for boton in botones:
        dibujar_boton(pantalla, boton[0], boton[1])

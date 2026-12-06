# pantallas/sonidos.py
# Música y efectos de sonido con pygame. Si no hay pygame, el juego funciona igual pero sin sonido.

import os                                                # para armar la ruta de la carpeta
from pantallas import comun                              # ahí está la carpeta del juego

CARPETA_SONIDOS = os.path.join(comun.CARPETA, "assets", "sonidos")   # python_juego/assets/sonidos/
prendido = True                                          # True = sonido prendido, False = apagado
cancion_actual = None                                    # canción que está sonando ahora

try:                                                     # intentamos prender pygame...
    import pygame
    pygame.mixer.init()
    pygame_instalado = True
except Exception:                                        # ...si no está instalado o no hay parlantes,
    pygame_instalado = False                             # el juego sigue, pero sin sonido


def tocar_cancion():                                     # toca la canción actual sin parar
    if pygame_instalado and prendido and cancion_actual is not None:
        pygame.mixer.music.load(os.path.join(CARPETA_SONIDOS, cancion_actual))
        pygame.mixer.music.set_volume(0.5)               # volumen a la mitad
        pygame.mixer.music.play(-1)                      # -1 = repetir siempre


def cambiar_musica(cancion):                             # pone otra canción (None = silencio)
    global cancion_actual
    if cancion != cancion_actual:                        # si es la misma, la dejamos sonar sin cortarla
        cancion_actual = cancion
        if pygame_instalado:
            pygame.mixer.music.stop()                    # paramos la canción anterior
        tocar_cancion()                                  # y tocamos la nueva


def tocar_efecto(nombre):                                # sonido corto: "ficha", "victoria", "derrota" o "empate"
    if pygame_instalado and prendido:
        pygame.mixer.Sound(os.path.join(CARPETA_SONIDOS, nombre + ".ogg")).play()   # lo carga y lo toca


def prender_apagar():                                    # botón SONIDO: prende o apaga todo
    global prendido
    prendido = not prendido                              # True pasa a False y False pasa a True
    if pygame_instalado and not prendido:
        pygame.mixer.music.stop()                        # para la música
        pygame.mixer.stop()                              # para los efectos
    tocar_cancion()                                      # si quedó prendido, vuelve la música

# pantallas/comun.py
# Cosas que usan TODAS las pantallas: medidas, carpetas, colores, jugadores y funciones de ayuda.

import os                                                # para armar las rutas de las carpetas
import tkinter as tk                                     # librería para hacer ventanas
import tkinter.font as tkfont                           # para medir cuánto ocupa un texto
from PIL import Image, ImageTk                           # Pillow: abrir y achicar imágenes

# ========== 1. DATOS DEL JUEGO ==========
ANCHO = 1024                                             # ancho de la ventana
ALTO = 650                                               # alto de la ventana

CARPETA_PANTALLAS = os.path.dirname(os.path.abspath(__file__))   # carpeta de este archivo: pantallas/
CARPETA = os.path.dirname(CARPETA_PANTALLAS)                     # una más arriba: python_juego/
CARPETA_IMAGENES = os.path.join(CARPETA, "assets", "imagenes")   # python_juego/assets/imagenes/

CAFE_OSCURO = "#3B2412"                                  # letras de los nombres, "Turno de..." y el ranking
ROJO = "#8B1E1E"                                         # letras de "¡... gana el duelo!"
CREMA = "#F1E2BE"                                        # números del marcador

jugadores = {"X": "", "O": ""}                           # X = Snoopy, O = Barón (los llena la pantalla de nombres)
imagenes_guardadas = {}                                  # Tkinter borra las imágenes que no se guardan


# ========== 2. CARGAR UNA IMAGEN ==========
def cargar_imagen(nombre, ancho, alto, girar=0):         # la achica para que quepa en ancho x alto
    clave = (nombre, ancho, alto, girar)
    if clave in imagenes_guardadas:                      # si ya la cargamos antes, la reutilizamos
        return imagenes_guardadas[clave]

    imagen = Image.open(os.path.join(CARPETA_IMAGENES, nombre)).convert("RGBA")   # la abrimos (con transparencia)
    escala = min(ancho / imagen.width, alto / imagen.height)          # cuánto achicarla sin deformarla
    imagen = imagen.resize((round(imagen.width * escala), round(imagen.height * escala)), Image.LANCZOS)
    if girar != 0:
        imagen = imagen.rotate(girar, expand=True, resample=Image.BICUBIC)   # la inclinamos (solo el periódico)

    foto = ImageTk.PhotoImage(imagen)                    # formato que entiende Tkinter
    imagenes_guardadas[clave] = foto                     # la guardamos para que no se borre
    return foto


def crear_pantalla(ventana, imagen_fondo):               # crea una pantalla nueva con su fondo
    lienzo = tk.Canvas(ventana, width=ANCHO, height=ALTO, highlightthickness=0)   # hoja en blanco, sin borde
    fondo = cargar_imagen(imagen_fondo, ANCHO, ALTO)
    lienzo.create_image(0, 0, image=fondo, anchor="nw")  # pegamos el fondo desde la esquina de arriba a la izquierda
    return lienzo


# ========== 3. AJUSTAR LA LETRA ==========
def ajustar_letra(texto, familia, tamano, ancho_maximo, estilo="bold"):   # achica la letra si el texto no cabe
    letra = tkfont.Font(family=familia, size=-tamano, weight="bold", slant="italic" if "italic" in estilo else "roman")
    while tamano > 10 and letra.measure(texto) > ancho_maximo:   # mientras no quepa...
        tamano = tamano - 1                                    # ...la achicamos 1 píxel
        letra.configure(size=-tamano)
    return (familia, -tamano, estilo)                       # tamaño negativo = en píxeles


# ========== 4. REVISAR CLICS ==========
def zona_tocada(zonas, x, y):                            # ¿en qué botón cayó el clic? (None = en ninguno)
    for nombre in zonas:
        x1, y1, x2, y2 = zonas[nombre]                   # el rectángulo de ese botón
        if x1 <= x <= x2 and y1 <= y <= y2:              # el clic está dentro del rectángulo
            return nombre
    return None


def poner_manito(lienzo, zonas):                         # manito cuando el mouse pasa sobre un botón
    def al_mover(evento):
        if zona_tocada(zonas, evento.x, evento.y) is None:
            lienzo.config(cursor="")                     # flecha normal
        else:
            lienzo.config(cursor="hand2")                # manito
    lienzo.bind("<Motion>", al_mover)                    # se ejecuta cada vez que se mueve el mouse

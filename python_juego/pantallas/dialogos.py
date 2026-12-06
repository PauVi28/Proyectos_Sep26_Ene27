# pantallas/dialogos.py
# Cuadros "¿Deseas...?" con SÍ y NO que aparecen encima de la partida.
# SÍ y NO ya vienen dibujados en la imagen; el código solo pone zonas de clic encima.

from pantallas import comun

CUADROS = {"reiniciar": "confirmar_reiniciar.png",       # imagen de cada cuadro
           "menu": "confirmar_menu_principal.png"}
BOTONES = {"si": (299, 396, 510, 470),                   # zonas de SÍ y NO (iguales en los 2 cuadros)
           "no": (543, 396, 743, 470)}
abierto = None                                           # qué hacer con SÍ (None = no hay cuadro abierto)


def mostrar(lienzo, cuadro, al_si):                      # abre el cuadro; al_si = lo que se hace si dicen SÍ
    global abierto
    velo = comun.cargar_imagen("velo_resultado.png", comun.ANCHO, comun.ALTO)
    lienzo.create_image(0, 0, image=velo, anchor="nw", tags="dialogo")       # oscurece lo de atrás
    imagen = comun.cargar_imagen(CUADROS[cuadro], 560, comun.ALTO)
    lienzo.create_image(comun.ANCHO / 2, comun.ALTO / 2, image=imagen, tags="dialogo")   # el cuadro, al centro
    abierto = al_si


def clic(lienzo, x, y):                                  # clic mientras el cuadro está abierto
    global abierto
    boton = comun.zona_tocada(BOTONES, x, y)
    if boton is not None:                                # los clics fuera de SÍ y NO no hacen nada
        accion = abierto
        lienzo.delete("dialogo")                         # cerramos el cuadro
        abierto = None
        if boton == "si":
            accion()                                     # por ejemplo, empezar otra partida

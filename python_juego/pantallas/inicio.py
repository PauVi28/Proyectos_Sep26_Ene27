# pantallas/inicio.py
# PANTALLA 1: menú principal. Los botones ya están dibujados en el fondo;
# el código solo pone zonas de clic invisibles encima.

from pantallas import comun, sonidos

BOTONES = {"jugar": (659, 333, 965, 400),                # zona de cada botón: (x1, y1, x2, y2)
           "ranking": (683, 403, 972, 458),
           "salir": (697, 463, 965, 525),
           "sonido": (845, 530, 1000, 580)}


def crear(ventana, ir_a):
    lienzo = comun.crear_pantalla(ventana, "pantalla_inicio.png")   # pantalla con su fondo

    def dibujar_sonido():                                # pone la insignia con X si el sonido está apagado
        lienzo.delete("sonido_off")                      # quitamos la X (si estaba)
        if not sonidos.prendido:
            foto = comun.cargar_imagen("boton_sonido_off_inicio.png", 175, 65)
            lienzo.create_image(840, 525, image=foto, anchor="nw", tags="sonido_off")   # la ponemos encima

    def al_clic(evento):                                 # se ejecuta en cada clic
        boton = comun.zona_tocada(BOTONES, evento.x, evento.y)   # ¿qué botón se tocó?
        if boton == "jugar":
            ir_a("nombres")                              # pantalla para escribir los nombres
        elif boton == "ranking":
            ir_a("ranking")
        elif boton == "salir":
            ventana.destroy()                            # cierra el juego
        elif boton == "sonido":
            sonidos.prender_apagar()
            dibujar_sonido()

    lienzo.bind("<Button-1>", al_clic)                   # clic izquierdo -> al_clic
    comun.poner_manito(lienzo, BOTONES)                  # manito sobre los botones
    lienzo.al_mostrar = dibujar_sonido                   # al abrir esta pantalla, revisa la insignia
    return lienzo

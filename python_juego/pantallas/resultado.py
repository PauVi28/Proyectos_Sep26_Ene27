# pantallas/resultado.py
# Resultado de la partida: el periódico aparece encima del tablero, con un velo oscuro detrás.
# Encima del velo solo se ven los botones NUEVA PARTIDA y MENÚ PRINCIPAL.

from pantallas import comun

PERIODICOS = {"X": "resultado_snoopy.png",               # un periódico para cada resultado
              "O": "resultado_baron.png",
              "EMPATE": "resultado_empate.png"}
BOTONES = {"nueva": (311, 539, 476, 608),                # zonas de clic (las mismas que en la partida)
           "menu": (549, 538, 710, 608)}
IMAGENES_BOTONES = {"boton_nueva_partida.png": (312, 537, 479, 610),    # los 2 botones se vuelven a pintar
                    "boton_menu_principal.png": (550, 537, 712, 610)}   # encima del velo: (x1, y1, x2, y2)


def subtitulo(ganador):                                  # frase debajo del periódico
    if ganador == "EMPATE":
        return "¡" + comun.jugadores["X"] + " y " + comun.jugadores["O"] + " empatan!"
    else:
        return "¡" + comun.jugadores[ganador] + " gana el duelo!"


def mostrar(lienzo, ganador):                            # ganador = "X", "O" o "EMPATE"
    velo = comun.cargar_imagen("velo_resultado.png", comun.ANCHO, comun.ALTO)
    lienzo.create_image(0, 0, image=velo, anchor="nw", tags="resultado")     # 1. oscurece el tablero

    for archivo in IMAGENES_BOTONES:                     # 2. los botones otra vez, para que se vean claros
        x1, y1, x2, y2 = IMAGENES_BOTONES[archivo]
        boton = comun.cargar_imagen(archivo, x2 - x1, y2 - y1)
        lienzo.create_image(x1, y1, image=boton, anchor="nw", tags="resultado")

    periodico = comun.cargar_imagen(PERIODICOS[ganador], 470, 470, girar=-3)  # 3. periódico inclinado 3 grados
    lienzo.create_image(512, 268, image=periodico, tags="resultado")

    texto = subtitulo(ganador)                           # 4. frase en rojo y cursiva
    letra = comun.ajustar_letra(texto, "Georgia", 24, 600, "bold italic")
    lienzo.create_text(comun.ANCHO / 2, 522, text=texto, font=letra, fill=comun.ROJO, tags="resultado")


def cerrar(lienzo):                                      # quita el resultado (al empezar otra partida)
    lienzo.delete("resultado")

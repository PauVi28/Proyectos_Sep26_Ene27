# pantallas/partida.py
# PANTALLA 3: el tablero de Tres en Raya.
# La lógica (tablero, turnos, quién ganó, guardar) está en juego.py; aquí solo se DIBUJA y se reciben los clics.

from tkinter import messagebox                           # ventanita de error
import juego
from pantallas import comun, dialogos, marcador, resultado, sonidos

# ========== 1. MEDIDAS (en la ventana de 1024 x 650) ==========
COLUMNAS_X = [374, 508, 643]                             # x del centro de cada columna de nubes
FILAS_Y = [220, 337, 459]                                # y del centro de cada fila de nubes
MEDIA_NUBE_ANCHO = 62                                    # la zona de clic va 62 px a cada lado del centro
MEDIA_NUBE_ALTO = 48                                     # y 48 px arriba y abajo
FICHAS = {"X": "snoopy_ficha.png", "O": "baron_ficha.png"}

BOTONES = {"nueva": (311, 539, 476, 608),                # zona de cada botón: (x1, y1, x2, y2)
           "menu": (549, 538, 710, 608),
           "sonido": (788, 560, 952, 612)}

X_SNOOPY = 155                                           # x de los nombres
X_BARON = 868
X_NUMERO_SNOOPY = 210                                    # x de los números del marcador
X_NUMERO_BARON = 922

PANCARTAS = {"X": ("pancarta_snoopy.png", 313, 27, 397, 122, 451, 114),   # imagen, x, y, ancho, alto,
             "O": ("pancarta_baron.png", 280, 51, 463, 74, 605, 88)}      # y centro del texto (x, y)
EFECTOS_FINAL = {"X": "victoria", "O": "derrota", "EMPATE": "empate"}


def casilla_tocada(x, y):                                # ¿en qué nube cayó el clic? -> (fila, columna) o None
    for fila in range(3):
        for columna in range(3):
            distancia_x = abs(x - COLUMNAS_X[columna])   # qué tan lejos está el clic del centro de la nube
            distancia_y = abs(y - FILAS_Y[fila])         # (abs = sin signo: 5 o -5 dan 5)
            if distancia_x <= MEDIA_NUBE_ANCHO and distancia_y <= MEDIA_NUBE_ALTO:   # cerca del centro
                return (fila, columna)
    return None


def crear(ventana, ir_a):
    lienzo = comun.crear_pantalla(ventana, "pantalla_partida.png")   # pantalla con su fondo
    fase = "jugando"                                     # "jugando", "terminada" (espera 1 segundo) o "resultado"

    # ========== 2. DIBUJAR ==========
    def escribir(x, y, texto, letra, color):             # escribe un texto que se borra en cada actualizar()
        lienzo.create_text(x, y, text=texto, font=letra, fill=color, tags="cambia")

    def poner_imagen(archivo, x, y, ancho, alto, anchor="center"):   # pone una imagen que se borra en cada actualizar()
        foto = comun.cargar_imagen(archivo, ancho, alto)
        lienzo.create_image(x, y, image=foto, anchor=anchor, tags="cambia")

    def actualizar():                                    # borra todo lo que cambia y lo vuelve a dibujar
        lienzo.delete("cambia")

        for fila in range(3):                            # fichas: recorremos la matriz
            for columna in range(3):
                ficha = juego.tablero[fila][columna]
                if ficha != "":
                    poner_imagen(FICHAS[ficha], COLUMNAS_X[columna], FILAS_Y[fila], 100, 80)

        nombre = ("Georgia", -20, "bold")
        escribir(X_SNOOPY, 290, comun.jugadores["X"], nombre, comun.CAFE_OSCURO)
        escribir(X_BARON, 290, comun.jugadores["O"], nombre, comun.CAFE_OSCURO)

        numero = ("Georgia", -28, "bold")
        escribir(X_NUMERO_SNOOPY, 374, marcador.datos["snoopy"], numero, comun.CREMA)   # victorias
        escribir(X_NUMERO_BARON, 374, marcador.datos["baron"], numero, comun.CREMA)
        escribir(X_NUMERO_SNOOPY, 439, marcador.datos["empates"], numero, comun.CREMA)  # empates
        escribir(X_NUMERO_BARON, 439, marcador.datos["empates"], numero, comun.CREMA)

        if not sonidos.prendido:                         # insignia con X encima de la de sonido
            poner_imagen("boton_sonido_off_partida.png", 783, 553, 174, 66, "nw")

        if fase == "jugando":                            # pancarta "Turno de ..."
            turno = juego.turno_actual()
            archivo, x, y, ancho, alto, texto_x, texto_y = PANCARTAS[turno]
            poner_imagen(archivo, x, y, ancho, alto, "nw")
            texto = "Turno de " + comun.jugadores[turno]
            escribir(texto_x, texto_y, texto, comun.ajustar_letra(texto, "Segoe Script", 22, 240), comun.CAFE_OSCURO)

    # ========== 3. ACCIONES ==========
    def empezar():                                       # partida nueva con los mismos jugadores
        nonlocal fase
        fase = "jugando"
        juego.nuevo_juego()
        resultado.cerrar(lienzo)                         # quita el periódico si estaba
        sonidos.cambiar_musica("musica_partida.ogg")
        actualizar()

    def jugar_en(fila, columna):                         # el jugador del turno toca una nube
        turno = juego.turno_actual()
        if juego.poner_ficha(fila, columna) == "ocupada":
            return                                       # nube ocupada: se ignora el clic
        sonidos.tocar_efecto("ficha")
        if juego.gano(turno):
            terminar(turno)                              # ganó quien acaba de jugar
        elif juego.jugadas == 9:
            terminar("EMPATE")                           # tablero lleno y nadie ganó
        else:
            actualizar()

    def terminar(ganador):                               # ganador = "X", "O" o "EMPATE"
        nonlocal fase
        fase = "terminada"
        try:
            juego.guardar_partida(comun.jugadores["X"], comun.jugadores["O"], ganador)
        except OSError:                                  # por ejemplo, si historial.csv está abierto en Excel
            messagebox.showerror("Error al guardar", "No se pudo guardar en historial.csv. Revisa que no esté abierto en Excel.")
        marcador.sumar(ganador)
        sonidos.cambiar_musica(None)
        sonidos.tocar_efecto(EFECTOS_FINAL[ganador])
        actualizar()
        ventana.after(1200, lambda: mostrar_resultado(ganador))   # espera 1.2 segundos sin congelar la ventana

    def mostrar_resultado(ganador):                      # aparece el periódico
        nonlocal fase
        fase = "resultado"
        resultado.mostrar(lienzo, ganador)

    # ========== 4. CLICS Y MOUSE ==========
    def al_clic(evento):
        x = evento.x
        y = evento.y
        if dialogos.abierto is not None:                 # 1. si hay un "¿Deseas...?" abierto, solo se atiende a él
            dialogos.clic(lienzo, x, y)
        elif fase == "resultado":                        # 2. con el periódico: NUEVA PARTIDA o MENÚ
            boton = comun.zona_tocada(resultado.BOTONES, x, y)
            if boton == "nueva":
                empezar()
            elif boton == "menu":
                ir_a("inicio")
        elif fase == "jugando":                          # 3. partida normal: botones o una nube
            boton = comun.zona_tocada(BOTONES, x, y)
            if boton == "nueva":
                dialogos.mostrar(lienzo, "reiniciar", empezar)
            elif boton == "menu":
                dialogos.mostrar(lienzo, "menu", lambda: ir_a("inicio"))
            elif boton == "sonido":
                sonidos.prender_apagar()
                actualizar()
            else:
                casilla = casilla_tocada(x, y)
                if casilla is not None:
                    jugar_en(casilla[0], casilla[1])

    def al_mover(evento):                                # manito solo sobre los botones que funcionan ahora
        if dialogos.abierto is not None:
            zonas = dialogos.BOTONES
        elif fase == "resultado":
            zonas = resultado.BOTONES
        elif fase == "jugando":
            zonas = BOTONES
        else:
            zonas = {}
        if comun.zona_tocada(zonas, evento.x, evento.y) is None:
            lienzo.config(cursor="")
        else:
            lienzo.config(cursor="hand2")

    def al_mostrar():                                    # cada vez que se abre esta pantalla
        marcador.cargar()
        empezar()

    lienzo.bind("<Button-1>", al_clic)                   # clic izquierdo -> al_clic
    lienzo.bind("<Motion>", al_mover)                    # mouse se mueve -> al_mover
    lienzo.al_mostrar = al_mostrar
    return lienzo

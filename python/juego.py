import os
import subprocess
import sys

import pygame

from interfaz import (VENTANA, COLORES, ROJO, TABS, BOTON_CENTRO, BOTON_IZQUIERDA,
                      BOTON_DERECHA, BOTON_JUGAR, BOTON_SALIR, BOTON_EMPEZAR,
                      dibujar, dibujar_menu, dibujar_pantalla_apodo, dibujar_panel,
                      dibujar_busqueda)
from logica import (VIDAS_POR_NIVEL, cargar_nivel, intentar_mover, recoger_llave,
                    quitar_llave_del_mapa, llego_a_la_puerta, crear_estado, mover_monstruos,
                    hay_colision)

# ---------------------------------------------------------------------------
# COMUNICACION PYTHON <-> CSV <-> C++ (Version 1.0)
#
#   Python guarda y CIERRA registros.csv  ->  subprocess.run(motor)  ->  C++ escribe ranking.csv
#   (y busqueda.csv si se pidio)  ->  Python lee esos csv y los muestra en la interfaz.
#
#   registros.csv : apodo,nivel,resultado,tiempo      (lo escribe Python, lo lee C++)
#   ranking.csv   : nivel,posicion,apodo,tiempo       (lo escribe C++, lo lee Python)
#   busqueda.csv  : mismo formato que ranking.csv     (solo las coincidencias)
# ---------------------------------------------------------------------------

CARPETA_PYTHON = os.path.dirname(os.path.abspath(__file__))
CARPETA_CPP = os.path.join(os.path.dirname(CARPETA_PYTHON), "cpp_datos")

RUTA_REGISTROS = os.path.join(CARPETA_PYTHON, "registros.csv")
RUTA_RANKING = os.path.join(CARPETA_PYTHON, "ranking.csv")
RUTA_BUSQUEDA = os.path.join(CARPETA_PYTHON, "busqueda.csv")

NOMBRE_EJECUTABLE = "motor.exe" if sys.platform.startswith("win") else "motor"
RUTA_EJECUTABLE = os.path.join(CARPETA_CPP, NOMBRE_EJECUTABLE)

TIEMPO_MAXIMO = 30   # segundos que se espera al motor antes de darlo por colgado

# Ultimo mensaje de error (para mostrarlo en la interfaz). "" si todo salio bien.
ultimo_error = ""


def compilar_motor():
    """
    Compila el motor de C++ si todavia no existe el ejecutable.
    Se compila con g++ (instalar g++ si no esta).
    Devuelve "" si el ejecutable queda listo, o un mensaje de error.
    """

    if os.path.exists(RUTA_EJECUTABLE):
        return ""

    comando = ["g++", "-std=c++17", "-O2", "main.cpp", "ranking.cpp", "-o", NOMBRE_EJECUTABLE]

    try:
        subprocess.run(comando, cwd=CARPETA_CPP, capture_output=True, text=True, timeout=120, check=True)
    except (OSError, subprocess.SubprocessError):
        pass

    if os.path.exists(RUTA_EJECUTABLE):
        return ""

    return "No se pudo compilar el motor C++ (instala g++)"


def _leer_resumen(salida):
    """Convierte las lineas 'CLAVE a=1 b=2' que imprime C++ en un diccionario."""

    datos = {}

    for linea in salida.splitlines():
        partes = linea.split()

        if len(partes) < 2:
            continue

        for par in partes[1:]:
            if "=" in par:
                clave, valor = par.split("=", 1)
                if valor.lstrip("-").isdigit():
                    datos[partes[0].lower() + "_" + clave] = int(valor)

    return datos


def ejecutar_motor(apodo_buscado=None):
    """
    Invoca al ejecutable de C++ con subprocess.run().
    Si apodo_buscado no es None, C++ tambien escribe busqueda.csv.
    Devuelve (ok, mensaje, resumen). Ademas guarda el mensaje en ultimo_error.
    """

    global ultimo_error

    ultimo_error = compilar_motor()
    if ultimo_error != "":
        return False, ultimo_error, {}

    if not os.path.exists(RUTA_REGISTROS):
        # Sin registros todavia: se crea el archivo solo con el encabezado
        with open(RUTA_REGISTROS, "w", encoding="utf-8") as archivo:
            archivo.write("apodo,nivel,resultado,tiempo\n")

    comando = [RUTA_EJECUTABLE, RUTA_REGISTROS, RUTA_RANKING, "--algo", "insercion"]

    if apodo_buscado is not None:
        comando += ["--buscar", apodo_buscado, RUTA_BUSQUEDA]

    try:
        resultado = subprocess.run(comando, capture_output=True, text=True,
                                   timeout=TIEMPO_MAXIMO, check=False)
    except subprocess.TimeoutExpired:
        ultimo_error = "El motor C++ tardo demasiado"
        return False, ultimo_error, {}
    except OSError as error:
        ultimo_error = "No se pudo ejecutar el motor C++: " + str(error)
        return False, ultimo_error, {}

    if resultado.returncode != 0:
        detalle = resultado.stderr.strip() or "codigo " + str(resultado.returncode)
        ultimo_error = "El motor C++ fallo: " + detalle
        return False, ultimo_error, {}

    ultimo_error = ""
    return True, "", _leer_resumen(resultado.stdout)


def leer_csv_resultados(ruta):
    """
    Lee ranking.csv o busqueda.csv generado por C++.
    Devuelve una lista [[nivel, posicion, apodo, tiempo], ...].
    Archivo inexistente, vacio, solo con encabezado o con lineas malas -> lista vacia / se ignoran.
    """

    filas = []

    if not os.path.exists(ruta):
        return filas

    with open(ruta, "r", encoding="utf-8") as archivo:
        lineas = archivo.readlines()

    for numero, linea in enumerate(lineas):
        linea = linea.strip()

        if linea == "":
            continue

        datos = linea.split(",")

        if len(datos) != 4:
            continue

        nivel, posicion, apodo, tiempo = [d.strip() for d in datos]

        # El encabezado (nivel,posicion,...) no tiene numeros y se descarta aqui
        if not (nivel.isdigit() and posicion.isdigit() and tiempo.isdigit()) or apodo == "":
            continue

        filas.append([int(nivel), int(posicion), apodo, int(tiempo)])

    return filas


def buscar_jugador(apodo):
    """
    Pide a C++ buscar un apodo en el ranking.
    Devuelve (filas, mensaje). filas = [[nivel, posicion, apodo, tiempo], ...].
    Si no hay coincidencias, filas es [] y el mensaje lo explica.
    """

    apodo = apodo.strip()

    if apodo == "":
        return [], "Escribe un apodo para buscar"

    if "," in apodo:
        return [], "El apodo no puede tener comas"

    # Si quedo un busqueda.csv viejo, se borra para no mostrar datos de otra busqueda
    if os.path.exists(RUTA_BUSQUEDA):
        os.remove(RUTA_BUSQUEDA)

    ok, mensaje, _ = ejecutar_motor(apodo)

    if not ok:
        return [], mensaje

    filas = leer_csv_resultados(RUTA_BUSQUEDA)

    if len(filas) == 0:
        return [], "Sin coincidencias para '" + apodo + "'"

    return filas, ""


# ---------------------------------------------------------------------------
# Historial de partidas: guardar en registros.csv y pedir el ranking
# ---------------------------------------------------------------------------

ENCABEZADO = "apodo,nivel,resultado,tiempo\n"


def validar_apodo(apodo):
    """
    Revisa las reglas del apodo: no vacio, maximo 20 caracteres y sin comas.
    Devuelve "" si es valido, o el mensaje de error si no lo es.
    """

    apodo = apodo.strip()

    if apodo == "":
        return "El apodo no puede estar vacio"

    if "," in apodo:
        return "El apodo no puede tener comas"

    # El programa de C++ guarda el apodo en 20 bytes; una letra con tilde ocupa 2.
    if len(apodo.encode("utf-8")) > 20:
        return "Maximo 20 caracteres"

    return ""


def guardar_partida(apodo, nivel, resultado, tiempo):
    """
    1) Agrega una linea a registros.csv y lo CIERRA (para que C++ lo vea completo).
    2) Invoca al motor de C++ con subprocess.run() para regenerar ranking.csv.
    Si el archivo no existe se crea con encabezado.
    El tiempo minimo que se guarda es 1 segundo (C++ pide un entero positivo).
    """

    if tiempo < 1:
        tiempo = 1

    linea = apodo + "," + str(nivel) + "," + resultado + "," + str(tiempo) + "\n"

    necesita_salto = False
    existe = os.path.exists(RUTA_REGISTROS) and os.path.getsize(RUTA_REGISTROS) > 0

    if existe:
        with open(RUTA_REGISTROS, "r", encoding="utf-8") as archivo:
            texto = archivo.read()

        if texto[-1] != "\n":
            necesita_salto = True

    with open(RUTA_REGISTROS, "a", encoding="utf-8") as archivo:
        if not existe:
            archivo.write(ENCABEZADO)

        if necesita_salto:
            archivo.write("\n")

        archivo.write(linea)
    # al salir del "with" el archivo queda cerrado

    # Python -> C++
    ejecutar_motor()


def obtener_ranking(nivel):
    """
    Ranking de un nivel para el menu: [[apodo, tiempo], ...] del MENOR al MAYOR tiempo.
    Lo calculo C++ (ranking.csv). Si el archivo no existe todavia, se pide al motor.
    Si el motor falla o no hay victorias, devuelve [].
    """

    if not os.path.exists(RUTA_RANKING):
        ejecutar_motor()

    ranking = []

    for fila in leer_csv_resultados(RUTA_RANKING):
        if fila[0] == nivel:
            ranking.append([fila[2], fila[3]])

    return ranking


def mejor_tiempo(nivel):
    """Record del nivel (primer puesto del ranking de C++), o None si no hay victorias."""

    ranking = obtener_ranking(nivel)

    if len(ranking) == 0:
        return None

    return ranking[0][1]


# Inicializar Pygame
pygame.init()

# Musica de fondo: suena de principio a fin, en bucle, en todas las pantallas.
# Si el computador no tiene audio, el juego sigue funcionando sin musica.
try:
    pygame.mixer.init()
    ruta_musica = os.path.join(os.path.dirname(os.path.abspath(__file__)), "musica.wav")
    pygame.mixer.music.load(ruta_musica)
    pygame.mixer.music.set_volume(0.5)
    pygame.mixer.music.play(-1)      # -1 = se repite sin parar
except (pygame.error, FileNotFoundError):
    pass

# Configurar ventana
pantalla = pygame.display.set_mode((VENTANA, VENTANA))

pygame.display.set_caption("Laberinto de la Llave")

# Configurar reloj
reloj = pygame.time.Clock()

# Direcciones del movimiento
TECLAS = {
    pygame.K_UP: (-1, 0),
    pygame.K_DOWN: (1, 0),
    pygame.K_LEFT: (0, -1),
    pygame.K_RIGHT: (0, 1),
    pygame.K_w: (-1, 0),
    pygame.K_s: (1, 0),
    pygame.K_a: (0, -1),
    pygame.K_d: (0, 1)
}

NIVEL_FINAL = 3
TECLAS_NIVEL = [pygame.K_1, pygame.K_2, pygame.K_3]       # cambian el ranking del menu
TECLAS_CONFIRMAR = [pygame.K_RETURN, pygame.K_SPACE]


def tecla_pulsada(evento, teclas):
    """True si el evento es que se apreto alguna de las teclas de la lista."""

    return evento.type == pygame.KEYDOWN and evento.key in teclas


def clic_en(evento, boton):
    """True si el evento es un clic izquierdo del mouse dentro del boton."""

    return evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1 and boton.collidepoint(evento.pos)


def preparar_nivel(numero):
    """
    Carga el nivel y deja todo en su estado inicial:
    tiene_llave = False, pila vacia y cronometro en 0.
    """

    mapa, jugador, monstruos = cargar_nivel(numero)
    tiene_llave = False
    pila = []
    inicio = pygame.time.get_ticks()   # momento en que empieza el nivel (milisegundos)

    return mapa, jugador, monstruos, tiene_llave, pila, inicio


# ---------------------------------------------------------------------------
# Variables del juego
# ---------------------------------------------------------------------------

# estado = la pantalla en la que esta el programa:
#   "menu"            menu principal con el ranking
#   "buscar"          busca un jugador en el ranking (lo hace C++)
#   "apodo"           pide el apodo y muestra los controles
#   "jugando"         se esta jugando un nivel
#   "atrapado"        un monstruo lo atrapo: perdio una vida (todavia le quedan)
#   "nivel_completo"  gano el nivel y pasa al siguiente
#   "game_over"       se quedo sin vidas
#   "final"           gano el ultimo nivel
estado = "menu"

apodo = ""
error_apodo = ""

# Ranking del menu
nivel_ranking = 1
ranking = obtener_ranking(nivel_ranking)

# Busqueda de jugadores
texto_busqueda = ""
filas_busqueda = []
mensaje_busqueda = ""

# Partida
nivel = 1
vidas = VIDAS_POR_NIVEL
mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)

segundos = 0          # segundos que lleva el nivel
mensaje = ""          # aviso que se ve en la fila de abajo del tablero
record = None         # mejor tiempo de las partidas ganadas del nivel

# Ciclo principal del juego
ejecutando = True

while ejecutando:

    # El tiempo solo corre mientras se esta jugando
    if estado == "jugando":
        segundos = (pygame.time.get_ticks() - inicio) // 1000

    for evento in pygame.event.get():

        if evento.type == pygame.QUIT:
            ejecutando = False

        # ------------------------- MENU PRINCIPAL -------------------------
        elif estado == "menu":

            # Cambiar el nivel del ranking
            for i in range(3):
                if tecla_pulsada(evento, [TECLAS_NIVEL[i]]) or clic_en(evento, TABS[i]):
                    nivel_ranking = i + 1
                    ranking = obtener_ranking(nivel_ranking)

            if tecla_pulsada(evento, [pygame.K_f]):
                texto_busqueda = ""
                filas_busqueda = []
                mensaje_busqueda = ""
                estado = "buscar"

            elif tecla_pulsada(evento, [pygame.K_RETURN]) or clic_en(evento, BOTON_JUGAR):
                error_apodo = ""
                estado = "apodo"

            elif tecla_pulsada(evento, [pygame.K_ESCAPE]) or clic_en(evento, BOTON_SALIR):
                ejecutando = False

        # ------------------------- BUSCAR JUGADOR -------------------------
        elif estado == "buscar":

            if tecla_pulsada(evento, [pygame.K_ESCAPE]):
                ranking = obtener_ranking(nivel_ranking)
                estado = "menu"

            elif tecla_pulsada(evento, [pygame.K_RETURN]):
                # Python -> subprocess -> C++ escribe busqueda.csv -> Python lo lee
                filas_busqueda, mensaje_busqueda = buscar_jugador(texto_busqueda)

            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_BACKSPACE:
                    texto_busqueda = texto_busqueda[:-1]
                elif len(texto_busqueda) < 20 and evento.unicode != "" and evento.unicode.isprintable():
                    texto_busqueda = texto_busqueda + evento.unicode

        # ------------------------- PANTALLA DEL APODO -------------------------
        elif estado == "apodo":

            if tecla_pulsada(evento, [pygame.K_ESCAPE]):
                ranking = obtener_ranking(nivel_ranking)
                estado = "menu"

            elif tecla_pulsada(evento, [pygame.K_RETURN]) or clic_en(evento, BOTON_EMPEZAR):

                # Si el apodo no es valido se muestra el error y se vuelve a pedir
                error_apodo = validar_apodo(apodo)

                if error_apodo == "":
                    apodo = apodo.strip()
                    nivel = 1
                    vidas = VIDAS_POR_NIVEL
                    mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)
                    segundos = 0
                    mensaje = ""
                    estado = "jugando"

            elif evento.type == pygame.KEYDOWN:

                if evento.key == pygame.K_BACKSPACE:
                    apodo = apodo[:-1]
                    error_apodo = ""

                elif len(apodo) < 20 and evento.unicode != "":
                    if evento.unicode.isprintable():
                        apodo = apodo + evento.unicode
                        error_apodo = ""

        # ------------------------- JUGANDO -------------------------
        elif estado == "jugando":

            if evento.type == pygame.KEYDOWN:

                # Esc: volver al menu (la partida no se guarda)
                if evento.key == pygame.K_ESCAPE:
                    ranking = obtener_ranking(nivel_ranking)
                    estado = "menu"

                # R: reiniciar el nivel actual
                elif evento.key == pygame.K_r:
                    mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)
                    vidas = VIDAS_POR_NIVEL
                    segundos = 0
                    mensaje = "Nivel reiniciado"

                # Z: deshacer la ultima jugada (pop de la pila)
                elif evento.key == pygame.K_z:

                    if len(pila) == 0:
                        mensaje = "No hay jugadas para deshacer"
                    else:
                        estado_guardado = pila.pop()
                        mapa = estado_guardado["mapa"]
                        jugador = estado_guardado["jugador"]
                        tiene_llave = estado_guardado["tiene_llave"]
                        monstruos = estado_guardado["monstruos"]
                        mensaje = "Jugada deshecha"

                # Teclas de movimiento: se ejecuta el turno
                elif evento.key in TECLAS:

                    # (2) Validar la jugada. Un rechazo no consume turno.
                    nueva_posicion, mensaje = intentar_mover(mapa, jugador, TECLAS[evento.key], tiene_llave)

                    if nueva_posicion is not None:

                        # (3) push(S): guardar el estado ANTES de mover
                        pila.append(crear_estado(mapa, jugador, tiene_llave, monstruos))

                        jugador_antes = jugador
                        monstruos_antes = []
                        for m in monstruos:
                            monstruos_antes.append(m[:])

                        # (4) Mover al jugador; si pisa la llave, la recoge
                        jugador = nueva_posicion
                        tiene_llave = recoger_llave(mapa, jugador, tiene_llave)

                        if llego_a_la_puerta(mapa, jugador, tiene_llave):

                            # Gano el nivel: se guarda en el historial
                            guardar_partida(apodo, nivel, "VICTORIA", segundos)
                            record = mejor_tiempo(nivel)

                            if nivel < NIVEL_FINAL:
                                estado = "nivel_completo"
                            else:
                                estado = "final"

                        else:
                            # (5) BFS: cada monstruo avanza una casilla hacia el jugador
                            monstruos = mover_monstruos(mapa, monstruos, jugador)

                            # (6) Colision: si un monstruo lo alcanza, pierde una vida
                            if hay_colision(jugador_antes, jugador, monstruos_antes, monstruos):
                                vidas = vidas - 1

                                if vidas > 0:
                                    estado = "atrapado"
                                else:
                                    # Sin vidas: derrota. Se guarda en el historial
                                    guardar_partida(apodo, nivel, "DERROTA", segundos)
                                    record = mejor_tiempo(nivel)
                                    estado = "game_over"

        # ------------------------- PERDIO UNA VIDA -------------------------
        elif estado == "atrapado":

            if tecla_pulsada(evento, TECLAS_CONFIRMAR) or clic_en(evento, BOTON_CENTRO):
                # El jugador y los monstruos vuelven al inicio del nivel,
                # pero la LLAVE se mantiene si ya la habia recogido y el tiempo sigue contando
                tenia_llave = tiene_llave

                mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)

                if tenia_llave:
                    tiene_llave = True
                    quitar_llave_del_mapa(mapa)

                inicio = pygame.time.get_ticks() - segundos * 1000
                mensaje = ""
                estado = "jugando"

        # ------------------------- GANO EL NIVEL -------------------------
        elif estado == "nivel_completo":

            if tecla_pulsada(evento, TECLAS_CONFIRMAR) or clic_en(evento, BOTON_CENTRO):
                nivel = nivel + 1
                vidas = VIDAS_POR_NIVEL
                mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)
                segundos = 0
                mensaje = ""
                estado = "jugando"

        # ------------------------- SE QUEDO SIN VIDAS / GANO TODO -------------------------
        elif estado == "game_over" or estado == "final":

            # Boton de la izquierda: reiniciar TODO el juego desde el nivel 1
            if tecla_pulsada(evento, [pygame.K_RETURN, pygame.K_r]) or clic_en(evento, BOTON_IZQUIERDA):
                nivel = 1
                vidas = VIDAS_POR_NIVEL
                mapa, jugador, monstruos, tiene_llave, pila, inicio = preparar_nivel(nivel)
                segundos = 0
                mensaje = ""
                estado = "jugando"

            # Boton de la derecha: volver al menu principal
            elif tecla_pulsada(evento, [pygame.K_ESCAPE]) or clic_en(evento, BOTON_DERECHA):
                ranking = obtener_ranking(nivel_ranking)
                estado = "menu"

    # ---------------------------------------------------------------------
    # Dibujar la pantalla que corresponda
    # ---------------------------------------------------------------------
    if estado == "menu":
        dibujar_menu(pantalla, nivel_ranking, ranking, ultimo_error)

    elif estado == "buscar":
        dibujar_busqueda(pantalla, texto_busqueda, filas_busqueda, mensaje_busqueda, pygame.time.get_ticks())

    elif estado == "apodo":
        dibujar_pantalla_apodo(pantalla, apodo, error_apodo, pygame.time.get_ticks())

    else:
        # Primero el tablero y encima el panel de cada estado
        dibujar(pantalla, mapa, jugador, monstruos, tiene_llave, nivel, segundos, vidas, mensaje)

        # Texto del record para los paneles de victoria
        linea_record = ""
        if record is not None:
            if record == segundos:
                linea_record = "NUEVO RECORD!"
            else:
                linea_record = "Record del nivel: " + str(record) + " s"

        if estado == "atrapado":
            if vidas == 1:
                linea_vidas = "Te queda 1 vida"
            else:
                linea_vidas = "Te quedan " + str(vidas) + " vidas"

            if tiene_llave:
                linea_nivel = "Vuelves al inicio y conservas la llave"
            else:
                linea_nivel = "Vuelves al inicio del nivel " + str(nivel)

            lineas = [linea_vidas, linea_nivel, "Tiempo: " + str(segundos) + " s"]
            dibujar_panel(pantalla, "EL MONSTRUO TE ATRAPO", ROJO, lineas, [[BOTON_CENTRO, "CONTINUAR"]])

        elif estado == "nivel_completo":
            lineas = ["Pasas al nivel " + str(nivel + 1), "Tiempo: " + str(segundos) + " s"]
            if linea_record != "":
                lineas.append(linea_record)

            dibujar_panel(pantalla, "GANASTE!", COLORES[2], lineas, [[BOTON_CENTRO, "SIGUIENTE NIVEL"]])

        elif estado == "game_over":
            lineas = ["El monstruo te atrapo", "Te quedaste sin vidas en el nivel " + str(nivel), "Reiniciar empieza desde el nivel 1"]
            dibujar_panel(pantalla, "PERDISTE", ROJO, lineas,
                          [[BOTON_IZQUIERDA, "REINICIAR JUEGO"], [BOTON_DERECHA, "MENU PRINCIPAL"]])

        elif estado == "final":
            lineas = ["Superaste los " + str(NIVEL_FINAL) + " niveles", "Tiempo del nivel " + str(NIVEL_FINAL) + ": " + str(segundos) + " s"]
            if linea_record != "":
                lineas.append(linea_record)

            dibujar_panel(pantalla, "COMPLETASTE EL JUEGO!", COLORES[2], lineas,
                          [[BOTON_IZQUIERDA, "JUGAR DE NUEVO"], [BOTON_DERECHA, "MENU PRINCIPAL"]])

    pygame.display.flip()
    reloj.tick(30)

# Cerrar Pygame
pygame.quit()

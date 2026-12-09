# PROYECTO INTEGRADOR JUEGO LABERINTO  equipo 4  (Pablo Guzman   Andres Simba  Kenneth  Viteri)
# Responsable: Equipo 4
# Archivo: logica.py
# Descripcion: matrices de los niveles, validacion de jugadas, pila para deshacer,
#              persecucion de los monstruos (BFS con cola) y colisiones.
#
# Representacion (Fase 2):
#   Mapa M: matriz con 0 = pasillo, 1 = pared, 2 = llave, 3 = puerta.
#   Posiciones: vectores [fila, columna]. Un movimiento es una suma de vectores: p' = p + d.

# Desplazamientos: arriba, abajo, izquierda, derecha
MOVIMIENTOS = [[-1, 0], [1, 0], [0, -1], [0, 1]]

# Vidas con las que empieza el jugador en cada nivel
VIDAS_POR_NIVEL = 3

# ---------------------------------------------------------------------------
# Los tres niveles (Figura 1 de la Fase 2)
# ---------------------------------------------------------------------------

NIVEL_1 = {
    "mapa": [
        [1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 1, 2, 1],
        [1, 0, 1, 0, 1, 0, 1],
        [1, 0, 1, 0, 0, 0, 1],
        [1, 0, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 3],
        [1, 1, 1, 1, 1, 1, 1]
    ],
    "jugador": [1, 1],
    "monstruos": [[5, 5]]
}

NIVEL_2 = {
    "mapa": [
        [1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 1, 0, 0, 2, 1],
        [1, 0, 1, 0, 1, 0, 1, 1, 1],
        [1, 0, 1, 0, 0, 0, 0, 0, 1],
        [1, 0, 1, 1, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 1],
        [1, 1, 1, 1, 1, 0, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 3],
        [1, 1, 1, 1, 1, 1, 1, 1, 1]
    ],
    "jugador": [1, 1],
    "monstruos": [[5, 1], [5, 5]]
}

NIVEL_3 = {
    "mapa": [
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 0, 2, 1],
        [1, 0, 1, 1, 1, 0, 1, 0, 1, 1, 1],
        [1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1],
        [1, 0, 1, 0, 1, 1, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 1],
        [1, 1, 1, 0, 1, 0, 1, 0, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 1, 0, 0, 0, 1],
        [1, 0, 1, 1, 1, 1, 1, 1, 1, 0, 1],
        [1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 3],
        [1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1]
    ],
    "jugador": [1, 1],
    "monstruos": [[9, 1], [9, 7], [9, 9]]
}

NIVELES = [NIVEL_1, NIVEL_2, NIVEL_3]


def cargar_nivel(numero):
    """
    Devuelve una COPIA del mapa, la posicion del jugador y la lista de monstruos
    del nivel indicado (1, 2 o 3). Se copian para no modificar los datos originales.
    """

    nivel = NIVELES[numero - 1]

    mapa = []
    for fila in nivel["mapa"]:
        mapa.append(fila[:])

    jugador = nivel["jugador"][:]

    monstruos = []
    for m in nivel["monstruos"]:
        monstruos.append(m[:])

    return mapa, jugador, monstruos


def dentro_del_mapa(mapa, fila, columna):
    """Devuelve True si la casilla esta dentro de la matriz."""

    if fila < 0 or fila >= len(mapa):
        return False

    if columna < 0 or columna >= len(mapa[0]):
        return False

    return True


# ---------------------------------------------------------------------------
# Jugador
# ---------------------------------------------------------------------------

def intentar_mover(mapa, jugador, direccion, tiene_llave):
    """
    Calcula p' = p + d y valida la jugada.
    Devuelve (nueva_posicion, mensaje).
    Si la jugada se rechaza, nueva_posicion es None y el mensaje explica por que.
    Un rechazo NO consume turno.
    """

    nueva_fila = jugador[0] + direccion[0]
    nueva_columna = jugador[1] + direccion[1]

    # Fuera del mapa
    if not dentro_del_mapa(mapa, nueva_fila, nueva_columna):
        return None, "No puedes salir del mapa"

    casilla = mapa[nueva_fila][nueva_columna]

    # Pared
    if casilla == 1:
        return None, "Hay una pared"

    # La puerta (3) solo se cruza con la llave
    if casilla == 3 and tiene_llave == False:
        return None, "Necesitas la llave"

    return [nueva_fila, nueva_columna], ""


def recoger_llave(mapa, jugador, tiene_llave):
    """
    Si el jugador esta sobre la llave (2), la recoge:
    la casilla pasa a ser pasillo (0) y tiene_llave pasa a True.
    """

    if mapa[jugador[0]][jugador[1]] == 2:
        mapa[jugador[0]][jugador[1]] = 0
        tiene_llave = True

    return tiene_llave


def quitar_llave_del_mapa(mapa):
    """
    Cambia la llave (2) por pasillo (0). Se usa cuando el jugador ya tenia la llave
    y el nivel se vuelve a cargar: la llave se mantiene y no hay que recogerla otra vez.
    """

    for fila in range(len(mapa)):
        for columna in range(len(mapa[0])):
            if mapa[fila][columna] == 2:
                mapa[fila][columna] = 0


def llego_a_la_puerta(mapa, jugador, tiene_llave):
    """Victoria: el jugador esta sobre la puerta (3) y tiene la llave."""

    return mapa[jugador[0]][jugador[1]] == 3 and tiene_llave == True


# ---------------------------------------------------------------------------
# Pila para deshacer
# ---------------------------------------------------------------------------

def crear_estado(mapa, jugador, tiene_llave, monstruos):
    """
    Crea el estado S = (mapa, jugador, llave, monstruos).
    Tambien guarda una copia del mapa para poder devolver la llave a su casilla.
    Todo se COPIA, asi el estado guardado no cambia cuando el juego sigue.
    La pila es una lista: push = append, pop = pop (ultimo en entrar, primero en salir).
    """

    mapa_copia = []
    for fila in mapa:
        mapa_copia.append(fila[:])

    monstruos_copia = []
    for m in monstruos:
        monstruos_copia.append(m[:])

    estado = {
        "mapa": mapa_copia,
        "jugador": jugador[:],
        "tiene_llave": tiene_llave,
        "monstruos": monstruos_copia
    }

    return estado


# ---------------------------------------------------------------------------
# Monstruos: persecucion con BFS
# ---------------------------------------------------------------------------

def paso_bfs(mapa, origen, destino):
    """
    Busqueda en anchura (BFS) con una COLA desde el monstruo (origen) hasta el
    jugador (destino). Devuelve la SIGUIENTE casilla del camino mas corto.
    Si no hay camino, el monstruo se queda donde esta.
    Los monstruos no atraviesan paredes (1).
    """

    if origen == destino:
        return origen[:]

    filas = len(mapa)
    columnas = len(mapa[0])

    # visitado[f][c]: ya se reviso esa casilla
    # anterior[f][c]: de que casilla se llego a ella (sirve para reconstruir el camino)
    visitado = []
    anterior = []
    for f in range(filas):
        visitado.append([False] * columnas)
        anterior.append([None] * columnas)

    cola = [origen]
    visitado[origen[0]][origen[1]] = True

    while len(cola) > 0:
        actual = cola.pop(0)      # sacar el primero de la cola (primero en entrar, primero en salir)

        if actual == destino:
            break

        for mov in MOVIMIENTOS:
            nueva_fila = actual[0] + mov[0]
            nueva_columna = actual[1] + mov[1]

            if dentro_del_mapa(mapa, nueva_fila, nueva_columna):
                if mapa[nueva_fila][nueva_columna] != 1 and visitado[nueva_fila][nueva_columna] == False:
                    visitado[nueva_fila][nueva_columna] = True
                    anterior[nueva_fila][nueva_columna] = actual
                    cola.append([nueva_fila, nueva_columna])

    # No se llego al jugador: no hay camino
    if visitado[destino[0]][destino[1]] == False:
        return origen[:]

    # Retroceder desde el jugador hasta la casilla que sigue al monstruo
    casilla = destino
    while anterior[casilla[0]][casilla[1]] != origen:
        casilla = anterior[casilla[0]][casilla[1]]

    return casilla[:]


def mover_monstruos(mapa, monstruos, jugador):
    """Cada monstruo avanza UNA casilla por el camino mas corto hacia el jugador."""

    nuevos = []

    for m in monstruos:
        nuevos.append(paso_bfs(mapa, m, jugador))

    return nuevos


# ---------------------------------------------------------------------------
# Colisiones
# ---------------------------------------------------------------------------

def hay_colision(jugador_antes, jugador, monstruos_antes, monstruos):
    """
    Revisa si el jugador perdio una vida en este turno. Devuelve True si un monstruo
    lo toca (p - m = 0) o si se cruzan intercambiando casillas; False si no paso nada.
    """

    for i in range(len(monstruos)):

        if monstruos[i] == jugador:
            return True

        # Intercambio: el monstruo llega a donde estaba el jugador y el jugador a donde estaba el monstruo
        if monstruos[i] == jugador_antes and monstruos_antes[i] == jugador:
            return True

    return False

# Batalla Naval

Juego de Batalla Naval en Python con ventana gráfica (tkinter) y sonido. Se puede jugar en **modo local** (jugador contra la CPU) o en **modo en red** entre dos computadoras (sockets TCP). El menú y la conexión (IP y puerto) se manejan por terminal; la partida se ve en una ventana.

**Equipo:** César Alcocer, Víctor Páez y José Cañizares.

## Estado del proyecto

| Parte | Estado |
|---|---|
| Lógica del juego (`game_logic.py`) | Lista |
| Modo local contra la CPU | Listo |
| Modo en red (`server.py`, `client.py`) | Listo |
| Interfaz gráfica (`interfaz.py`) | Lista |
| Emoji de fuego al dañar un barco | Listo |
| Sonidos (agua al fallar, explosión al acertar) y música (`sonidos.py`) | Listos |

## Cómo ejecutarlo

Requiere Python 3.6 o superior con **tkinter**.

- Windows y Mac: viene con Python (en Windows, al instalar desde python.org marca "tcl/tk and IDLE").
- Linux (Debian/Ubuntu): `sudo apt install python3-tk`

```
python Archivos/juego.py
```

Los archivos `musica_menu.mp3` y `musica_batalla.mp3` deben estar en la misma carpeta que `juego.py` (o en una subcarpeta `musica/`). Si faltan, el juego funciona igual pero sin música.

Menú:

| Nombre del Jugador ||
|---|---|
1. Modo local (contra la CPU)
2. Modo en red: crear partida (Jugador 1). Se muestra tu IP y el puerto (por defecto 5000).
3. Modo en red: unirse a partida (Jugador 2). Escribe la IP del Jugador 1 y el puerto.
4. Salir

Las dos computadoras deben estar en la misma red y el puerto no debe estar bloqueado por el firewall.

## Cómo se juega

- Cada jugador tiene una flota de 5 barcos: Portaaviones (5 casillas), Acorazado (4), Crucero (3), Submarino (3) y Destructor (2).
- Colocas tu flota con clic (tecla **R** para rotar), con **Deshacer**, **Al azar** y **¡Listo!** para empezar.
- En tu turno haces clic en el tablero rival. Si aciertas, el barco muestra fuego y suena una explosión; si fallas, suena agua.
- Gana quien hunda primero toda la flota del rival.

## Estructura del repositorio

```
Archivos/
├── client.py           Servidor del modo en red (Jugador 1)
├── crear_ejecatuble.py Ayuda a crear el ejecutable del juego (.exe y contiene todo)
├── game_logic.py       Reglas del juego (tableros, disparos, CPU, conexión)
├── inicio.py           Interfaz de inicio del ejecutable
├── interfaz.py         Ventana del juego (tkinter)
├── juego.py            Punto de entrada: menú por terminal
├── sonidos.py          Efectos de sonido y música
├── musica_batalla.mp3  Musica al estar jugando (Disparos)
├── musica_menu.mp3     Musica al estar posicionadno los barcos
├── server.py           Cliente del modo en red (Jugador 2)
└── sonidos.py          Efectos de sonido y música
Diagramas/              Diagramas arquitectónico y funcional
Pruebas/                Pruebas de cada parte de game_logic.py
BITACORA_CONFLICTOS.md
LICENSE
README.md
```

## Declaración de autoría

| Archivo | Autor(es) |
|---|---|
| `game_logic.py`, `juego.py` | José Cañizares, con Claude (Anthropic) |
| `interfaz.py`, `sonidos.py` | Víctor Paez, con Claude (optimización, interfaz y sonido) |
| `server.py` y `client.py` | César Alcocer |
| Diagramas | Hechos entre todos; el borrador del funcional con ayuda de Claude |
| README, LICENSE, bitácora | José Cañizares |

## Licencia

Este proyecto se distribuye bajo la licencia **MIT** (ver el archivo `LICENSE`).

## Librerías utilizadas y sus licencias

Solo se usa la biblioteca estándar de Python (licencia PSF). No se instala nada de terceros.

| Librería | Para qué se usa |
|---|---|
| `tkinter` | Ventana del juego |
| `socket`, `json` | Conexión TCP y mensajes del modo en red |
| `random`, `string` | Flota al azar, disparos de la CPU, letras del tablero |
| `threading`, `queue` | Recibir mensajes de red sin congelar la ventana |
| `wave`, `array`, `math` | Generar los efectos de sonido por código |
| `subprocess` | Llamar al reproductor de audio del sistema (winsound, afplay, paplay, aplay, ffplay, según el sistema) |

## Créditos

**Código de terceros:** ninguno, aparte de lo generado con IA (abajo).

**Uso de inteligencia artificial:** se usó Claude (Anthropic) para:

- Creación por partes del código, junto con comentarios y explicación de su función. 
- Explicar la lógica en lecciones y guiar su reescritura, probar el modo en red y preparar borradores de README, bitácora y diagrama funcional.
- Optimizar el código y agregar la interfaz gráfica y el sonido (`juego.py`, `interfaz.py`, `sonidos.py`)
**Decisiones del equipo:** incorporar los cambios pedidos por un profesor (emoji de fuego al dañar un barco y sonidos al disparar).

**Recursos audio:**

- Las músicas utilizadas estan libre de Copyright

## Bitácora de gestión de conflictos

Ver `BITACORA_CONFLICTOS.md`.

# Batalla Naval (Python)

Juego de Batalla Naval en tablero de 10x10. El menú y la conexión de red (IP y puerto) se manejan por **terminal**, y la partida se juega en una **ventana gráfica** (tkinter) donde cada jugador coloca sus barcos con el mouse y dispara haciendo clic. La ventana tiene logo animado, efectos de sonido, animaciones de disparo, explosión y salpicadura, paneles con el estado de cada flota y estadísticas de puntería.

Modos de juego: **local** (contra la CPU) y **en red** (Jugador 1 vs Jugador 2 por TCP).

> **Aviso: proyecto generado con inteligencia artificial.** El código de este juego (la lógica, la red, la interfaz gráfica, los efectos de sonido y el reproductor de música), así como este README, fue generado con **Claude (Anthropic)**, una herramienta de IA. El equipo definió qué quería, probó el juego, pidió las correcciones y decidió los cambios. Ver el detalle en **Créditos**.

## Equipo

| Integrante | Rol |
|---|---|
| [Nombre 1] | [Rol] |
| [Nombre 2] | [Rol] |
| [Nombre 3] | [Rol] |

## Estructura del proyecto

```
ProyectoJuego/
├── juego.py        # Punto de entrada: menú por terminal (modo local o en red)
├── server.py       # Socket servidor TCP del Jugador 1
├── client.py       # Conexión del Jugador 2 mediante IP y puerto
├── game_logic.py   # Tableros 10x10, validación de barcos/disparos, CPU y protocolo de red
├── interfaz.py     # Ventana gráfica (tkinter): logo, animaciones, colocación y batalla
├── sonidos.py      # Efectos de sonido sintetizados y reproductor de música
├── musica_menu.mp3    # Música al colocar barcos (Drunken Sailor)
├── musica_batalla.mp3 # Música de la batalla
├── docs/           # Diagramas actualizados (UML, flujo, etc.)
├── BITACORA_CONFLICTOS.md
├── LICENSE
└── README.md
```

## Requisitos y ejecución

- Python 3.8 o superior con `tkinter` (viene incluido en Python para Windows y Mac).
- En Linux (Debian/Ubuntu) puede faltar: `sudo apt install python3-tk`.
- No hay que instalar librerías externas.

```bash
python juego.py
```

**Modo en red (dos computadoras en la misma red):**

1. El Jugador 1 elige la opción 2 en la terminal. El programa muestra su IP y el puerto (por defecto 5000).
2. El Jugador 2 elige la opción 3 e ingresa esa IP y el puerto.
3. Al conectarse, se abre la ventana del juego en ambas computadoras.

Para probar en una sola computadora, usa dos terminales y la IP `127.0.0.1`. Si el firewall bloquea la conexión, hay que permitir Python en el puerto elegido.

## Cómo se juega

1. **Colocar barcos:** haz clic en tu tablero para colocar cada barco (Porta aviones 5, Acorazado 4, Crucero 3, Submarino 3, Destructor 2). Con `R` o clic derecho lo rotas; "Deshacer" quita el último y "Al azar" coloca toda la flota. Al terminar, pulsa "¡Listo!".
2. **Batalla:** cuando ambos jugadores están listos, se dispara haciendo clic en el tablero de la derecha. El Jugador 1 empieza y los turnos se alternan.
3. **Símbolos:** casilla roja con fuego = tocado, punto blanco con onda = agua, barco rojo oscuro con X = hundido.
4. **Paneles de flota:** debajo de cada tablero se ve qué barcos siguen a flote y cuáles fueron hundidos.
5. **Sonido:** la tecla `M` o el botón "Sonido" lo activan o silencian. En modo local, "Nueva partida" reinicia con barcos nuevos.
6. Gana quien hunda primero toda la flota rival. Al final, en modo local, se revela la flota de la CPU.

### Efectos de sonido

Los sonidos (sonar de inicio, cañonazo, agua, explosión, hundimiento, colocar, error, victoria y derrota) se **generan por código** en `sonidos.py`: la primera vez se crean como `.wav` en la carpeta temporal del sistema. Se reproducen con `winsound` en Windows, `afplay` en Mac y `paplay`/`aplay` en Linux. Si el equipo no tiene cómo reproducir audio, el juego funciona igual en silencio. Para escucharlos todos: `python sonidos.py`.

### Música (opcional)

Coloca estos archivos en la carpeta del proyecto (o en una subcarpeta `musica/`), en formato `.mp3`, `.wav` o `.m4a`:

| Archivo | Cuándo suena |
|---|---|
| `musica_menu` | En bucle mientras colocas tus barcos (y mientras esperas al rival en red) |
| `musica_batalla` | En bucle durante toda la batalla (se apaga al terminar la partida) |

La música suena al 30 % de volumen para no tapar los efectos; se cambia con `VOLUMEN_MUSICA` en `sonidos.py`. Si no están, el juego funciona igual. La tecla `M` también silencia la música de la batalla.

La música se apaga siempre al cerrar el juego, aunque se cierre de golpe (Cmd+Q / "Salir de Python", cerrar la terminal o el botón de detener del editor). Para eso, cada canción se reproduce junto a un pequeño **guardián** (un comando de `sh`) que revisa cada 0,2 segundos si Python sigue abierto y, si no, apaga la canción.

## Compatibilidad (macOS y pantallas pequeñas)

- **Tamaño de la ventana:** el juego mide la altura de la pantalla y achica los tableros y el logo si hace falta (por ejemplo en laptops de 1366×768). Luego fija el tamaño exacto de la ventana y la centra, porque en macOS podía abrirse encogida.
- **Botones:** en macOS los botones normales de tkinter ignoran el color de fondo y el texto blanco quedaba invisible. Por eso los botones están hechos con etiquetas (`BotonPlano`), que sí muestran el azul y se iluminan al pasar el mouse.
- **Nombres en el panel:** el ancho de cada nombre se mide con la fuente real del sistema para que no se pegue a sus cuadritos, y el portaaviones se muestra como "Porta aviones". Por dentro conserva su nombre original para que el modo en red siga funcionando.
- **Cierre:** Cmd+Q y el menú "Salir de Python" cierran el juego igual que el botón X, apagando la música y las animaciones.

## Declaración de Autoría

Este proyecto fue diseñado y desarrollado por los integrantes del equipo listados arriba como parte de la asignatura [NOMBRE DE LA ASIGNATURA], en [INSTITUCIÓN]. El código fuente fue **generado con inteligencia artificial (Claude, de Anthropic)** a partir de las indicaciones del equipo, que lo probó y decidió cada cambio. El material de terceros (herramientas de IA, música) se indica con su fuente y alcance:

- Consulta la sección **Créditos** al final de este archivo.

## Licenciamiento Open Source

El código de este repositorio se distribuye bajo la **licencia MIT** (ver archivo [LICENSE](LICENSE)). Esto permite usar, copiar, modificar y distribuir el software, siempre que se conserve el aviso de copyright y la licencia.

### Librerías utilizadas y sus licencias

Todas son parte de la biblioteca estándar de Python.

| Librería | Uso en el proyecto | Licencia |
|---|---|---|
| `tkinter` | Ventana gráfica, animaciones y clics del mouse (`interfaz.py`) | PSF License |
| `socket` | Comunicación TCP entre jugadores (`server.py`, `client.py`) | PSF License |
| `threading`, `queue` | Escuchar la red sin congelar la ventana (`interfaz.py`) | PSF License |
| `json` | Formato de los mensajes de red | PSF License |
| `random` | Colocación aleatoria de barcos e IA de la CPU | PSF License |
| `string` | Letras de las filas del tablero | PSF License |
| `wave`, `array`, `math` | Síntesis y escritura de los efectos de sonido (`sonidos.py`); `math` también para las olas y animaciones | PSF License |
| `subprocess`, `shutil`, `tempfile`, `os`, `sys` | Guardar y reproducir los sonidos según el sistema operativo | PSF License |
| `winsound`, `ctypes` | Reproducir sonidos y música en Windows | PSF License |
| `atexit` | Apagar la música al cerrar el programa | PSF License |
| `time` | Sincronizar animaciones con los mensajes de red | PSF License |

Python se distribuye bajo la [PSF License](https://docs.python.org/3/license.html), una licencia permisiva compatible con la licencia MIT. El proyecto no depende de librerías externas.

## Créditos

- **Código de terceros:** no se copiaron fragmentos de código de otros proyectos.
- **Librerías:** solo la biblioteca estándar de Python (ver la tabla de arriba), bajo PSF License.
- **Uso de IA (generado con IA):** el código del proyecto fue **generado con Claude (Anthropic)**, una herramienta de inteligencia artificial:
    - `game_logic.py`, `server.py`, `client.py` y `juego.py`: lógica del juego, conexión en red y menú.
    - `interfaz.py`: ventana gráfica, logo animado, barcos dibujados, animaciones de disparo, paneles de flota, estadísticas y arreglos para macOS.
    - `sonidos.py`: los 11 efectos de sonido sintetizados, el reproductor de música, el control de volumen y el guardián que apaga la música al cerrar.
    - La simplificación posterior del código (sintaxis más sencilla, comentarios en español y menos líneas), este `README.md`, el `LICENSE` y los ejemplos de la bitácora.
    - El equipo definió los requisitos, probó el juego en sus computadoras, reportó los problemas, eligió la música y decidió cada cambio.
- **Recursos visuales:** el logo, los barcos, el ícono de la ventana y las animaciones se dibujan con `tkinter` (formas y colores definidos en el propio código). No se usan imágenes, íconos ni fuentes de terceros.
- **Sonidos:** sintetizados por el propio código (`sonidos.py`). No se usan archivos de audio de terceros.
- **Música:** `musica_menu.mp3` = "Drunken Sailor" (versión de The Irish Rovers); `musica_batalla.mp3` = [nombre y autor de la canción épica]. Son grabaciones con derechos de autor de sus dueños, usadas solo con fines educativos; no forman parte de la licencia MIT del código. [Completar la fuente de cada archivo.]
- **Diagramas:** [indicar con qué herramienta se hicieron, por ejemplo draw.io, y quién los elaboró].

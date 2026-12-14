# Tres en Raya — Proyecto Integrador

**Carrera:** Ingeniería en Inteligencia Artificial · **Proyecto integrador de las asignaturas:**
Lógica de Programación · Fundamentos de Algoritmos y Estructuras de Datos · Álgebra Lineal Aplicada ·
Ingeniería y Pensamiento Humano · Effective Communication

**Universidad:** UIDE · Quito, Ecuador · 2026

**Integrantes:** Ingrid Fernández · Francis Chamorro

Juego de **Tres en Raya** para dos jugadores (**Snoopy vs. Barón Rojo**) con interfaz gráfica, música,
historial de partidas y un **ranking de jugadores**. El proyecto combina dos módulos que se comunican mediante un archivo CSV:

| Módulo | Lenguaje | Qué hace |
|---|---|---|
| `python_juego/` | Python | Lógica del juego, interfaz gráfica y registro de cada partida en `historial.csv` |
| `cpp_datos/` | C++ | Lee `historial.csv`, arma una lista enlazada, acumula los puntos de cada jugador y genera el ranking con Bubble Sort |

```
Python (juego)  ──escribe──▶  historial.csv  ◀──lee──  C++ (ranking)
                                                          │
Python (pantalla de ranking)  ◀──lee lo que imprime──────┘
```

## Estructura del proyecto

```
ProyectoJuego/
├── python_juego/
│   ├── interfaz.py          # PROGRAMA PRINCIPAL: crea la ventana y cambia de pantalla
│   ├── juego.py             # lógica: tablero (matriz 3×3), turnos, quién ganó y guardar en historial.csv
│   ├── logica.py            # versión del juego para consola (usa las funciones de juego.py)
│   ├── historial.csv        # registro de partidas (lo comparten Python y C++)
│   ├── datos/
│   │   └── marcador.json    # victorias y empates (no se pierden al cerrar el juego)
│   ├── pantallas/
│   │   ├── comun.py         # medidas, colores, jugadores y funciones que usan todas las pantallas
│   │   ├── sonidos.py       # música y efectos de sonido (pygame)
│   │   ├── inicio.py        # pantalla 1: menú principal
│   │   ├── nombres.py       # pantalla 2: los jugadores escriben su nombre
│   │   ├── partida.py       # pantalla 3: el tablero
│   │   ├── dialogos.py      # cuadros "¿Deseas...?" con SÍ y NO
│   │   ├── resultado.py     # periódico con el resultado de la partida
│   │   ├── marcador.py      # lee y guarda datos/marcador.json
│   │   └── ranking.py       # pantalla 4: ranking (ejecuta el programa de C++)
│   └── assets/
│       ├── imagenes/        # fondos, botones, fichas, pancartas y periódicos
│       └── sonidos/         # música y efectos
├── cpp_datos/
│   ├── main.cpp             # programa principal
│   ├── ranking.cpp          # historial, puntos, Bubble Sort y pila
│   └── nodo.h               # estructuras y declaración de funciones
├── .gitignore
├── LICENSE
└── README.md
```

## Cómo ejecutarlo

### 1. Compilar el ranking (C++) — una sola vez

La pantalla de ranking ejecuta el programa `cpp_datos/build/ranking.exe`, así que hay que compilarlo antes de jugar.
Desde la carpeta `cpp_datos/`, en PowerShell, con el compilador g++ (por ejemplo, el que trae CLion):

```powershell
cd cpp_datos
mkdir build
g++ -std=c++11 -static-libgcc -static-libstdc++ main.cpp ranking.cpp -o build/ranking.exe
```

Si `g++` no se reconoce, se puede usar el de CLion con su ruta completa, por ejemplo:

```powershell
& "C:\Program Files\JetBrains\CLion 2026.2.3.1\bin\mingw\bin\g++.exe" -std=c++11 -static-libgcc -static-libstdc++ main.cpp ranking.cpp -o build/ranking.exe
```

**Importante:** con el g++ de CLion, `ranking.exe` necesita el archivo `libwinpthread-1.dll` en la misma carpeta.
Si el ranking no se abre o sale un error que nombra esa DLL, cópiala desde la carpeta `bin\mingw\bin\` de CLion a `cpp_datos\build\`:

```powershell
Copy-Item "C:\Program Files\JetBrains\CLion 2026.2.3.1\bin\mingw\bin\libwinpthread-1.dll" build\
```

`main.cpp` busca el historial en `../../python_juego/historial.csv`, por eso el programa se ejecuta desde `cpp_datos/build/`.
Para ver el ranking en la consola: `cd build` y luego `.\ranking.exe`.

### 2. El juego (Python)

Requisitos: Python 3 con Tkinter, **Pillow** (imágenes) y **pygame** (sonido). Sin pygame el juego funciona igual, pero sin sonido.

```powershell
pip install pillow pygame
cd python_juego
python interfaz.py
```

En VS Code también se puede abrir `python_juego/interfaz.py` y presionar ▷ (Run Python File).

Cada jugador escribe su nombre (máximo 14 letras, sin comas): uno juega con Snoopy (X) y otro con el Barón Rojo (O).
Al terminar (victoria o empate) se agrega una fila a `historial.csv` y se suma al marcador.

La versión de consola se ejecuta, desde `python_juego/`, con `python logica.py`.

`historial.csv` debe existir con su encabezado, sin renglones vacíos y terminar con un salto de línea.

## Cómo se comunican los dos módulos

Python y C++ comparten el archivo `historial.csv`, con cinco columnas:

```
id_partida,jugador_x,jugador_o,resultado,fecha
1,Ana,Beto,X,2026-11-17
2,Ana,Beto,EMPATE,2026-11-17
```

La columna `resultado` solo puede ser `X` (ganó el jugador X), `O` (ganó el jugador O) o `EMPATE`.
Por eso los nombres no pueden llevar comas: la coma separa las columnas.

**Puntuación del ranking:** victoria = 3 puntos · empate = 1 punto · derrota = 0 puntos.

La pantalla de ranking de Python ejecuta `ranking.exe` con `subprocess`, lee lo que imprime
(`1. Tevo - 26 puntos`, ...) y escribe los 8 primeros en la tabla.

## Estructuras de datos y algoritmos

| Elemento | Dónde | Detalle |
|---|---|---|
| Matriz 3×3 | `juego.py` | Lista de listas: `tablero[fila][columna]`, con índices de 0 a 2 |
| Verificación de victoria | `juego.py` (`gano`) | Recorre las 3 filas y las 3 columnas, y revisa las 2 diagonales |
| Lista enlazada de partidas | `ranking.cpp` (`struct Nodo`) | Un nodo por cada partida de `historial.csv` |
| Lista de jugadores únicos | `ranking.cpp` (`struct JugadorRanking`) | Acumula los puntos de cada jugador **antes** de ordenar |
| Bubble Sort | `ranking.cpp` (`ordenarRanking`) | Ordena a los jugadores de mayor a menor puntaje |
| Pila de partidas recientes | `ranking.cpp` (`struct NodoPila`) | Muestra las partidas desde la más reciente (último en entrar, primero en salir) |

`logica.py`, la versión de consola, usa las mismas funciones de `juego.py` que la interfaz gráfica.

## Declaración de Autoría

Los integrantes del equipo declaramos que este proyecto integrador fue desarrollado para las asignaturas
*Lógica de Programación*, *Fundamentos de Algoritmos y Estructuras de Datos*, *Álgebra Lineal Aplicada*,
*Ingeniería y Pensamiento Humano* y *Effective Communication*, y que:

1. El equipo desarrolló el proyecto con apoyo de herramientas de inteligencia artificial en el código, los diseños y la documentación; revisó el resultado, probó el juego y pidió ajustes y simplificaciones.
2. Cuáles herramientas usamos y para qué se detalla en la sección **Créditos y recursos de terceros**.
3. No se copió código de terceros: de algunos tutoriales solo se tomaron ideas.
4. Todos los recursos visuales y de audio de terceros están citados a continuación.

| Integrante | Aportes principales |
|---|---|
| Ingrid Fernández | Lógica del juego en Python e interfaz gráfica (Tkinter) |
| Francis Chamorro | Módulo de C++ (lectura del historial, lista enlazada, puntos y ranking con Bubble Sort) y Bitácora de Gestión de Conflictos |

## Créditos y recursos de terceros

### Herramientas de inteligencia artificial y diseño

| Herramienta | Para qué se usó |
|---|---|
| Claude (Anthropic) | Ayuda para estructurar, escribir, simplificar, probar y explicar el código en Python (lógica e interfaz gráfica) y en C++ (listas enlazadas, ranking, Bubble Sort y pila); para ajustar imágenes de la interfaz con Pillow (quitar fondos, armar el fondo de la partida y las insignias de sonido); y para hacer un primer borrador de la documentación (este README, los manuales de usuario y técnico con sus capturas y diagramas, la Bitácora de Gestión de Conflictos y las reflexiones finales), a partir del código y de los hechos y decisiones que el equipo contó. El equipo decidió el contenido, revisó y corrigió cada documento, reescribió partes con sus propias palabras, probó el funcionamiento del juego y pidió ajustes y simplificaciones para entender mejor el código. |
| ChatGPT (OpenAI) | Generar los diseños de la interfaz gráfica |
| Gemini (Google) | Quitar el fondo de imágenes y diseñar el panel de victorias y empate |
| Canva | Montar las piezas de cada pantalla (fondos, botones, personajes) y cambiar textos |

### Código de terceros y librerías

- Python, biblioteca estándar: `tkinter`, `datetime`, `os`, `json` y `subprocess`.
- Python, librería externa: `Pillow` (carga y edición de imágenes; licencia MIT-CMU).
- Python, librería externa: `pygame` (solo `pygame.mixer`, para música y efectos de sonido; licencia LGPL). Es opcional para jugar.
- C++: biblioteca estándar (STL).
- No se utilizó código de terceros: solo se vieron ideas en tutoriales, sin copiar código.

### Recursos visuales

Imágenes de Pinterest (temática Snoopy), usadas o editadas para la interfaz:

| Uso en el juego | Enlace |
|---|---|
| Pantalla de inicio (referencia) | https://pin.it/3QjrQXSe4 |
| Pantalla de nombres: Woodstock | https://pin.it/6Sj80Bxqb |
| Pantalla de nombres: estampilla | https://pin.it/3BIXWkEKo |
| Ficha de Snoopy | https://pin.it/4naG5W4vo |
| Ficha del Barón Rojo | https://pin.it/2HjxZEs3a |
| Snoopy sujetando la pancarta del turno | https://pin.it/46CQEuCbv |
| Barón Rojo sujetando la pancarta del turno | https://pin.it/6rrUfrXyZ |
| Periódico de resultado: gana Snoopy | https://pin.it/2WzHsLhsq |
| Periódico de resultado: gana el Barón Rojo | https://pin.it/1jAvDMwrj |
| Periódico de resultado: empate | https://pin.it/6V1r50n98 |

Los personajes de Snoopy/Peanuts pertenecen a sus titulares y se usan solo con fines educativos, sin fines de lucro.

### Efectos de sonido (Pixabay)

| Uso | Efecto | Enlace |
|---|---|---|
| Colocar ficha | clean minimal pop | https://pixabay.com/es/sound-effects/clean-minimal-pop-467466/ |
| Victoria | cute happy victory | https://pixabay.com/es/sound-effects/cute-happy-victory-476376/ |
| Derrota | losing horn | https://pixabay.com/es/sound-effects/pel%C3%ADculas-y-efectos-especiales-losing-horn-313723/ |
| Empate | lose sfx | https://pixabay.com/es/sound-effects/pel%C3%ADculas-y-efectos-especiales-lose-sfx-365579/ |

### Canciones

- "M.E." — Gary Numan.
- "where's my head at _" — 100 gecs & Basement Jaxx.

Las canciones pertenecen a sus artistas y sellos, y se usan solo con fines educativos, sin fines de lucro.

## Licencia

Este proyecto se distribuye bajo la **Licencia MIT** (código abierto). Consulta el archivo [`LICENSE`](LICENSE).
La licencia cubre el **código escrito por el equipo**; las imágenes, canciones y efectos de sonido
de terceros conservan los derechos de sus respectivos autores, como se indica en los créditos.

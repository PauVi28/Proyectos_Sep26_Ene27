Declaración de Autoría y Licenciamiento

El proyecto Laberinto para dos jugadores fue desarrollado por los integrantes del equipo como parte de un proyecto integrador. Cada integrante participó en actividades de programación, diseño, integración y documentación.

Licencia

Este proyecto utiliza la licencia MIT. Esta licencia permite utilizar, copiar, modificar y distribuir el código, siempre que se mantengan los avisos de derechos de autor y las condiciones establecidas en la licencia.

El texto completo se encuentra en el archivo `LICENSE` del repositorio.

Créditos de herramientas utilizadas

Python: lenguaje utilizado para desarrollar la lógica del juego.
Pygame: biblioteca utilizada para crear la interfaz gráfica, dibujar el laberinto y controlar los movimientos de los jugadores. https://www.pygame.org/
C++: lenguaje utilizado para procesar los resultados y generar el ranking.
Inteligencia Artificial:se utilizó Claude como herramienta de apoyo para consultar dudas, revisar código y mejorar algunas partes del proyecto. El equipo revisó y probó las soluciones utilizadas.

Recursos visuales y audio

Los recursos visuales utilizados en el juego fueron elaborados por el equipo. 


Audio de latido de fondo: "heartbeat-80bpm-limited.wav" por loudernoises, obtenido de Freesound (https://freesound.org/s/332819/).
Licencia: Creative Commons 0 (CC0, dominio público).
Fecha de descarga: 25 de noviembre de 2026.
Modificaciones: se repitió y recortó para durar 3 minutos, y se aceleró el tramo final (últimos 20 segundos).
Archivo resultante: latido.ogg.



Bitácora de Gestión de Conflictos

 Conflicto: Integración de Python y C++

1. Hechos:

Durante el desarrollo del proyecto surgieron dificultades al integrar los módulos de Python y C++. Python se encargaba de guardar los resultados de las partidas en un archivo CSV, mientras que C++ debía leer esa información para generar el ranking. Fue necesario coordinar el formato y el orden de los datos.

2. Sentimientos:

Esta situación generó preocupación y cierta frustración en el equipo, debido a que dificultaba las pruebas del funcionamiento completo del juego.

3. Necesidades:

El equipo necesitaba establecer un formato de información común, mejorar la comunicación entre los integrantes y realizar pruebas para comprobar que ambos módulos funcionaran correctamente.

4. Petición: 

Se propuso revisar conjuntamente la estructura del archivo CSV, mantener los mismos nombres y el orden de los campos en ambos programas y realizar pruebas de integración.

Solución del conflicto

El equipo acordó utilizar un archivo CSV como medio de comunicación entre los dos módulos. Python guarda los resultados de las partidas y C++ utiliza esa información para procesar los datos y generar el ranking.

Reflexión del equipo

Esta experiencia nos permitió comprender que la comunicación y la organización son importantes durante el desarrollo de un proyecto. También aprendimos que es necesario establecer acuerdos para evitar errores y conseguir que las diferentes partes del programa funcionen correctamente.



Fuentes de información y referencias bibliográficas

Las siguientes fuentes académicas fueron consultadas como apoyo para comprender la importancia de la comunicación, el trabajo en equipo y la gestión de conflictos.

1. León del Barco, B., Felipe Castaño, E., Iglesias Gallego, D., & Marugán de Miguelsanz, M. (2014). Determinantes en la eficacia del aprendizaje cooperativo. Una experiencia en el EEES. *Revista de Investigación Educativa, 32*(2), 411-424. https://doi.org/10.6018/rie.32.2.172721

2. Montalvo García, A., Ávila Vila, S., & Longo, F. (2024). Modelo de trabajo colaborativo online desde la perspectiva socioemocional. *RIED-Revista Iberoamericana de Educación a Distancia, 27*(2). https://doi.org/10.5944/ried.27.2.39115


## Instalación y ejecución

Esta guía explica cómo ejecutar el juego en un equipo **Windows** donde nunca se ha instalado nada relacionado con el proyecto. Solo se requiere tener instalado [Visual Studio Code](https://code.visualstudio.com/).

### Requisitos

| Requisito | Versión recomendada | Para qué sirve |
|---|---|---|
| Python | 3.12 | Ejecuta la lógica y la interfaz del juego |
| Pygame | última versión estable | Dibuja la ventana, lee el teclado y reproduce el audio |
| Visual Studio Code | cualquiera reciente | Editor para abrir y ejecutar el proyecto |
| Extensión *Python* de Microsoft | cualquiera reciente | Permite ejecutar archivos `.py` desde VS Code |
| Compilador `g++` (opcional) | MinGW / MSYS2 | Solo si es necesario recompilar `ranking.exe` |

### Estructura del proyecto

Las carpetas `python_juego` y `cpp_datos` deben ser **carpetas hermanas** (estar una al lado de la otra), porque el módulo de Python busca el programa del ranking en `..\cpp_datos`.

```text
ProyectoJuego/
├── python_juego/
│   ├── juego.py              # Flujo principal del juego
│   ├── interfaz.py           # Pantallas y dibujo (Pygame)
│   ├── logica.py             # Reglas, mapas, historial y ranking
│   ├── latido.ogg            # Audio de fondo (nivel Difícil)
│   ├── historial.csv         # Partidas del nivel Difícil (se crea solo)
│   └── historial_normal.csv  # Partidas del nivel Normal (se crea solo)
├── cpp_datos/
│   ├── main.cpp              # Lectura del historial
│   ├── ranking.cpp           # Ordenamiento y generación del ranking
│   ├── nodo.h                # Estructuras de datos (lista enlazada)
│   └── ranking.exe           # Programa compilado
├── LICENSE
└── README.md
```

> Los archivos `historial.csv` y `historial_normal.csv` se generan automáticamente al jugar la primera partida. No es necesario crearlos.

### Paso 1. Instalar Python

1. Descargar Python 3.12 desde [python.org/downloads](https://www.python.org/downloads/) (instalador de Windows de 64 bits).
2. Ejecutar el instalador y **marcar la casilla `Add python.exe to PATH`** antes de continuar. Si se omite, los comandos `python` y `pip` no serán reconocidos.
3. Pulsar **Install Now** y esperar a que finalice.
4. Verificar la instalación abriendo el *Símbolo del sistema* y ejecutando:

```bash
python --version
```

Debe mostrarse una versión similar a `Python 3.12.x`.

### Paso 2. Obtener el proyecto

Clonar el repositorio o descargarlo como ZIP:

```bash
git clone https://github.com/sebastian5142/laberinto-dos-jugadores.git
```

Si se descarga el ZIP, extraer su contenido (clic derecho → *Extraer todo*) y comprobar que la estructura coincide con la mostrada arriba.

### Paso 3. Configurar Visual Studio Code

1. Abrir VS Code e instalar la extensión **Python** (Microsoft) desde el panel de extensiones (`Ctrl + Shift + X`).
2. Ir a **File → Open Folder...** y seleccionar la carpeta `python_juego`.
3. Si se solicita, aceptar la opción **Yes, I trust the authors**.

### Paso 4. Instalar Pygame

Abrir una terminal integrada en VS Code (**Terminal → New Terminal**) y ejecutar:

```bash
pip install pygame
```

Si `pip` no es reconocido, usar:

```bash
python -m pip install pygame
```

Para comprobar que la instalación fue correcta:

```bash
python -c "import pygame; print(pygame.version.ver)"
```

### Paso 5. Ejecutar el juego

Con la terminal ubicada dentro de `python_juego`:

```bash
python juego.py
```

También es posible abrir `juego.py` en VS Code y pulsar el botón **Run** (▶) de la esquina superior derecha.

## Controles

| Acción | Tecla |
|---|---|
| Mover Jugador 1 (azul) | `W` `A` `S` `D` |
| Mover Jugador 2 (rojo) | Flechas del teclado |
| Menú: jugar / ranking / salir | `J` / `R` / `ESC` |
| Seleccionar nivel Normal / Difícil | `1` / `2` |
| Casilla siguiente (nombres) | `TAB` |
| Continuar | `ENTER` |
| Volver | `ESC` |

## Niveles

- **Normal:** mapa de 10 × 15, sin límite de tiempo.
- **Difícil:** mapa de 39 × 39, con límite de 3 minutos y audio de latido que se acelera en los últimos 20 segundos. Si el tiempo se agota, ambos jugadores pierden.

En ambos niveles, si los dos jugadores alcanzan la meta al mismo tiempo, la partida termina en empate. Cada nivel mantiene su propio ranking.

## Cómo funciona el ranking

Python guarda el resultado de cada partida en un archivo CSV. Al consultar el ranking, Python ejecuta `ranking.exe` (C++), que lee el CSV, carga los datos en una lista enlazada, los ordena y devuelve el resultado, que Python muestra en pantalla.

El orden es el siguiente: primero las partidas con ganador, de menor a mayor tiempo; después las partidas sin ganador.

El CSV tiene el siguiente formato:

```csv
fecha,jugador1,jugador2,resultado,tiempo_segundos,limite_segundos
```

## Recompilar el módulo de C++ (opcional)

Solo es necesario si `ranking.exe` no se ejecuta en el equipo.

1. Instalar [MSYS2](https://www.msys2.org/).
2. En la terminal **MSYS2 UCRT64**, instalar el compilador:

```bash
pacman -S mingw-w64-ucrt-x86_64-gcc
```

3. Agregar `C:\msys64\ucrt64\bin` a la variable de entorno `PATH` de Windows.
4. Desde una terminal, dentro de la carpeta `cpp_datos`, compilar:

```bash
g++ -std=c++11 -static main.cpp ranking.cpp -o ranking.exe
```

La opción `-static` genera un ejecutable autónomo que no depende de bibliotecas externas.

### Linux y macOS

`ranking.exe` solo funciona en Windows. En estos sistemas, compilar sin extensión:

```bash
g++ -std=c++11 main.cpp ranking.cpp -o ranking
```

`logica.py` detecta automáticamente el ejecutable `ranking` si no encuentra `ranking.exe`.

## Solución de problemas

| Problema | Causa probable | Solución |
|---|---|---|
| `'python' no se reconoce como un comando` | Python se instaló sin agregarlo al PATH | Reinstalar Python marcando `Add python.exe to PATH` |
| `ModuleNotFoundError: No module named 'pygame'` | Pygame no está instalado | Ejecutar `pip install pygame` en la terminal de VS Code |
| `No se encontro el audio: ...latido.ogg` | `latido.ogg` no está junto a `juego.py` | Colocar el archivo en `python_juego` (solo afecta al nivel Difícil) |
| Aparece "No se pudo generar el ranking" | Falta `ranking.exe` o la carpeta `cpp_datos` no está junto a `python_juego` | Revisar la estructura del proyecto |
| Windows bloquea `ranking.exe` (SmartScreen) | El ejecutable no tiene firma digital | Pulsar *Más información → Ejecutar de todas formas*, o clic derecho → *Propiedades* → *Desbloquear* |
| `ranking.exe` falla al abrirse | Fue compilado sin `-static` o en otro equipo | Recompilarlo con las instrucciones anteriores |
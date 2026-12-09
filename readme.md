# Laberinto de la Llave: Escapa de los Monstruos

**Versión 1.0** · Proyecto Integrador · Ingeniería en Inteligencia Artificial, Universidad Internacional del Ecuador (UIDE)

## 1. Descripción

Videojuego de lógica en **Python + Pygame**: el jugador recorre tres laberintos, recoge una llave y llega a la puerta evitando monstruos que lo persiguen (BFS).
El ranking y la búsqueda de jugadores los procesa un **motor independiente en C++** (lista enlazada dinámica en el heap). Los dos lenguajes se comunican **solo mediante archivos `.csv`**:

```
Python ──escribe y cierra──> registros.csv ──subprocess.run──> C++ (motor)
Python <────────lee──────── ranking.csv / busqueda.csv <────escribe──── C++
```

## 2. Requisitos

* Python 3.9 o superior
* Pygame: `pip install pygame`
* g++ con soporte C++17 (en Windows, MinGW-w64)

## 3. Compilación

Desde la carpeta `cpp_datos`:

```bash
g++ -std=c++17 -O2 main.cpp ranking.cpp -o motor
```

(En Windows el ejecutable se llama `motor.exe`.) Si el ejecutable no existe, el juego lo compila automáticamente la primera vez que lo necesita.

## 4. Ejecución

### El juego

```bash
pip install pygame
python python/juego.py
```

* Al ganar o perder una partida, Python agrega la línea a `python/registros.csv`, **lo cierra** e invoca al motor con `subprocess.run()`.
* C++ escribe `python/ranking.csv` y Python lo muestra en el menú (teclas `1 2 3` cambian de nivel).
* **Tecla `F` en el menú:** buscar un jugador por apodo (C++ escribe `python/busqueda.csv`). Si no hay coincidencias, la interfaz lo indica.

### El motor por línea de comandos

```bash
./motor <registros.csv> <ranking.csv> [--algo insercion|merge] [--buscar <apodo> <busqueda.csv>]
```

Ejemplo (desde `cpp_datos`):

```bash
./motor ../python/registros.csv ../python/ranking.csv --algo merge --buscar ana ../python/busqueda.csv
```

Códigos de salida: `0` correcto · `1` no abre la entrada · `2` argumentos inválidos · `3` no puede escribir.

## 5. Formato de los archivos CSV

| Archivo | Lo escribe | Columnas |
|---|---|---|
| `registros.csv` | Python | `apodo,nivel,resultado,tiempo` (resultado: `VICTORIA` o `DERROTA`) |
| `ranking.csv` | C++ | `nivel,posicion,apodo,tiempo` (la posición reinicia en 1 en cada nivel) |
| `busqueda.csv` | C++ | igual que `ranking.csv`, solo las coincidencias |

C++ descarta el encabezado, las líneas vacías (incluidas las finales) y las líneas mal formadas.
El ranking contiene la **mejor victoria de cada jugador en cada nivel**, ordenado por nivel y tiempo.

## 6. Estructura del proyecto

```
.
├── cpp_datos/
│   ├── nodo.h          # struct Partida (nodo), struct Lista y declaraciones de funciones
│   ├── ranking.cpp     # lista enlazada, lectura del CSV, filtrar, ordenar, buscar y escribir ranking.csv
│   └── main.cpp        # programa principal del motor
├── python/
│   ├── juego.py        # ciclo del juego y comunicación con C++ (subprocess, lectura de CSV)
│   ├── interfaz.py     # dibujo con Pygame
│   ├── logica.py       # mapas, movimiento y BFS de los monstruos
│   ├── registros.csv   # historial de partidas
│   └── musica.wav
├── LICENSE
└── readme.md
```

## 7. Integrantes y autoría

Proyecto desarrollado por el **Equipo 4**: Pablo Guzman, Andrés Simba, Kenneth Viteri.
Los integrantes son responsables del diseño, desarrollo y documentación del proyecto.

## 8. Declaración de uso de recursos y ética

El código fuente y los materiales desarrollados para este proyecto son responsabilidad de los integrantes del equipo.
Se reconoce el uso de herramientas de inteligencia artificial como apoyo para la orientación, revisión y comprensión del código durante el desarrollo. Las decisiones de diseño, adaptación, revisión y validación del proyecto corresponden al equipo.
Las bibliotecas externas utilizadas se reconocen mediante sus respectivos nombres y licencias. Cualquier recurso de terceros que se incorpore será identificado y acreditado en esta documentación.

## 9. Licencia

Este proyecto se distribuye bajo la licencia MIT. Consulta el archivo `LICENSE`.

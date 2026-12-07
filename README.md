# Proyectos_Sep26_Ene27
# Conecta 4 - Proyecto Integrador

- **Carrera:** Ingeniería en Inteligencia Artificial, primer semestre
- **Universidad:** UIDE, Quito, Ecuador, 2026
- **Equipo:** Equipo nro. 8
- **Integrantes:** Martin Recalde, Matias Campaña y Mateo Taez


**Asignaturas del proyecto integrador:**

- Lógica de Programación
- Fundamentos de Algoritmos y Estructuras de Datos
- Álgebra Lineal Aplicada
- Ingeniería y Pensamiento Humano
- Comunicación Efectiva

El proyecto combina dos módulos que se comunican mediante un archivo CSV:

- python_juego/ (Python con Tkinter): lógica del juego, interfaz gráfica y registro de cada partida en historial.csv.
- cpp_datos/ (C++): lee historial.csv, arma una lista enlazada con los jugadores y genera el ranking ordenado con burbuja.

```
Python (juego)  ──escribe──▶  historial.csv  ◀──lee──  C++ (ranking)
```


Estructura del proyecto

```
ProyectoJuego/
├── python_juego/
│   ├── juego.py             # archivo principal: inicia el programa
│   ├── interfaz.py          # ventanas de Tkinter: menú, nombres, tablero, reglas, ranking y ventana final
│   ├── logica.py            # lógica: matriz 6x7, jugadas, quién ganó, pila, cola y guardado en historial.csv
│   └── historial.csv        # registro de partidas (lo comparten Python y C++)
├── cpp_datos/
│   ├── main.cpp             # programa principal de C++
│   ├── ranking.cpp          # lectura del historial, lista enlazada y ordenamiento burbuja
│   └── nodo.h               # struct de los nodos y declaración de funciones
├── .gitignore               # archivos que Git no sube (por ejemplo __pycache__ y ejecutables)
├── LICENSE
└── README.md
```


Cómo ejecutarlo

Requisitos

- Python 3.8 o superior. Solo usamos librerías estándar de Python (tkinter, os y datetime), que ya vienen con la instalación normal. No hay que instalar nada con pip.
- Un compilador de C++, por ejemplo g++ (MinGW en Windows).

1. El juego (Python)

```
cd python_juego
python juego.py
```

Se abre el menú. Se elige Jugar, cada jugador escribe su nombre y empieza la partida. Al terminar, se agrega una fila nueva a historial.csv.

2. El ranking (C++)

Primero hay que haber jugado al menos una partida para que historial.csv tenga datos. Luego, desde la carpeta cpp_datos/:

```
cd cpp_datos
g++ main.cpp ranking.cpp -o ranking
./ranking
```

En Windows el último comando es ranking.exe. El programa busca el historial con una ruta relativa hacia python_juego/historial.csv, por eso hay que ejecutarlo desde la carpeta cpp_datos/ y no mover los archivos de lugar.


Cómo se comunican los dos módulos

Python y C++ comparten el archivo historial.csv, con seis columnas:

```
fecha_hora,jugador1,jugador2,resultado,ganador,total_jugadas
```

- resultado solo puede ser gana_1, gana_2 o empate.
- ganador es el nombre del jugador que ganó, o ninguno si fue empate.
- Python escribe en el archivo en modo append (agrega al final). C++ solo lee, nunca modifica el archivo.
- Antes de guardar, Python limpia los nombres: quita espacios sobrantes y pone la primera letra de cada palabra en mayúscula.
- Si un jugador no escribe su nombre, se guarda como Jugador 1 o Jugador 2. Esas partidas quedan en el historial, pero no cuentan para el ranking.

Ranking

- En C++: se ordena a los jugadores con el método de burbuja: primero el que tiene más victorias, luego el que tiene menos derrotas y, si siguen iguales, el que tiene más partidas.
- En la interfaz (Python): la pantalla de Ranking muestra el top 10, de mayor a menor según las partidas ganadas, con las columnas GANADAS, EMPATES y PERDIDAS. Se actualiza cada vez que se vuelve a abrir. Los jugadores que quedan fuera del top 10 no se borran del historial, solo no aparecen en esa pantalla.

Privacidad

El historial solo guarda la fecha, los nombres o apodos que escriben los jugadores, el resultado y el número de jugadas. No se guardan correos, contraseñas ni datos personales.


Estructuras de datos y algoritmos

- Matriz 6x7 (logica.py): lista de listas, tablero[fila][columna]. Cada casilla vale 0 (vacía), 1 (jugador 1) o 2 (jugador 2).
- Validación de jugada (logica.py): revisa que la columna exista y que no esté llena antes de poner la ficha.
- Verificación de victoria (logica.py): revisa las 4 direcciones del conjunto D = {(0,1), (1,0), (1,1), (-1,1)}: horizontal, vertical y las dos diagonales. Cada dirección se revisa por separado.
- Pila LIFO (logica.py): nodos enlazados que guardan (fila, columna) de cada jugada. La última queda en el tope y sirve para deshacer.
- Cola FIFO (logica.py): nodos enlazados que manejan el orden de los turnos.
- Lista enlazada (nodo.h y ranking.cpp): un nodo por cada jugador leído desde historial.csv.
- Lectura segura del CSV (ranking.cpp): usa std::stringstream y std::getline separando por coma.
- Ordenamiento burbuja (ranking.cpp): ordena el ranking por victorias, derrotas y partidas.
- Top 10 del ranking (interfaz.py): usa sorted y [:10].


Pruebas realizadas (Fase 5)

- Lógica del juego: que las fichas caigan en la fila correcta y que los turnos se alternen.
- Entradas inválidas: columna llena, nombres vacíos o con espacios de más.
- Generación del historial: que cada partida agregue una línea correcta en historial.csv.
- Ranking: que el orden sea el correcto y que Jugador 1 y Jugador 2 no aparezcan.
- Pila y cola: que deshacer quite la última jugada y que los turnos salgan en orden.
- Modelo matemático: que las victorias horizontales, verticales y diagonales se detecten bien en la matriz.


Declaración de Autoría

Los integrantes del equipo declaramos que este proyecto integrador fue desarrollado para las asignaturas Lógica de Programación y Fundamentos de Algoritmos y Estructuras de Datos, y que:

- La estructura del menú y del juego la hicimos nosotros.
- Usamos herramientas de inteligencia artificial como apoyo. Cuáles y para qué se detalla en la sección de Créditos. Revisamos y probamos lo que nos entregaron para poder explicarlo y defenderlo.
- No se copió código de terceros.

Aportes de cada integrante:

- Matias Campaña: interfaz gráfica (Tkinter).
- Martin Recalde: código del juego.
- Mateo Taez: revisión del proyecto.

La parte de C++ (lectura del historial, lista enlazada y ranking con burbuja) la hicimos los tres por igual.


Créditos y recursos de terceros

Herramientas de inteligencia artificial

- Claude: apoyo para entender conceptos, revisar y corregir errores del código en Python y C++, y ayudar con la redacción de la documentación, incluido este README.
- ChatGPT (OpenAI): ayuda con el diseño de colores de la interfaz (fondo azul oscuro, botones azules, fichas roja y amarilla).

Librerías

- Python, biblioteca estándar:
  - tkinter: interfaz gráfica (menú, registro de jugadores, tablero, ranking y ventana final). Dentro de tkinter usamos messagebox para los mensajes emergentes.
  - os: armar la ruta de historial.csv y comprobar si el archivo existe o está vacío.
  - datetime: obtener la fecha y la hora de cada partida para la columna fecha_hora.
- C++, biblioteca estándar (STL):
  - iostream: mostrar texto en pantalla con cout.
  - fstream: abrir y leer historial.csv.
  - sstream: separar cada línea del CSV por comas con stringstream y getline.
  - iomanip: alinear las columnas del ranking con setw.
  - cstdlib: convertir el total de jugadas a número con atoi.
  - string: usar el tipo string (en nodo.h).
- No usamos librerías externas que haya que instalar con pip.

Recursos visuales

La estructura del menú y del juego (pantallas, botones, tablero y funcionamiento) la hicimos nosotros. Solo el diseño de colores contó con ayuda de ChatGPT, como se indica arriba.


Licencia

Este proyecto se distribuye bajo la Licencia MIT (código abierto). Cualquier persona puede usar, copiar y modificar el código, siempre que se mantenga el aviso de autoría. El texto completo está en el archivo LICENSE.


# Proyecto Integrador: Conecta 4 (Python + C++)

**Universidad Internacional del Ecuador (UIDE)**  
**Carrera:** Ingeniería en Inteligencia Artificial (Primer Nivel)  
**Periodo Académico:** Septiembre 2026 – Febrero 2027  

## Integrantes del Equipo
- **Jeremy Simbaña**
- **Damián Lárraga**
- **Samuel Tipanta**

---

## Descripción del Proyecto
Este sistema es una implementación del clásico juego de lógica **Conecta 4** en modo local para dos jugadores. El proyecto cuenta con una arquitectura desacoplada compuesta por dos módulos independientes:
1. **Módulo de Juego (Python + Pygame):** Gestiona la interfaz gráfica (GUI), el tablero matricial de $6 \times 7$, la gravedad de las fichas, la pila de deshacer jugada y guarda los datos al finalizar cada partida.
2. **Módulo de Ranking (C++):** Lee el archivo compartido `historial.csv`, carga las partidas en una **Lista Enlazada Dinámica** en memoria RAM y procesa las estadísticas de rendimiento de los jugadores.

---

## Estructura del Repositorio

```text
ProyectoJuego/
├── python_juego/
│   ├── juego.py         # Punto de entrada principal en Python
│   ├── interfaz.py      # Renderizado visual y eventos en Pygame
│   ├── logica.py        # Control matricial y lógica base
│   ├── 04B_01__.TTF     # Tipografía retro pixel art (04FONT)
│   └── historial.csv    # Archivo compartido de persistencia
├── cpp_datos/
│   ├── main.cpp         # Punto de entrada del módulo de datos
│   ├── ranking.cpp      # Lectura y gestión de memoria dinámica
│   └── nodo.h           # Declaración de estructuras (NodoPartida, NodoRanking)
├── LICENSE              # Licencia Open Source (MIT)
└── README.md            # Documentación general del proyecto
```

---

## Requisitos y Versiones Compatibles

Este proyecto fue desarrollado y probado bajo el siguiente entorno de ejecución:
- **Python:** `3.14.7` (64-bit)
- **Librería Gráfica:** `pygame-ce 2.5.8` (SDL `2.32.10`) *(se importa normalmente como `pygame`)*
- **Compilador C++:** `g++` con soporte para **C++11** o superior (MinGW en Windows / GCC en Linux o macOS)

---

## Compilación y Ejecución

### 1. Módulo de Juego (Python + Pygame)
1. Abre una terminal y entra en la carpeta del juego:
   ```bash
   cd python_juego
   ```
2. Instala la dependencia gráfica compatible:
   ```bash
   pip install pygame-ce==2.5.8
   ```
3. Ejecuta el juego:
   ```bash
   python juego.py
   ```

> **Nota de compatibilidad:** Si al ejecutar `pip install pygame` ocurre un error de compilación en tu entorno, instala `pip install pygame-ce==2.5.8` (es un reemplazo directo que usa los mismos comandos) o cambia el intérprete en VS Code (`Ctrl + Shift + P` → `Python: Select Interpreter`) a **Python 3.11** o **3.12**.

### 2. Módulo de Ranking (C++)
1. Abre una terminal y entra en la carpeta de datos:
   ```bash
   cd cpp_datos
   ```
2. Compila los archivos fuente:
   ```bash
   g++ main.cpp ranking.cpp -o ranking_app
   ```
3. Ejecuta el programa compilado:
   - **En Windows:**
     ```bash
     .\ranking_app.exe
     ```
   - **En Linux / macOS:**
     ```bash
     ./ranking_app
     ```

---

## Créditos de Recursos Visuales y Licencia
- **Tipografía Retro Pixel Art (04FONT):** Diseñada por **Yuji Oshimoto** ([http://www.04.jp.org/](http://www.04.jp.org/)).
  - **Licencia:** Freeware (Uso gratuito no comercial). Se incluye la atribución correspondiente respetando los derechos de autor del creador.
- **Licencia del Software:** Este proyecto se distribuye bajo la **Licencia MIT** (ver archivo `LICENSE`).

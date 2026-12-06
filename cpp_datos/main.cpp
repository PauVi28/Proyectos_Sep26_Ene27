// main.cpp
// PROGRAMA PRINCIPAL del ranking: lee historial.csv, calcula los puntos, los ordena y los muestra.
// La pantalla de ranking de Python ejecuta este programa y lee lo que imprime.

#include <iostream>          // para mostrar texto con cout
#include "nodo.h"            // las estructuras y las funciones
using namespace std;

int main() {
    string ruta = "../../python_juego/historial.csv";             // el CSV que escribe Python (desde cpp_datos/build/)

    Nodo* primera_partida = leerHistorial(ruta);                  // 1. lee el CSV y arma la lista de partidas

    JugadorRanking* primer_jugador = calcularPuntos(primera_partida);   // 2. suma los puntos de cada jugador
    ordenarRanking(primer_jugador);                               // 3. los ordena de mayor a menor (Bubble Sort)
    mostrarRanking(primer_jugador);                               // 4. imprime "1. Tevo - 26 puntos", ...

    mostrarRecientes(primera_partida);                            // 6. partidas desde la más reciente (pila)

    liberarPartidas(primera_partida);                             // 5. borra lo que se creó con new
    liberarRanking(primer_jugador);

    return 0;                                                     // 0 = terminó sin errores
}

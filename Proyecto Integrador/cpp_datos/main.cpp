#include "nodo.h"
#include <iostream>
using namespace std;

int main(int argc, char* argv[]) {
    // ruta por defecto del historial; si el usuario pasa otra, se usa esa
    string ruta = "../python_juego/historial.csv";
    if (argc > 1) {
        ruta = argv[1];
    }

    // leemos todas las partidas del archivo
    NodoPartida* partidas = leerHistorial(ruta);
    if (partidas == NULL) {
        cout << "No hay partidas para mostrar." << endl;
        return 0;
    }
    cout << "Partidas leidas: " << contarPartidas(partidas) << endl << endl;

    // calculamos las estadisticas, ordenamos y mostramos
    NodoJugador* jugadores = calcularEstadisticas(partidas);
    ordenarBurbuja(jugadores);
    mostrarRanking(jugadores);

    // liberamos la memoria que pedimos con new
    liberarJugadores(jugadores);
    liberarPartidas(partidas);
    return 0;
}
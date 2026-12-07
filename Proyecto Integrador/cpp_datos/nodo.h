#ifndef NODO_H
#define NODO_H

#include <string>
using namespace std;

// nodo de la lista de partidas (una linea del csv)
struct NodoPartida {
    string fecha_hora;
    string jugador1;
    string jugador2;
    string resultado;      // gana_1, gana_2 o empate
    string ganador;
    int total_jugadas;
    NodoPartida* siguiente;
};

// nodo de la lista de jugadores (las estadisticas de cada uno)
struct NodoJugador {
    string nombre;
    int partidas;
    int victorias;
    int derrotas;
    int empates;
    NodoJugador* siguiente;
};

// funciones para leer y manejar las partidas
NodoPartida* crearNodoPartida(string fecha, string j1, string j2,
                              string resultado, string ganador, int total);
NodoPartida* insertarAlFinal(NodoPartida* cabeza, NodoPartida* nuevo);
NodoPartida* leerHistorial(string ruta);
int contarPartidas(NodoPartida* cabeza);
void liberarPartidas(NodoPartida* cabeza);

// funciones para el ranking
NodoJugador* calcularEstadisticas(NodoPartida* partidas);
void ordenarBurbuja(NodoJugador* cabeza);
void mostrarRanking(NodoJugador* cabeza);
void liberarJugadores(NodoJugador* cabeza);

#endif
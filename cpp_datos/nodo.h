// nodo.h
// Las ESTRUCTURAS del programa (cómo es cada nodo) y la lista de funciones que están en ranking.cpp.

#pragma once                 // evita que este archivo se incluya dos veces
#include <string>            // para usar string (texto)
using namespace std;         // para escribir string en vez de std::string

// Nodo de la LISTA ENLAZADA de partidas: una partida de historial.csv
struct Nodo {
    int id_partida;                                  // número de la partida
    string jugador_x, jugador_o, resultado, fecha;   // las otras 4 columnas del CSV
    Nodo* siguiente;                                 // flecha a la próxima partida (nullptr = es la última)
};

// Nodo de la LISTA ENLAZADA de jugadores del ranking (cada jugador aparece una sola vez)
struct JugadorRanking {
    string nombre;                                   // nombre del jugador
    int puntos;                                      // puntos acumulados
    JugadorRanking* siguiente;                       // flecha al próximo jugador
};

// Nodo de la PILA de partidas recientes
struct NodoPila {
    Nodo* partida;                                   // la partida que guarda este elemento
    NodoPila* abajo;                                 // flecha al elemento de abajo en la pila
};

// Funciones (el código de cada una está en ranking.cpp)
Nodo* leerHistorial(string ruta);                                                // 1. CSV -> lista de partidas
void sumarPuntos(JugadorRanking*& primer_jugador, string nombre, int puntos);    // 2. suma puntos a un jugador
JugadorRanking* calcularPuntos(Nodo* primera_partida);                           // 2. arma la lista de jugadores
void ordenarRanking(JugadorRanking* primer_jugador);                             // 3. Bubble Sort
void mostrarRanking(JugadorRanking* primer_jugador);                             // 4. imprime el ranking
void liberarPartidas(Nodo* primera_partida);                                     // 5. borra la lista de partidas
void liberarRanking(JugadorRanking* primer_jugador);                             // 5. borra la lista de jugadores
void mostrarRecientes(Nodo* primera_partida);                                    // 6. pila de partidas recientes

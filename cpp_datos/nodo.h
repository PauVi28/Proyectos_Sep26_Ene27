#ifndef NODO_H
#define NODO_H

// Proyecto: Laberinto de la Llave
// Responsable: Equipo 4
//
// Nodo de la lista enlazada simple (vive en el HEAP, se crea con new / se libera con delete).
// Tamano aproximado por nodo en x86-64: 21 + 3 (relleno) + 4 + 10 + 2 (relleno) + 4 + 8 (puntero)
// = 56 bytes (el compilador puede alinear distinto).
struct Partida {
    char apodo[21];
    int nivel;
    char resultado[10];
    int tiempo;

    Partida* siguiente;
};

// Cabecera de la lista: guarda cabeza, cola y tamano.
// Con el puntero a la cola, insertar al final cuesta O(1) en vez de O(n).
// La cabecera es una variable local (STACK); los nodos que apuntan desde ella estan en el HEAP.
struct Lista {
    Partida* cabeza = nullptr;
    Partida* cola = nullptr;
    int tamano = 0;
};

#include <string>

// ---------------------------------------------------------------
// Funciones implementadas en ranking.cpp
// ---------------------------------------------------------------
enum class Algoritmo { INSERCION, MERGE };

// --- Lista enlazada ---------------------------------------------------------
void insertarAlFinal(Lista& lista, const Partida& nueva);   // O(1) gracias a la cola
void liberarLista(Lista& lista);                            // O(n): delete de cada nodo

// --- Entrada (registros.csv) -------------------------------------------------
// Devuelve false si no se puede abrir el archivo.
// leidas = lineas de datos leidas (sin encabezado ni vacias); validas = las que entran a la lista.
bool leerRegistros(const std::string& ruta, Lista& lista, int& leidas, int& validas);

// --- Procesamiento -----------------------------------------------------------
// Lista nueva con la mejor victoria de cada (apodo, nivel). No modifica la original.
Lista filtrarMejoresVictorias(const Lista& origen);

// Ordena por (nivel ascendente, tiempo ascendente). Estables.
void ordenarPorInsercion(Lista& lista);   // O(n^2) peor/promedio, O(n) mejor
void ordenarPorMerge(Lista& lista);       // O(n log n) en todos los casos

// --- Salida ------------------------------------------------------------------
// ranking.csv: encabezado  nivel,posicion,apodo,tiempo   (posicion reinicia en 1 en cada nivel)
bool escribirRanking(const Lista& ranking, const std::string& ruta);

// Busqueda lineal por apodo (sin distinguir mayusculas) sobre el ranking ya ordenado.
// Escribe las coincidencias en 'ruta' con el mismo formato y devuelve cuantas hubo (-1 si no pudo escribir).
int buscarPorApodo(const Lista& ranking, const std::string& apodo, const std::string& ruta);

#endif

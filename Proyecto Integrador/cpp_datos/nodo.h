#ifndef NODO_H
#define NODO_H

#include <iostream>
#include <fstream>
#include <sstream>
#include <string>
#include <iomanip>
#include <vector>

using namespace std;

struct Partida {
    int id_partida;
    string jugador1;
    string jugador2;
    string ganador;
    int turnos_totales;
    string fecha;
};

struct NodoPartida {
    Partida datos;
    NodoPartida* siguiente;
};

struct NodoPila {
    Partida datos;
    NodoPila* siguiente;
};

struct PilaPartidas {
    NodoPila* tope = nullptr;

    void push(const Partida& p) {
        NodoPila* nuevo = new NodoPila;
        nuevo->datos = p;
        nuevo->siguiente = tope;
        tope = nuevo;
    }

    bool pop(Partida& pOut) {
        if (tope == nullptr) return false;
        NodoPila* temp = tope;
        pOut = temp->datos;
        tope = tope->siguiente;
        delete temp;
        return true;
    }

    bool estaVacia() const {
        return tope == nullptr;
    }

    void liberar() {
        while (tope != nullptr) {
            NodoPila* temp = tope;
            tope = tope->siguiente;
            delete temp;
        }
    }
};

struct NodoRanking {
    string nombre_jugador;
    int victorias;
    int partidas_jugadas;
    int suma_turnos;
    double promedio_turnos;
    NodoRanking* siguiente;
};

NodoPartida* cargarHistorial(string rutaEspecifica = "", string* rutaUsada = nullptr);
void cargarPilaHistorial(NodoPartida* cabezaPartidas, PilaPartidas& pila);
NodoRanking* buscarJugador(NodoRanking* cabeza, const string& nombre);
NodoRanking* generarRanking(NodoPartida* cabezaPartidas);
void ordenarRanking(NodoRanking*& cabeza);
void mostrarRanking(NodoRanking* cabeza);
string rutaRankingJuntoA(const string& rutaHistorial);
bool escribirRanking(NodoRanking* cabeza, const string& rutaRanking);
void mostrarPilaReciente(PilaPartidas& pila);
void liberarPartidas(NodoPartida*& cabeza);
void liberarRanking(NodoRanking*& cabeza);

#endif

// ranking.cpp
// El código de las funciones: leer el historial, sumar puntos, Bubble Sort, mostrar, liberar memoria y la pila.

#include <iostream>          // para mostrar texto con cout
#include <fstream>           // para leer archivos
#include <sstream>           // para cortar una línea por comas
#include "nodo.h"            // las estructuras Nodo, JugadorRanking y NodoPila

// ===== PARTE 1: LEER EL HISTORIAL =====
Nodo* leerHistorial(string ruta) {
    ifstream archivo(ruta);                          // abre historial.csv
    string linea;                                    // aquí se guarda cada línea leída
    Nodo* primera_partida = nullptr;                 // la lista empieza vacía
    Nodo* ultima_partida = nullptr;

    getline(archivo, linea);                         // salta la primera línea (los títulos)

    while (getline(archivo, linea)) {                // lee una línea por vuelta, hasta el final
        stringstream linea_cortada(linea);           // la línea, lista para cortarla por comas
        string id_texto;                             // el id viene como texto
        Nodo* partida_nueva = new Nodo;              // crea un nodo nuevo en memoria

        getline(linea_cortada, id_texto, ',');       // corta hasta cada coma: id,
        getline(linea_cortada, partida_nueva->jugador_x, ',');   // jugador_x,
        getline(linea_cortada, partida_nueva->jugador_o, ',');   // jugador_o,
        getline(linea_cortada, partida_nueva->resultado, ',');   // resultado,
        getline(linea_cortada, partida_nueva->fecha, ',');       // fecha

        partida_nueva->id_partida = stoi(id_texto);  // stoi = texto -> número ("7" -> 7)
        partida_nueva->siguiente = nullptr;          // por ahora es la última: no apunta a nadie

        if (primera_partida == nullptr) {            // si la lista estaba vacía...
            primera_partida = partida_nueva;         // ...esta es la primera
        } else {
            ultima_partida->siguiente = partida_nueva;   // si no, la enganchamos detrás de la última
        }
        ultima_partida = partida_nueva;              // ahora la última es esta
    }

    return primera_partida;                          // con la primera se llega a todas
}

// ===== PARTE 2: CALCULAR PUNTOS =====
void sumarPuntos(JugadorRanking*& primer_jugador, string nombre, int puntos) {
    JugadorRanking* jugador = primer_jugador;        // empezamos a buscar desde el primero

    while (jugador != nullptr && jugador->nombre != nombre) {   // busca al jugador por su nombre
        jugador = jugador->siguiente;
    }

    if (jugador == nullptr) {                        // si no estaba, lo creamos con 0 puntos
        jugador = new JugadorRanking;
        jugador->nombre = nombre;
        jugador->puntos = 0;
        jugador->siguiente = primer_jugador;         // lo ponemos al inicio de la lista
        primer_jugador = jugador;
    }

    jugador->puntos += puntos;                       // le sumamos los puntos de esta partida
}

JugadorRanking* calcularPuntos(Nodo* primera_partida) {
    JugadorRanking* primer_jugador = nullptr;        // la lista de jugadores empieza vacía
    Nodo* partida = primera_partida;

    while (partida != nullptr) {                     // recorre todas las partidas
        int puntos_x = 1, puntos_o = 1;              // empate: 1 punto cada uno
        if (partida->resultado == "X") { puntos_x = 3; puntos_o = 0; }   // gana X: 3 y 0
        if (partida->resultado == "O") { puntos_x = 0; puntos_o = 3; }   // gana O: 0 y 3

        sumarPuntos(primer_jugador, partida->jugador_x, puntos_x);
        sumarPuntos(primer_jugador, partida->jugador_o, puntos_o);   // también el que pierde (0), para que aparezca

        partida = partida->siguiente;                // pasa a la siguiente partida
    }
    return primer_jugador;
}

// ===== PARTE 3: ORDENAR (BUBBLE SORT) =====
void ordenarRanking(JugadorRanking* primer_jugador) {
    bool hubo_cambio = true;

    while (hubo_cambio) {                            // repite mientras haya habido algún cambio
        hubo_cambio = false;
        JugadorRanking* jugador_a_comparar = primer_jugador;

        while (jugador_a_comparar != nullptr &&      // recorre la lista de dos en dos
               jugador_a_comparar->siguiente != nullptr) {

            JugadorRanking* siguiente_jugador = jugador_a_comparar->siguiente;

            if (jugador_a_comparar->puntos < siguiente_jugador->puntos) {   // si el de atrás tiene más puntos...
                swap(jugador_a_comparar->nombre, siguiente_jugador->nombre);   // ...se intercambian
                swap(jugador_a_comparar->puntos, siguiente_jugador->puntos);
                hubo_cambio = true;                  // hubo cambio: habrá que dar otra vuelta
            }

            jugador_a_comparar = siguiente_jugador;  // avanza al siguiente par
        }
    }
}

// ===== PARTE 4: MOSTRAR EL RANKING =====
void mostrarRanking(JugadorRanking* primer_jugador) {
    int puesto = 1;                                  // el primero es el puesto 1
    JugadorRanking* jugador = primer_jugador;

    while (jugador != nullptr) {                     // recorre la lista ya ordenada
        cout << puesto << ". " << jugador->nombre    // imprime "1. Tevo - 26 puntos"
             << " - " << jugador->puntos << " puntos" << endl;

        puesto++;
        jugador = jugador->siguiente;
    }
}

// ===== PARTE 5: LIBERAR LA MEMORIA =====
void liberarPartidas(Nodo* primera_partida) {
    while (primera_partida != nullptr) {
        Nodo* siguiente = primera_partida->siguiente;    // guardamos la flecha antes de borrar
        delete primera_partida;                      // borra el nodo (lo que se creó con new)
        primera_partida = siguiente;
    }
}

void liberarRanking(JugadorRanking* primer_jugador) {
    while (primer_jugador != nullptr) {
        JugadorRanking* siguiente = primer_jugador->siguiente;   // igual que arriba
        delete primer_jugador;
        primer_jugador = siguiente;
    }
}

// ===== PARTE 6: PILA DE PARTIDAS RECIENTES =====
void mostrarRecientes(Nodo* primera_partida) {
    NodoPila* cima_pila = nullptr;                   // la pila empieza vacía
    Nodo* partida = primera_partida;

    while (partida != nullptr) {                     // APILAR: mete las partidas en orden (1, 2, 3...)
        NodoPila* nuevo = new NodoPila;
        nuevo->partida = partida;
        nuevo->abajo = cima_pila;                    // el nuevo queda encima del anterior
        cima_pila = nuevo;
        partida = partida->siguiente;
    }

    cout << "--- Partidas recientes ---" << endl;    // Python deja de leer aquí

    while (cima_pila != nullptr) {                   // DESAPILAR: sale primero la última que entró
        partida = cima_pila->partida;
        cout << partida->id_partida << ". " << partida->jugador_x
             << " vs " << partida->jugador_o
             << " - " << partida->resultado << endl;

        NodoPila* de_abajo = cima_pila->abajo;       // guardamos el de abajo
        delete cima_pila;                            // sacamos el de arriba
        cima_pila = de_abajo;                        // ahora la cima es el de abajo
    }
}

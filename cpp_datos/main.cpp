#include <iostream>
#include <string>
#include <chrono>
#include "nodo.h"

using namespace std;

// Proyecto: Laberinto de la Llave - Equipo 4
// Motor de datos en C++ (Version 1.0)
//
// Uso:
//   motor <registros.csv> <ranking.csv> [--algo insercion|merge] [--buscar <apodo> <busqueda.csv>]
//
// Flujo:  registros.csv -> lista enlazada (heap) -> filtrar -> ordenar -> ranking.csv -> liberar memoria
//
// Codigos de salida:  0 = ok | 1 = no se pudo abrir registros.csv | 2 = argumentos invalidos
//                     3 = no se pudo escribir un archivo de salida
//
// Por stdout imprime lineas de la forma  CLAVE valor  que Python lee:
//   REGISTROS leidas=.. validas=..   RANKING filas=..   COINCIDENCIAS n=..
//   TIEMPOS_US carga=.. filtro=.. orden=.. total=..

using reloj = chrono::steady_clock;

static long long microsegundos(reloj::time_point desde) {
    return chrono::duration_cast<chrono::microseconds>(reloj::now() - desde).count();
}

int main(int argc, char* argv[]) {

    if (argc < 3) {
        cerr << "Uso: motor <registros.csv> <ranking.csv> [--algo insercion|merge] [--buscar <apodo> <busqueda.csv>]" << endl;
        return 2;
    }

    string rutaEntrada = argv[1];
    string rutaSalida = argv[2];
    Algoritmo algoritmo = Algoritmo::INSERCION;
    bool buscar = false;
    string apodoBuscado, rutaBusqueda;

    for (int i = 3; i < argc; i++) {
        string opcion = argv[i];

        if (opcion == "--algo" && i + 1 < argc) {
            string valor = argv[++i];
            if (valor == "insercion") algoritmo = Algoritmo::INSERCION;
            else if (valor == "merge") algoritmo = Algoritmo::MERGE;
            else { cerr << "Algoritmo desconocido: " << valor << endl; return 2; }
        }
        else if (opcion == "--buscar" && i + 2 < argc) {
            buscar = true;
            apodoBuscado = argv[++i];
            rutaBusqueda = argv[++i];
        }
        else {
            cerr << "Opcion invalida: " << opcion << endl;
            return 2;
        }
    }

    auto inicioTotal = reloj::now();

    // 1) Leer registros.csv y construir la lista enlazada en el heap
    Lista registros;
    int leidas = 0, validas = 0;

    auto t = reloj::now();
    if (!leerRegistros(rutaEntrada, registros, leidas, validas)) {
        cerr << "No se pudo abrir " << rutaEntrada << endl;
        return 1;
    }
    long long usCarga = microsegundos(t);

    // 2) Quedarse con la mejor victoria de cada jugador por nivel
    t = reloj::now();
    Lista ranking = filtrarMejoresVictorias(registros);
    long long usFiltro = microsegundos(t);

    // 3) Ordenar
    t = reloj::now();
    if (algoritmo == Algoritmo::INSERCION) ordenarPorInsercion(ranking);
    else ordenarPorMerge(ranking);
    long long usOrden = microsegundos(t);

    // 4) Escribir ranking.csv (y la busqueda si se pidio)
    int codigo = 0;

    if (!escribirRanking(ranking, rutaSalida)) {
        cerr << "No se pudo escribir " << rutaSalida << endl;
        codigo = 3;
    }

    int coincidencias = 0;
    if (codigo == 0 && buscar) {
        coincidencias = buscarPorApodo(ranking, apodoBuscado, rutaBusqueda);
        if (coincidencias < 0) {
            cerr << "No se pudo escribir " << rutaBusqueda << endl;
            codigo = 3;
        }
    }

    int filas = ranking.tamano;

    // 5) Liberar TODA la memoria dinamica
    liberarLista(ranking);
    liberarLista(registros);

    cout << "REGISTROS leidas=" << leidas << " validas=" << validas << "\n";
    cout << "RANKING filas=" << filas << "\n";
    if (buscar && codigo == 0) cout << "COINCIDENCIAS n=" << coincidencias << "\n";
    cout << "TIEMPOS_US carga=" << usCarga << " filtro=" << usFiltro << " orden=" << usOrden
         << " total=" << microsegundos(inicioTotal) << endl;

    return codigo;
}

#include "nodo.h"

int main() {
    cout << "=============================================================" << endl;
    cout << "      MODULO DE DATOS Y ESTRUCTURAS DINAMICAS (C++)          " << endl;
    cout << "=============================================================" << endl;

    string rutaHistorial;
    NodoPartida* listaPartidas = cargarHistorial("", &rutaHistorial);

    if (rutaHistorial.empty()) {
        cout << "[ERROR] No se pudo inicializar el modulo de datos." << endl;
        return 1;
    }

    string rutaRanking = rutaRankingJuntoA(rutaHistorial);

    if (listaPartidas == nullptr) {
        escribirRanking(nullptr, rutaRanking);
        cout << "[OK] Historial sin partidas. Se genero un ranking.csv vacio." << endl;
        return 0;
    }

    PilaPartidas pilaHistorial;
    cargarPilaHistorial(listaPartidas, pilaHistorial);

    mostrarPilaReciente(pilaHistorial);

    NodoRanking* listaRanking = generarRanking(listaPartidas);

    ordenarRanking(listaRanking);

    mostrarRanking(listaRanking);

    bool guardado = escribirRanking(listaRanking, rutaRanking);

    liberarPartidas(listaPartidas);
    liberarRanking(listaRanking);
    pilaHistorial.liberar();

    if (!guardado) {
        cout << "[ERROR] No se pudo escribir ranking.csv." << endl;
        return 1;
    }

    cout << "[OK] Modulo ejecutado sin errores. Memoria Heap liberada." << endl;
    return 0;
}

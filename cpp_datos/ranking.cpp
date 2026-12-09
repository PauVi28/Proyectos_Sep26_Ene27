#include <fstream>
#include <sstream>
#include <string>
#include <cctype>
#include <cstring>
#include "nodo.h"

using namespace std;

// Proyecto: Laberinto de la Llave
// Responsable: Equipo 4
// Lista enlazada de partidas, lectura de registros.csv, ordenamiento, busqueda
// y escritura de ranking.csv.

// ---------------------------------------------------------------
// LISTA ENLAZADA
// ---------------------------------------------------------------

// Inserta una copia de la partida AL FINAL de la lista. O(1): se usa el puntero a la cola.
void insertarAlFinal(Lista& lista, const Partida& nueva) {

    Partida* nodoNuevo = new Partida;   // reserva en el HEAP

    strncpy(nodoNuevo->apodo, nueva.apodo, sizeof(nodoNuevo->apodo) - 1);
    nodoNuevo->apodo[sizeof(nodoNuevo->apodo) - 1] = '\0';

    nodoNuevo->nivel = nueva.nivel;

    strncpy(nodoNuevo->resultado, nueva.resultado, sizeof(nodoNuevo->resultado) - 1);
    nodoNuevo->resultado[sizeof(nodoNuevo->resultado) - 1] = '\0';

    nodoNuevo->tiempo = nueva.tiempo;
    nodoNuevo->siguiente = nullptr;

    if (lista.cabeza == nullptr) {      // lista vacia: el nodo es cabeza y cola
        lista.cabeza = nodoNuevo;
    } else {
        lista.cola->siguiente = nodoNuevo;
    }

    lista.cola = nodoNuevo;
    lista.tamano++;
}

// Libera todos los nodos y deja la lista vacia
void liberarLista(Lista& lista) {

    Partida* actual = lista.cabeza;

    while (actual != nullptr) {
        Partida* temporal = actual;
        actual = actual->siguiente;
        delete temporal;                // devuelve el nodo al HEAP
    }

    lista.cabeza = nullptr;
    lista.cola = nullptr;
    lista.tamano = 0;
}

// Despues de reordenar los enlaces, recalcula la cola
static void recalcularCola(Lista& lista) {

    lista.cola = lista.cabeza;

    while (lista.cola != nullptr && lista.cola->siguiente != nullptr) {
        lista.cola = lista.cola->siguiente;
    }
}

// ---------------------------------------------------------------
// LECTURA DE registros.csv  (<fstream> + <sstream>)
// ---------------------------------------------------------------

static string quitarEspacios(const string& texto) {

    size_t inicio = 0;
    size_t fin = texto.size();

    while (inicio < fin && isspace((unsigned char)texto[inicio])) {
        inicio++;
    }

    while (fin > inicio && isspace((unsigned char)texto[fin - 1])) {
        fin--;
    }

    return texto.substr(inicio, fin - inicio);
}

static string aMayusculas(string texto) {

    for (size_t i = 0; i < texto.size(); i++) {
        texto[i] = (char)toupper((unsigned char)texto[i]);
    }

    return texto;
}

static bool convertirEntero(const string& texto, int& valor) {

    if (texto.empty()) {
        return false;
    }

    try {
        size_t usados = 0;
        valor = stoi(texto, &usados);
        return usados == texto.size();
    }
    catch (...) {
        return false;
    }
}

// Separa la linea con un stringstream en EXACTAMENTE 4 campos (apodo,nivel,resultado,tiempo)
static bool separarCampos(const string& linea, string campos[4]) {

    stringstream ss(linea);
    string campo;
    int cantidad = 0;

    while (getline(ss, campo, ',')) {
        if (cantidad == 4) {
            return false;               // mas de 4 campos
        }
        campos[cantidad++] = campo;
    }

    // "a,b,c," deja un 4to campo vacio que getline no devuelve
    if (!linea.empty() && linea.back() == ',' && cantidad == 3) {
        campos[cantidad++] = "";
    }

    return cantidad == 4;
}

// Es la linea de encabezado "apodo,nivel,resultado,tiempo"?
static bool esEncabezado(const string& linea) {

    string campos[4];

    if (!separarCampos(linea, campos)) {
        return false;
    }

    return aMayusculas(quitarEspacios(campos[0])) == "APODO"
        && aMayusculas(quitarEspacios(campos[1])) == "NIVEL";
}

bool leerRegistros(const string& ruta, Lista& lista, int& leidas, int& validas) {

    leidas = 0;
    validas = 0;

    ifstream archivo(ruta);

    if (!archivo.is_open()) {
        return false;
    }

    string linea;
    bool primeraLinea = true;

    while (getline(archivo, linea)) {

        // quitar \r de archivos creados en Windows
        linea = quitarEspacios(linea);

        // lineas vacias (incluidas las finales) se descartan
        if (linea.empty()) {
            continue;
        }

        // el encabezado (solo puede ser la primera linea con contenido) se descarta
        if (primeraLinea) {
            primeraLinea = false;
            if (esEncabezado(linea)) {
                continue;
            }
        }

        leidas++;

        string campos[4];

        if (!separarCampos(linea, campos)) {
            continue;
        }

        string apodo = quitarEspacios(campos[0]);
        string nivelTexto = quitarEspacios(campos[1]);
        string resultado = aMayusculas(quitarEspacios(campos[2]));
        string tiempoTexto = quitarEspacios(campos[3]);

        int nivel = 0;
        int tiempo = 0;

        // apodo (1 a 20), nivel 1 a 3, resultado VICTORIA o DERROTA, tiempo entero > 0
        if (apodo.empty() || apodo.length() > 20) {
            continue;
        }

        if (!convertirEntero(nivelTexto, nivel) || nivel < 1 || nivel > 3) {
            continue;
        }

        if (resultado != "VICTORIA" && resultado != "DERROTA") {
            continue;
        }

        if (!convertirEntero(tiempoTexto, tiempo) || tiempo <= 0) {
            continue;
        }

        Partida nueva{};
        strncpy(nueva.apodo, apodo.c_str(), sizeof(nueva.apodo) - 1);
        strncpy(nueva.resultado, resultado.c_str(), sizeof(nueva.resultado) - 1);
        nueva.nivel = nivel;
        nueva.tiempo = tiempo;
        nueva.siguiente = nullptr;

        insertarAlFinal(lista, nueva);
        validas++;
    }

    return true;
}

// ---------------------------------------------------------------
// PROCESAMIENTO
// ---------------------------------------------------------------

// Lista nueva solo con victorias, dejando el menor tiempo de cada (apodo, nivel).
// Por cada registro recorre la lista de mejores: O(n * g), g = grupos distintos.
Lista filtrarMejoresVictorias(const Lista& origen) {

    Lista mejores;

    for (Partida* actual = origen.cabeza; actual != nullptr; actual = actual->siguiente) {

        if (strcmp(actual->resultado, "VICTORIA") != 0) {
            continue;
        }

        Partida* existente = mejores.cabeza;

        while (existente != nullptr) {
            if (strcmp(existente->apodo, actual->apodo) == 0 && existente->nivel == actual->nivel) {
                break;
            }
            existente = existente->siguiente;
        }

        if (existente == nullptr) {
            insertarAlFinal(mejores, *actual);
        }
        else if (actual->tiempo < existente->tiempo) {
            existente->tiempo = actual->tiempo;
        }
    }

    return mejores;
}

// true si a va ANTES que b: primero el nivel menor y, en el mismo nivel, el menor tiempo
static bool vaAntes(const Partida* a, const Partida* b) {

    if (a->nivel != b->nivel) {
        return a->nivel < b->nivel;
    }

    return a->tiempo < b->tiempo;
}

// Ordenamiento por insercion sobre la lista enlazada (estable).
// Saca el primer nodo de la lista desordenada y lo inserta en su lugar dentro de la ordenada.
void ordenarPorInsercion(Lista& lista) {

    Partida* desordenada = lista.cabeza;
    Partida* ordenada = nullptr;

    while (desordenada != nullptr) {

        Partida* nodo = desordenada;
        desordenada = desordenada->siguiente;

        if (ordenada == nullptr || vaAntes(nodo, ordenada)) {
            nodo->siguiente = ordenada;
            ordenada = nodo;
        }
        else {
            Partida* actual = ordenada;

            while (actual->siguiente != nullptr && !vaAntes(nodo, actual->siguiente)) {
                actual = actual->siguiente;
            }

            nodo->siguiente = actual->siguiente;
            actual->siguiente = nodo;
        }
    }

    lista.cabeza = ordenada;
    recalcularCola(lista);
}

// Mezcla dos listas ya ordenadas (estable: ante empate sale primero la de la izquierda)
static Partida* mezclar(Partida* a, Partida* b) {

    Partida cabecera{};            // nodo ficticio en el STACK
    Partida* fin = &cabecera;

    while (a != nullptr && b != nullptr) {
        if (vaAntes(b, a)) {
            fin->siguiente = b;
            b = b->siguiente;
        } else {
            fin->siguiente = a;
            a = a->siguiente;
        }
        fin = fin->siguiente;
    }

    fin->siguiente = (a != nullptr) ? a : b;

    return cabecera.siguiente;
}

static Partida* mergeSort(Partida* cabeza) {

    if (cabeza == nullptr || cabeza->siguiente == nullptr) {
        return cabeza;
    }

    // dividir en dos mitades con puntero lento y rapido
    Partida* lento = cabeza;
    Partida* rapido = cabeza->siguiente;

    while (rapido != nullptr && rapido->siguiente != nullptr) {
        lento = lento->siguiente;
        rapido = rapido->siguiente->siguiente;
    }

    Partida* segunda = lento->siguiente;
    lento->siguiente = nullptr;

    return mezclar(mergeSort(cabeza), mergeSort(segunda));
}

void ordenarPorMerge(Lista& lista) {

    lista.cabeza = mergeSort(lista.cabeza);
    recalcularCola(lista);
}

// ---------------------------------------------------------------
// SALIDA Y BUSQUEDA
// ---------------------------------------------------------------

bool escribirRanking(const Lista& ranking, const string& ruta) {

    ofstream salida(ruta);

    if (!salida.is_open()) {
        return false;
    }

    salida << "nivel,posicion,apodo,tiempo\n";

    int nivelActual = 0;
    int posicion = 0;

    for (Partida* actual = ranking.cabeza; actual != nullptr; actual = actual->siguiente) {

        if (actual->nivel != nivelActual) {
            nivelActual = actual->nivel;
            posicion = 0;
        }

        posicion++;
        salida << actual->nivel << ',' << posicion << ',' << actual->apodo << ',' << actual->tiempo << '\n';
    }

    salida.close();
    return !salida.fail();
}

int buscarPorApodo(const Lista& ranking, const string& apodo, const string& ruta) {

    ofstream salida(ruta);

    if (!salida.is_open()) {
        return -1;
    }

    salida << "nivel,posicion,apodo,tiempo\n";

    string buscado = aMayusculas(quitarEspacios(apodo));
    int encontrados = 0;
    int nivelActual = 0;
    int posicion = 0;

    // Busqueda lineal O(n): mejor caso O(1) si es el primero y se corta; aqui se
    // recorre todo porque un jugador puede aparecer en hasta 3 niveles.
    for (Partida* actual = ranking.cabeza; actual != nullptr; actual = actual->siguiente) {

        if (actual->nivel != nivelActual) {
            nivelActual = actual->nivel;
            posicion = 0;
        }

        posicion++;

        if (aMayusculas(actual->apodo) == buscado) {
            salida << actual->nivel << ',' << posicion << ',' << actual->apodo << ',' << actual->tiempo << '\n';
            encontrados++;
        }
    }

    salida.close();
    return salida.fail() ? -1 : encontrados;
}

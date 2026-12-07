
import socket
import json
import time

from game_logic import obtener_preguntas, comprobar_respuesta, obtener_mensaje

HOST = "0.0.0.0"  # Permite que otros equipos de la red se conecten al servidor.
PUERTO = 5000  # Puerto por el que se comunicarán clientes y servidor.


# Envía y recibe mensajes en formato JSON a través de la conexión.
def enviar(conexion, datos):
    mensaje = json.dumps(datos) + "\n"  # Convierte los datos de Python a formato JSON.
    conexion.sendall(mensaje.encode("utf-8"))  # Envía los datos convertidos a través de la conexión.


def recibir(archivo):
    mensaje = archivo.readline()  # Lee el mensaje que envía el cliente.

    if not mensaje:
        raise ConnectionError("El jugador se desconectó")  # Genera un error si el jugador deja de enviar información.

    return json.loads(mensaje)  # Convierte el mensaje recibido de JSON a datos de Python.


# Cierra correctamente la conexión y el archivo de un jugador.
def cerrar_jugador(jugador):
    try:
        jugador["archivo"].close()  # Cierra el archivo utilizado para recibir mensajes.
    except:
        pass

    try:
        jugador["conexion"].close()  # Cierra la conexión del jugador.
    except:
        pass


# Avisa al jugador que continúa conectado cuando el otro abandona la partida.
def avisar_desconexion(jugadores, desconectado):
    otro = jugadores[1] if desconectado == jugadores[0] else jugadores[0]  # Identifica al jugador que sigue conectado.

    try:
        enviar(otro["conexion"], {
            "tipo": "desconexion",
            "mensaje": desconectado["nombre"] + " salió de la partida",
            "ganador": "El ganador es " + otro["nombre"]
        })  # Envía el aviso de desconexión y anuncia al jugador restante como ganador.
        print("Se avisó a", otro["nombre"], "que es el ganador.")
    except:
        print("No se pudo enviar el aviso de desconexión.")  # Informa si tampoco se pudo contactar al otro jugador.


# Prepara el servidor para aceptar conexiones entrantes.
def iniciar_servidor():
    print("================================")
    print("       SERVIDOR DEL JUEGO")
    print("================================")

    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)  # Crea el socket que permitirá comunicarse con los clientes.
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Permite reutilizar el puerto cuando se reinicia el servidor.

    servidor.bind((HOST, PUERTO))  # Asigna al servidor una dirección y un puerto para recibir conexiones.
    servidor.listen(2)  # Deja al servidor preparado para aceptar hasta dos conexiones pendientes.

    print("Servidor iniciado")
    print("Esperando jugadores...")

    jugadores = []  # Lista donde se guardarán los datos de los dos jugadores.
    desconexion = False  # Indica si alguno de los jugadores abandona la partida.

    try:

        # Acepta a dos jugadores, recibe sus nombres y guarda sus conexiones y puntajes.
        for i in range(2):
            conexion, direccion = servidor.accept()  # Espera hasta que un cliente se conecte.

            archivo = conexion.makefile("r", encoding="utf-8")  # Prepara la conexión para leer los mensajes del cliente.

            nombre = recibir(archivo)["nombre"]  # Recibe el nombre del jugador.

            jugador = {
                "conexion": conexion,
                "archivo": archivo,
                "nombre": nombre,
                "puntos": 0
            }

            jugadores.append(jugador)  # Guarda los datos del jugador en la lista.

            print(nombre, "se conectó desde", direccion)

            enviar(conexion, {
                "tipo": "esperando",
                "mensaje": "Esperando al segundo jugador"
            })  # Informa al jugador que debe esperar mientras se conecta el otro.

        print("\nLos dos jugadores están conectados")

        # Pide una categoría válida y obtiene las preguntas correspondientes.
        print("\nSeleccione una categoría")
        print("1. Cultura general")
        print("2. Ingeniería en Sistemas")

        categoria = input("Escribe la categoría: ")

        while categoria not in ["1", "2"]:
            print("Opción no válida")
            categoria = input("Escribe la categoría: ")

        if categoria == "1":
            print("Elegiste Cultura General")
        else:
            print("Elegiste Ingeniería en Sistemas")

        preguntas = obtener_preguntas(categoria)  # Obtiene las preguntas de la categoría elegida.

        # Avisa a ambos clientes que la partida comienza y comunica la categoría.
        for jugador in jugadores:
            enviar(jugador["conexion"], {
                "tipo": "inicio",
                "categoria": categoria
            })

        numero = 1  # Guarda el número de la pregunta actual.

        # Recorre las preguntas; ambos jugadores reciben la misma pregunta en cada ronda.
        for pregunta in preguntas:

            print("\nPregunta", numero, ":", pregunta[0])

            # Envía la misma pregunta a los dos jugadores.
            for jugador in jugadores:
                enviar(jugador["conexion"], {
                    "tipo": "pregunta",
                    "numero": numero,
                    "texto": pregunta[0],
                    "opciones": pregunta[1]
                })

            respuestas = []  # Guarda los resultados de las respuestas de esta ronda.

            # Recibe cada respuesta, comprueba si es correcta y actualiza el puntaje.
            for jugador in jugadores:
                try:
                    datos = recibir(jugador["archivo"])  # Recibe la respuesta del jugador.
                    respuesta = datos["respuesta"]  # Extrae la opción que seleccionó el jugador.

                    correcta = comprobar_respuesta(respuesta, pregunta)  # Comprueba si la respuesta es correcta.

                    if correcta:
                        jugador["puntos"] += 1  # Aumenta un punto si la respuesta es correcta.

                    respuestas.append({
                        "jugador": jugador,
                        "correcta": correcta
                    })  # Guarda el resultado para enviarlo después.

                except (ConnectionError, OSError, json.JSONDecodeError, KeyError):
                    print(jugador["nombre"], "se desconectó")

                    avisar_desconexion(jugadores, jugador)  # Avisa al jugador que sigue conectado.
                    desconexion = True  # Indica que la partida debe terminar.
                    break  # Deja de esperar respuestas porque un jugador se desconectó.

            if desconexion:
                break  # Termina el recorrido de las preguntas.

            # Envía a cada jugador el resultado y sus puntos actuales.
            for resultado in respuestas:
                jugador = resultado["jugador"]

                mensaje = obtener_mensaje(resultado["correcta"])  # Obtiene el mensaje según la respuesta.

                enviar(jugador["conexion"], {
                    "tipo": "resultado",
                    "mensaje": mensaje,
                    "correcta": resultado["correcta"],
                    "puntos": jugador["puntos"]
                })  # Envía el mensaje correspondiente y el puntaje actualizado.

                print(jugador["nombre"], ":", mensaje)

            time.sleep(5)  # Espera 5 segundos para que ambos jugadores vean el resultado.

            numero += 1  # Aumenta el número para pasar a la siguiente pregunta.

        # Determina quién ganó cuando la partida termina normalmente.
        if not desconexion:
            if jugadores[0]["puntos"] > jugadores[1]["puntos"]:
                ganador = "El ganador es " + jugadores[0]["nombre"]

            elif jugadores[1]["puntos"] > jugadores[0]["puntos"]:
                ganador = "El ganador es " + jugadores[1]["nombre"]

            else:
                ganador = "Hay un empate"

            # Envía los puntajes finales y el ganador a los dos jugadores.
            print("\nRESULTADOS FINALES")

            for jugador in jugadores:
                enviar(jugador["conexion"], {
                    "tipo": "final",
                    "mensaje": "La partida ha terminado",
                    "ganador": ganador,
                    "puntos": jugador["puntos"]
                })

                print(jugador["nombre"], "obtuvo", jugador["puntos"], "puntos")

            print(ganador)

    except (ConnectionError, OSError, json.JSONDecodeError, KeyError, ValueError) as error:

        # Informa si se pierde una conexión o si ocurre un error de datos o del sistema.
        print("Error en el servidor:", error)

    finally:

        # Cierra las conexiones de los jugadores y el servidor al terminar.
        for jugador in jugadores:
            cerrar_jugador(jugador)

        servidor.close()  # Cierra el socket del servidor.

        print("\nServidor cerrado")


if __name__ == "__main__":
    iniciar_servidor()  # Ejecuta el servidor cuando se inicia este archivo.

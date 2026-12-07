
# SABE O NO SABE - version con interfaz grafica (tkinter)
# Las preguntas vienen de game_logic.py y el modo LAN usa el servidor de server.py

import tkinter as tk
import socket, threading, json, os, sys, subprocess

# Busca game_logic.py, server.py y musica.wav en la misma carpeta de este archivo
CARPETA = os.path.dirname(os.path.abspath(__file__)) # Obtiene la ubicación de este archivo.
sys.path.insert(0, CARPETA) # Agrega esa ubicación para poder importar otros archivos del proyecto.

from game_logic import obtener_preguntas, comprobar_respuesta, obtener_mensaje # Usamos las funciones de game_logic.py

# ---------------- COLORES ----------------
FONDO = "#1E1B2E"      # azul noche: descansa la vista y combina con la musica oscura
TARJETA = "#2A2640"    # un tono mas claro para separar las zonas
ACENTO = "#7C5CFF"     # morado: botones principales, llama la atencion sin cansar
TEXTO = "#F4F1FF"      # casi blanco: buen contraste para leer
CORRECTO = "#2EC4B6"   # verde agua: respuesta correcta
INCORRECTO = "#FF6B6B" # coral: respuesta incorrecta (menos agresivo que rojo puro)

# ---------------- MUSICA ----------------
# Reproduce musica.wav en bucle (en Windows)
RUTA_MUSICA = os.path.join(CARPETA, "musica.wav") # Construye la ruta del archivo de música.
musica_activa = False

def musica(encender):
    global musica_activa # Permite modificar la variable musica_activa desde esta función.
    if not os.path.exists(RUTA_MUSICA) or not sys.platform.startswith("win"):
        return
    import winsound
    musica_activa = encender
    if encender:
        winsound.PlaySound(RUTA_MUSICA, winsound.SND_FILENAME | winsound.SND_ASYNC | winsound.SND_LOOP) # Reproduce la música sin detener la interfaz y la mantiene en bucle.
    else:
        winsound.PlaySound(None, 0) # Detiene la reproducción de música.

# ---------------- VENTANA Y AYUDAS ----------------
ventana = tk.Tk()
ventana.title("Sabe o No Sabe")
ventana.geometry("640x540")
ventana.configure(bg=FONDO)

def limpiar():
    for w in ventana.winfo_children(): # Recorre todos los elementos que están dentro de la ventana.
        if w is not boton_musica:
            w.destroy() # Elimina los elementos de la pantalla, excepto el botón de música.

def texto(t, tam=14, color=TEXTO, negrita=False):
    l = tk.Label(ventana, text=t, bg=FONDO, fg=color, wraplength=580,
                 font=("Arial", tam, "bold" if negrita else "normal"))
    l.pack(pady=6)
    return l # Devuelve la etiqueta creada para poder utilizarla después.

def boton(t, accion, color=ACENTO):
    b = tk.Button(ventana, text=t, command=accion, bg=color, fg=TEXTO, activebackground=TARJETA,
                  activeforeground=TEXTO, font=("Arial", 13, "bold"), relief="flat", width=32, pady=6, cursor="hand2")
    b.pack(pady=5)
    return b # Devuelve el botón creado.

def campo(etiqueta):
    texto(etiqueta, 12)
    e = tk.Entry(ventana, font=("Arial", 13), justify="center", bg=TARJETA, fg=TEXTO, insertbackground=TEXTO, relief="flat")
    e.pack(ipady=4)
    return e # Devuelve el campo para poder leer lo que escribe el jugador.

# Muestra una pregunta con sus 4 botones (la usan el modo Local y el modo LAN)
def mostrar_pregunta(marcador, numero, pregunta, opciones, al_responder, turno=""):
    limpiar()
    texto(marcador, 12, CORRECTO)
    texto(f"Pregunta {numero} de 10", 11)
    texto(pregunta, 17, negrita=True)
    if turno:
        texto(turno, 13, ACENTO, True)
    botones = []
    for i, opcion in enumerate(opciones): # Recorre las cuatro opciones de respuesta.
        botones.append(boton(f"{i + 1}. {opcion}", lambda r=str(i + 1): al_responder(r), TARJETA)) # Crea un botón por opción y guarda el número elegido.
    return botones # Devuelve los cuatro botones para poder cambiar su estado o color.

def cambiar_musica():
    musica(not musica_activa) # Invierte el estado: si está encendida la apaga y viceversa.
    boton_musica.config(text="♪ Música: " + ("ON" if musica_activa else "OFF"))

boton_musica = tk.Button(ventana, text="♪ Música: OFF", command=cambiar_musica, bg=TARJETA, fg=TEXTO,
                         relief="flat", font=("Arial", 10), cursor="hand2")
boton_musica.place(relx=1.0, x=-10, y=10, anchor="ne")

# ---------------- MENU PRINCIPAL ----------------
def menu():
    limpiar()
    texto("SABE O NO SABE", 30, ACENTO, True).pack(pady=(50, 5))
    texto("Bienvenido a nuestro juego")
    tk.Frame(ventana, height=20, bg=FONDO).pack()
    boton("Jugar Local (2 jugadores)", pantalla_local)
    boton("Jugar por LAN", pantalla_lan)
    boton("Salir", salir, TARJETA)

# ---------------- MODO LOCAL ----------------
def pantalla_local():
    limpiar()
    texto("Modo Local", 22, ACENTO, True)
    e1 = campo("Nombre del jugador 1")
    e2 = campo("Nombre del jugador 2")
    texto("¡Escoge la temática!", 12)

    def empezar(cat):
        n1, n2 = e1.get().strip() or "Jugador 1", e2.get().strip() or "Jugador 2" # Obtiene los nombres y coloca uno predeterminado si están vacíos.
        juego_local([n1, n2], obtener_preguntas(cat))  # preguntas de game_logic.py

    boton("Cultura General", lambda: empezar("1"))
    boton("Ingeniería en Sistemas", lambda: empezar("2"))
    boton("Volver", menu, TARJETA)

def juego_local(nombres, preguntas):
    puntos = [0, 0] # Guarda los puntos de los dos jugadores.
    estado = {"num": 0, "turno": 0, "botones": []} # Guarda la pregunta actual, el turno y los botones.

    def mostrar():
        p = preguntas[estado["num"]] # Obtiene la pregunta que corresponde al número actual.
        estado["botones"] = mostrar_pregunta(f"{nombres[0]}: {puntos[0]}   |   {nombres[1]}: {puntos[1]}",
                                             estado["num"] + 1, p[0], p[1], responder, "Turno de " + nombres[estado["turno"]])

    def responder(r):
        botones = estado["botones"]
        for b in botones:
            b.config(state="disabled")
        correcta = comprobar_respuesta(r, preguntas[estado["num"]]) # Comprueba la respuesta usando la función de game_logic.py.

        mensaje = obtener_mensaje(correcta) # Obtiene un mensaje aleatorio según si acertó o se equivocó.

        texto(mensaje, 15, CORRECTO if correcta else INCORRECTO, True)
        if correcta:
            puntos[estado["turno"]] += 1
            botones[int(r) - 1].config(bg=CORRECTO) # Cambia a verde el botón que seleccionó el jugador.
        else:
            botones[int(r) - 1].config(bg=INCORRECTO) # Cambia a rojo el botón que seleccionó el jugador.
        ventana.after(3000, siguiente) # Espera 3000 milisegundos (3 segundos) antes de pasar al siguiente turno.

    def siguiente():
        if estado["turno"] == 0:
            estado["turno"] = 1
        else:
            estado["turno"] = 0
            estado["num"] += 1 # Cuando termina el turno del segundo jugador, avanza a la siguiente pregunta.
        if estado["num"] < len(preguntas):
            mostrar()
        else:
            resultados(nombres, puntos) # Si ya no quedan preguntas, muestra los resultados.

    mostrar()

def resultados(nombres, puntos):
    limpiar()
    texto("Resultados", 26, ACENTO, True).pack(pady=(50, 10))
    texto(f"{nombres[0]} obtuvo {puntos[0]} puntos", 15)
    texto(f"{nombres[1]} obtuvo {puntos[1]} puntos", 15)
    if puntos[0] > puntos[1]:
        ganador = "El ganador es " + nombres[0]
    elif puntos[1] > puntos[0]:
        ganador = "El ganador es " + nombres[1]
    else:
        ganador = "Hay un empate"
    texto(ganador, 20, CORRECTO, True)
    texto("Gracias por jugar Sabe o No Sabe", 12)
    boton("Volver al menú", menu)

# ---------------- MODO LAN ----------------
# El jugador 1 abre server.py (el servidor que ya tenemos) y los dos se conectan desde esta ventana.
# Esta parte hace lo mismo que cliente.py, pero con botones en vez de escribir en la consola.
conexion = None
mensajes = []  # aqui se guardan los mensajes que manda server.py

def abrir_servidor():
    # Abre server.py en otra consola (ventana negra) para no congelar esta ventana
    python = sys.executable.replace("pythonw.exe", "python.exe") # Busca el ejecutable de Python que se utilizará.
    if sys.platform.startswith("win"):
        subprocess.Popen([python, "server.py"], cwd=CARPETA, creationflags=subprocess.CREATE_NEW_CONSOLE) # Abre el servidor en otra consola de Windows.
    else:
        subprocess.Popen([python, "server.py"], cwd=CARPETA)

IP_CABLE = "192.168.10.1"  # IP fija de la compu del jugador 1 en el cable cruzado (ver LEEME.txt)

def obtener_ip_local():
    """Intenta detectar la IP de la red local que deben usar otros jugadores."""
    prueba = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) # Crea un socket para consultar qué conexión de red utilizaría el equipo.
    try:
        # No envía datos; solo consulta qué interfaz usaría la ruta de red.
        prueba.connect(("8.8.8.8", 80))
        return prueba.getsockname()[0] # Obtiene la dirección IP local utilizada por esa conexión.
    except OSError:
        # Respaldo útil en un cable directo sin puerta de enlace.
        try:
            direcciones = socket.gethostbyname_ex(socket.gethostname())[2] # Obtiene las direcciones IP asociadas al nombre del equipo.
            candidatas = [ip for ip in direcciones if not ip.startswith("127.")] # Descarta las direcciones locales que no sirven para otros equipos.
            if IP_CABLE in candidatas:
                return IP_CABLE
            if candidatas:
                return candidatas[0] # Si encuentra una IP disponible, devuelve la primera.
        except OSError:
            pass
        return IP_CABLE
    finally:
        prueba.close() # Cierra el socket utilizado para consultar la IP.

def enviar(datos):
    conexion.sendall((json.dumps(datos) + "\n").encode("utf-8")) # Convierte los datos a JSON, a bytes y los envía al servidor.

def escuchar():
    # Corre aparte y guarda todo lo que llega del servidor
    try:
        for linea in conexion.makefile("r", encoding="utf-8"): # Lee continuamente los mensajes que llegan desde el servidor.
            mensajes.append(json.loads(linea)) # Convierte cada mensaje recibido a datos de Python y lo guarda en la lista.
    except OSError:
        pass
    mensajes.append({"tipo": "error"}) # Avisa al programa que se perdió la conexión.

def pantalla_lan():
    limpiar()
    texto("Modo LAN (misma red Wi-Fi o cable)", 22, ACENTO, True)
    e_nombre = campo("Tu nombre:")
    texto("JUGADOR 1: crea la partida", 12, CORRECTO, True)
    boton("Crear partida", lambda: crear(e_nombre.get().strip() or "Jugador 1"))
    texto("JUGADOR 2: se une al jugador 1", 12, CORRECTO, True)
    e_ip = campo("IP que aparece en la ventana del jugador 1 (127.0.0.1 para esta misma PC)")
    texto("En una sola PC puedes dejar la IP vacía para probar.", 10)
    def unirse():
        ip = e_ip.get().strip()
        ips = [ip] if ip else [IP_CABLE, "127.0.0.1"] # Si no escriben una IP, intenta primero la del cable y luego la de esta misma computadora.
        conectar(e_nombre.get().strip() or "Jugador 2", ips)
    boton("Unirse a partida", unirse, CORRECTO)
    boton("Volver", menu, TARJETA)

def crear(nombre):
    abrir_servidor()
    limpiar()
    texto("Abriendo el servidor...", 16, ACENTO, True).pack(pady=100)
    ventana.after(3000, lambda: conectar(nombre, ["127.0.0.1"], True))  # el jugador 1 entra solo al lobby

def conectar(nombre, ips, es_creador=False):
    global conexion # Permite guardar en esta variable la conexión que se establece.
    mensajes.clear() # Borra mensajes anteriores para comenzar una partida nueva.
    limpiar()
    texto("Conectando...", 16, ACENTO, True).pack(pady=100)
    ventana.update()  # muestra el mensaje antes de esperar la conexion
    conexion = None
    error_conexion = None
    for ip in ips: # Prueba las direcciones IP disponibles hasta conseguir una conexión.
        try:
            conexion = socket.create_connection((ip, 5000), timeout=3)  # 5000 es el puerto de server.py
            conexion.settimeout(None) # Quita el límite de tiempo para que la conexión pueda seguir esperando mensajes.
            break # Detiene el intento porque ya se logró conectar.
        except OSError as error:
            error_conexion = error
            conexion = None
    if conexion is None:
        limpiar()
        texto("No se pudo conectar con el jugador 1", 16, INCORRECTO, True).pack(pady=40)
        texto("IP intentada: " + (", ".join(ips) if ips else "ninguna"), 12)
        texto("Comprueba que ambos equipos estén en la misma red, que el servidor siga abierto y que el firewall permita Python en el puerto 5000.", 12)
        if error_conexion:
            texto("Detalle: " + str(error_conexion), 10, INCORRECTO)
        boton("Volver", pantalla_lan, TARJETA)
        return # Detiene la función porque no se pudo conectar.
    enviar({"nombre": nombre})  # lo primero que pide server.py es el nombre
    threading.Thread(target=escuchar, daemon=True).start() # Ejecuta la recepción de mensajes en otro hilo para no bloquear la interfaz.
    limpiar()
    texto("LOBBY", 26, ACENTO, True).pack(pady=(50, 10))
    texto("Conectado como: " + nombre, 15, CORRECTO)
    if es_creador:  # solo lo ve el jugador 1
        texto("Esperando que el jugador 2 pulse Unirse...", 13)
        texto("IP para compartir: " + obtener_ip_local(), 15, CORRECTO, True)
        texto("Si usan cable directo configurado manualmente, comparte " + IP_CABLE, 10)
        texto("Cuando entre, elige la categoria en la ventana negra del servidor", 12, ACENTO)
    juego_lan(nombre)

def juego_lan(nombre):
    estado = {"botones": [], "respuesta": "1", "puntos": 0} # Guarda los botones, la respuesta elegida y los puntos del jugador.

    def revisar():
        # Revisa cada 6000 ms si llego algo del servidor y lo muestra
        if not mensajes:
            ventana.after(200, revisar) # Si todavía no hay mensajes, vuelve a revisar después de 6 segundos.
            return
        datos = mensajes.pop(0) # Extrae el primer mensaje recibido para procesarlo.

        if datos["tipo"] == "esperando":
            texto(datos["mensaje"] + "...", 13)

        elif datos["tipo"] == "inicio":
            limpiar()
            categoria = "Cultura General" if datos.get("categoria", "1") == "1" else "Ingenieria en Sistemas" # Traduce el número de categoría a su nombre.
            texto("¡La partida ha comenzado!", 20, ACENTO, True).pack(pady=(80, 10))
            texto("Categoria: " + categoria, 15, CORRECTO)

        elif datos["tipo"] == "pregunta":
            estado["botones"] = mostrar_pregunta(nombre + ": " + str(estado["puntos"]) + " puntos",
                                                 datos["numero"], datos.get("texto", datos.get("pregunta", "")), datos["opciones"], responder)

        elif datos["tipo"] == "resultado":
            estado["puntos"] = datos["puntos"]
            color = CORRECTO if datos["correcta"] else INCORRECTO # Escoge el color según si la respuesta fue correcta o incorrecta.
            estado["botones"][int(estado["respuesta"]) - 1].config(bg=color) # Colorea el botón que seleccionó el jugador.
            texto(datos["mensaje"], 15, color, True)

        elif datos["tipo"] == "desconexion":
            limpiar()
            texto("¡PARTIDA TERMINADA!", 25, INCORRECTO, True).pack(pady=(70, 15))
            texto(datos.get("mensaje", "El otro jugador se desconectó."), 17, TEXTO, True)
            texto(datos.get("ganador", "No se pudo determinar el ganador."), 22, CORRECTO, True).pack(pady=20)
            texto("El otro jugador se desconectó.", 12)
            boton("Volver al menú", menu)
            return # Termina la revisión porque un jugador se desconectó.

        elif datos["tipo"] == "final":
            limpiar()
            texto("Resultados finales", 26, ACENTO, True).pack(pady=(60, 10))
            texto(nombre + " obtuvo " + str(datos["puntos"]) + " puntos de 10", 16)
            texto(datos["ganador"], 20, CORRECTO, True)  # server.py ahora manda el ganador
            texto("Gracias por jugar Sabe o No Sabe", 12)
            boton("Volver al menú", menu)
            return # Termina la revisión porque la partida ya finalizó.

        else:
            limpiar()
            texto("Se perdió la conexión con el servidor", 16, INCORRECTO, True).pack(pady=80)
            boton("Volver al menú", menu)
            return # Detiene la revisión cuando se pierde la conexión.

        ventana.after(200, revisar) # Revisa los mensajes cada 200 milisegundos.

    def responder(r):
        for b in estado["botones"]:
            b.config(state="disabled")  # para no responder dos veces
        estado["respuesta"] = r
        enviar({"respuesta": r}) # Envía la respuesta seleccionada al servidor.
        texto("Esperando al otro jugador...", 11)

    revisar()

# ---------------- SALIR ----------------
def salir():
    musica(False)
    ventana.destroy() # Cierra la ventana principal del juego.

ventana.protocol("WM_DELETE_WINDOW", salir) # Ejecuta salir() cuando el usuario pulsa la X de la ventana.
menu()
musica(True)
boton_musica.config(text="♪ Música: " + ("ON" if musica_activa else "OFF"))
ventana.mainloop() # Mantiene abierta la ventana y permite que funcione la interfaz gráfica.

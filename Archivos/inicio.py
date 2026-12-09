"""inicio.py - Ventanas de inicio de Batalla Naval (tkinter).

Una sola ventana con varias pantallas:
  1) Principal: nombre del jugador y selección de modo.
  2) Crear partida: elegir puerto, mostrar la IP y esperar al Jugador 2.
  3) Unirse a partida: IP y puerto del Jugador 1.

mostrar() devuelve un diccionario con lo que eligió el jugador:
  {"modo": "local" | "red", "conexion", "soy_anfitrion", "nombre", "nombre_rival"}
o None si cerró la ventana (salir del programa).

Las esperas de red (aceptar, conectar, intercambiar nombres) se hacen en un hilo
y el resultado llega por una cola que la ventana revisa cada 100 ms, para que no se
congele.
"""

import os
import queue
import threading
import tkinter as tk
import tkinter.font as tkfont

import client
import server
from interfaz import (COLOR_FONDO, COLOR_PANEL, COLOR_TEXTO, COLOR_TENUE, COLOR_MARCO,
                      COLOR_ORO, COLOR_OK, COLOR_MAL, COLOR_APUNTAR, BotonPlano)

LARGO_MAX_NOMBRE = 14
ARCHIVO_NOMBRE = os.path.join(os.path.expanduser("~"), ".batalla_naval_nombre")


def leer_nombre_guardado():
    try:
        with open(ARCHIVO_NOMBRE, encoding="utf-8") as archivo:
            return archivo.read().strip()[:LARGO_MAX_NOMBRE]
    except OSError:
        return ""


def guardar_nombre(nombre):
    try:
        with open(ARCHIVO_NOMBRE, "w", encoding="utf-8") as archivo:
            archivo.write(nombre)
    except OSError:
        pass  # no es grave: solo no se recordará el nombre


def puerto_valido(texto):
    """Devuelve el puerto como número, o None si no es válido (1024 a 65535)."""
    texto = texto.strip()
    if texto == "":
        return server.PUERTO_POR_DEFECTO
    if texto.isdigit() and 1024 <= int(texto) <= 65535:
        return int(texto)
    return None


def intercambiar_nombres(conexion, mi_nombre):
    """Cada jugador envía su nombre y lee el del otro. Devuelve el nombre, o None si falla."""
    try:
        conexion.sock.settimeout(10)
        conexion.enviar({"tipo": "nombre", "nombre": mi_nombre})
        mensaje = conexion.recibir()
        conexion.sock.settimeout(None)
    except (OSError, ValueError):
        return None
    if not mensaje or mensaje.get("tipo") != "nombre":
        return None
    nombre = str(mensaje.get("nombre", "")).strip()[:LARGO_MAX_NOMBRE]
    return nombre or "Rival"


class Inicio:
    def __init__(self):
        self.resultado = None
        self.nombre = ""
        self.cancelar = None       # threading.Event mientras el anfitrión espera
        self.ocupado = False       # hay una espera de red en curso
        self.cola = queue.Queue()

        self.root = tk.Tk()
        self.root.title("Batalla Naval")
        self.root.configure(bg=COLOR_FONDO)
        self.root.resizable(False, False)
        self.root.protocol("WM_DELETE_WINDOW", self.salir)

        fuentes = tkfont.families()
        logo = "Helvetica"
        for nombre in ["Impact", "Arial Black", "Haettenschweiler", "DejaVu Sans"]:
            if nombre in fuentes:
                logo = nombre
                break
        familia = "Helvetica"
        for nombre in ["Segoe UI", "Helvetica Neue", "Helvetica", "DejaVu Sans"]:
            if nombre in fuentes:
                familia = nombre
                break
        self.f_logo = (logo, 34, "bold")
        self.f_titulo = (familia, 14, "bold")
        self.f_normal = (familia, 11, "normal")
        self.f_boton = (familia, 11, "bold")
        self.f_campo = (familia, 14, "normal")

        tk.Label(self.root, text="BATALLA NAVAL", font=self.f_logo, fg=COLOR_ORO,
                 bg=COLOR_FONDO).pack(pady=(24, 0))
        tk.Label(self.root, text="Hunde toda la flota rival", font=self.f_normal,
                 fg=COLOR_TENUE, bg=COLOR_FONDO).pack(pady=(0, 14))

        self.zona = tk.Frame(self.root, bg=COLOR_FONDO, width=440, height=330)
        self.zona.pack(padx=40, pady=(0, 24))
        self.zona.pack_propagate(False)

        self.pantalla_principal()

        self.root.update_idletasks()
        ancho, alto = self.root.winfo_reqwidth(), self.root.winfo_reqheight()
        x = max(0, (self.root.winfo_screenwidth() - ancho) // 2)
        y = max(0, (self.root.winfo_screenheight() - alto) // 3)
        self.root.geometry("%dx%d+%d+%d" % (ancho, alto, x, y))
        self.root.lift()
        self.root.focus_force()
        self.id_cola = self.root.after(100, self.revisar_cola)

    # ---------------- Utilidades de pantalla ----------------

    def limpiar(self):
        for hijo in self.zona.winfo_children():
            hijo.destroy()

    def etiqueta(self, texto, fuente=None, color=COLOR_TEXTO, **opciones):
        e = tk.Label(self.zona, text=texto, font=fuente or self.f_normal, fg=color,
                     bg=COLOR_FONDO, **opciones)
        e.pack(pady=(6, 2))
        return e

    def campo(self, valor=""):
        variable = tk.StringVar(value=valor)
        e = tk.Entry(self.zona, textvariable=variable, font=self.f_campo, justify="center",
                     bg=COLOR_PANEL, fg=COLOR_TEXTO, insertbackground=COLOR_TEXTO,
                     disabledbackground=COLOR_PANEL, disabledforeground=COLOR_TENUE,
                     relief="flat", highlightthickness=1, highlightbackground=COLOR_MARCO,
                     highlightcolor=COLOR_ORO, width=22)
        e.pack(ipady=5)
        return variable, e

    def boton(self, texto, accion):
        b = BotonPlano(self.zona, texto, accion, self.f_boton)
        b.config(width=26)
        b.pack(pady=5)
        return b

    def mensaje(self, texto, color=COLOR_MAL):
        self.lbl_mensaje.config(text=texto, fg=color)

    def nuevo_mensaje(self):
        self.lbl_mensaje = tk.Label(self.zona, text="", font=self.f_normal, fg=COLOR_MAL,
                                    bg=COLOR_FONDO, wraplength=420, justify="center")
        self.lbl_mensaje.pack(pady=(8, 0))

    # ---------------- Pantalla 1: principal ----------------

    def pantalla_principal(self):
        self.limpiar()
        self.etiqueta("Nombre del jugador", self.f_titulo)
        self.var_nombre, entrada = self.campo(self.nombre or leer_nombre_guardado())
        entrada.focus_set()
        entrada.icursor("end")
        entrada.bind("<Return>", lambda e: self.elegir("local"))
        self.var_nombre.trace_add("write", self.limitar_nombre)
        tk.Frame(self.zona, bg=COLOR_FONDO, height=8).pack()
        self.boton("Jugar contra la CPU", lambda: self.elegir("local"))
        self.boton("Crear partida en red", lambda: self.elegir("crear"))
        self.boton("Unirse a una partida", lambda: self.elegir("unirse"))
        self.boton("Salir", self.salir)
        self.nuevo_mensaje()

    def limitar_nombre(self, *args):
        texto = self.var_nombre.get()
        limpio = texto.lstrip()
        while "  " in limpio:  # sin espacios dobles
            limpio = limpio.replace("  ", " ")
        limpio = limpio[:LARGO_MAX_NOMBRE]
        if limpio != texto:
            self.var_nombre.set(limpio)

    def elegir(self, modo):
        nombre = " ".join(self.var_nombre.get().split())  # sin espacios de más
        if nombre == "":
            self.mensaje("Escribe tu nombre para jugar.")
            return
        self.nombre = nombre
        guardar_nombre(nombre)
        if modo == "local":
            self.terminar({"modo": "local", "conexion": None, "soy_anfitrion": False,
                           "nombre": nombre, "nombre_rival": "CPU"})
        elif modo == "crear":
            self.pantalla_crear()
        else:
            self.pantalla_unirse()

    # ---------------- Pantalla 2: crear partida (Jugador 1) ----------------

    def pantalla_crear(self):
        self.limpiar()
        self.etiqueta("Crear partida en red", self.f_titulo)
        self.etiqueta("Puerto (Enter = 5000)")
        self.var_puerto, self.ent_puerto = self.campo(str(server.PUERTO_POR_DEFECTO))
        self.ent_puerto.bind("<Return>", lambda e: self.empezar_espera())
        self.btn_crear = self.boton("Crear y esperar al Jugador 2", self.empezar_espera)
        self.btn_cancelar = self.boton("Volver", self.volver)
        self.nuevo_mensaje()

    def empezar_espera(self):
        if self.ocupado:
            return
        puerto = puerto_valido(self.var_puerto.get())
        if puerto is None:
            self.mensaje("El puerto debe ser un número entre 1024 y 65535.")
            return
        self.ocupado = True
        self.cancelar = threading.Event()
        self.ent_puerto.config(state="disabled")
        self.btn_crear.deshabilitar()
        self.btn_cancelar.config(text="Cancelar")
        ips = server.obtener_ips_locales()
        if len(ips) == 1:
            donde = "con IP " + ips[0] + " y puerto " + str(puerto)
        else:  # varios adaptadores de red: el otro jugador prueba la que comparta red con él
            donde = "al puerto " + str(puerto) + " con una de estas IP:\n" + "   ·   ".join(ips)
        self.mensaje("Esperando al Jugador 2...\nDile que se una " + donde, COLOR_APUNTAR)
        threading.Thread(target=self.hilo_anfitrion, args=(puerto, self.cancelar), daemon=True).start()

    def hilo_anfitrion(self, puerto, cancelar):
        try:
            conexion = server.iniciar_servidor(puerto, cancelar=cancelar)
        except OSError as error:
            self.cola.put(("error", "No se pudo abrir el puerto " + str(puerto) + ": " + str(error)))
            return
        if conexion is None:  # se canceló
            self.cola.put(("cancelado", None))
            return
        rival = intercambiar_nombres(conexion, self.nombre)
        if rival is None:
            conexion.cerrar()
            self.cola.put(("error", "El Jugador 2 se conectó pero la partida no pudo empezar."))
            return
        self.cola.put(("listo", {"modo": "red", "conexion": conexion, "soy_anfitrion": True,
                                 "nombre": self.nombre, "nombre_rival": rival}))

    # ---------------- Pantalla 3: unirse a partida (Jugador 2) ----------------

    def pantalla_unirse(self):
        self.limpiar()
        self.etiqueta("Unirse a una partida", self.f_titulo)
        self.etiqueta("IP del Jugador 1")
        self.var_ip, self.ent_ip = self.campo("")
        self.ent_ip.focus_set()
        self.etiqueta("Puerto (5000 por defecto)")
        self.var_puerto, self.ent_puerto = self.campo(str(client.PUERTO_POR_DEFECTO))
        for entrada in (self.ent_ip, self.ent_puerto):
            entrada.bind("<Return>", lambda e: self.conectar())
        self.btn_conectar = self.boton("Conectar", self.conectar)
        self.btn_cancelar = self.boton("Volver", self.volver)
        self.nuevo_mensaje()

    def conectar(self):
        if self.ocupado:
            return
        ip = self.var_ip.get().strip()
        puerto = puerto_valido(self.var_puerto.get())
        if ip == "":
            self.mensaje("Escribe la IP del Jugador 1.")
            return
        if puerto is None:
            self.mensaje("El puerto debe ser un número entre 1024 y 65535.")
            return
        self.ocupado = True
        self.btn_conectar.deshabilitar()
        self.mensaje("Conectando a " + ip + ":" + str(puerto) + "...", COLOR_APUNTAR)
        threading.Thread(target=self.hilo_invitado, args=(ip, puerto), daemon=True).start()

    def hilo_invitado(self, ip, puerto):
        conexion = client.conectar(ip, puerto)
        if conexion is None:
            self.cola.put(("error", "No se pudo conectar a " + ip + ":" + str(puerto)
                           + ". Revisa la IP, el puerto y que el Jugador 1 ya haya creado la partida."))
            return
        rival = intercambiar_nombres(conexion, self.nombre)
        if rival is None:
            conexion.cerrar()
            self.cola.put(("error", "Se perdió la conexión antes de empezar."))
            return
        self.cola.put(("listo", {"modo": "red", "conexion": conexion, "soy_anfitrion": False,
                                 "nombre": self.nombre, "nombre_rival": rival}))

    # ---------------- Cola, volver y salir ----------------

    def revisar_cola(self):
        try:
            while True:
                tipo, dato = self.cola.get_nowait()
                if tipo == "listo":
                    self.terminar(dato)
                    return
                self.ocupado = False
                self.cancelar = None
                if tipo == "error":
                    self.reabrir_pantalla()
                    self.mensaje(dato)
                elif tipo == "cancelado":
                    self.pantalla_principal()
        except queue.Empty:
            pass
        self.id_cola = self.root.after(100, self.revisar_cola)

    def reabrir_pantalla(self):
        """Después de un error, deja la pantalla actual lista para reintentar."""
        if hasattr(self, "btn_conectar") and self.btn_conectar.winfo_exists():
            self.btn_conectar.habilitar()
        if hasattr(self, "btn_crear") and self.btn_crear.winfo_exists():
            self.btn_crear.habilitar()
            self.ent_puerto.config(state="normal")
            self.btn_cancelar.config(text="Volver")

    def volver(self):
        if self.cancelar is not None:  # estaba esperando: cancelar y volver cuando el hilo avise
            self.cancelar.set()
            self.mensaje("Cancelando...", COLOR_TENUE)
        elif not self.ocupado:
            self.pantalla_principal()

    def cerrar_ventana(self):
        self.root.after_cancel(self.id_cola)  # si no, queda una tarea pendiente en el aire
        self.root.destroy()

    def terminar(self, resultado):
        self.resultado = resultado
        self.cerrar_ventana()

    def salir(self):
        if self.cancelar is not None:
            self.cancelar.set()
        self.resultado = None
        self.cerrar_ventana()


def mostrar():
    """Abre la ventana de inicio y espera la elección del jugador (None = salir)."""
    inicio = Inicio()
    inicio.root.mainloop()
    return inicio.resultado

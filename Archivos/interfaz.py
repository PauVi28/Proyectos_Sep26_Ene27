"""interfaz.py - Ventana gráfica (tkinter) de Batalla Naval.

- Logo animado (olas y barcos que se mecen) y confeti al ganar.
- Colocación: clic en tu tablero. R / clic derecho / "Rotar" giran el barco.
- Batalla: clic en el tablero rival. Cada disparo tiene animación y sonido.
- Paneles de flota, estadísticas, tecla M para silenciar, "Nueva partida" (local).
- Música: musica_menu (al colocar barcos) y musica_batalla (en la batalla).

En red, un hilo guarda los mensajes del rival en una cola que la ventana revisa
cada 50 ms. Mientras se anima un disparo la cola se pausa, para respetar el orden.
Mensajes: {"tipo": "listo"}, {"tipo": "disparo", "fila", "col"} y
{"tipo": "resultado", "fila", "col", "resultado", "barco", "fin"}.
"""

import math
import queue
import random
import threading
import time
import tkinter as tk
import tkinter.font as tkfont

import game_logic as gl
import sonidos

# Colores
COLOR_FONDO = "#0b1726"
COLOR_PANEL = "#12233a"
COLOR_TEXTO = "#ecf0f1"
COLOR_TENUE = "#7f93a8"
COLOR_AGUA = "#174a7c"
COLOR_AGUA_2 = "#1a5288"
COLOR_LINEA = "#0e3358"
COLOR_MARCO = "#2c5282"
COLOR_BARCO = "#9aa9b5"
COLOR_BARCO_RIVAL = "#4a5a68"
COLOR_HUNDIDO = "#5b1f1f"
COLOR_HUNDIDO_BORDE = "#ff7b6b"
COLOR_TOCADO = "#c0392b"
COLOR_FUEGO = "#f39c12"
COLOR_FUEGO_2 = "#f9e04b"
COLOR_ONDA = "#9cc9f0"
COLOR_OK = "#2ecc71"
COLOR_MAL = "#e74c3c"
COLOR_APUNTAR = "#f1c40f"
COLOR_ORO = "#f5c542"
COLOR_BOTON = "#1f3b5c"

MARGEN = 26            # espacio para los números y letras del tablero
SEPARACION = 18        # espacio a los lados de cada tablero
RETARDO_IMPACTO = 380  # ms entre el cañonazo y el impacto
RETARDO_CPU = 900      # ms que "piensa" la CPU
CUADRO = 30            # ms entre cuadros de las animaciones

LARGOS = dict(gl.FLOTA)  # {"Portaaviones": 5, "Acorazado": 4, ...}


def nombre_visible(nombre):
    """Nombre que se muestra en pantalla (el interno no cambia porque viaja por la red)."""
    if nombre == "Portaaviones":
        return "Porta aviones"
    return nombre


def mezclar_color(color1, color2, t):
    """Color entre color1 (t=0) y color2 (t=1)."""
    t = max(0.0, min(1.0, t))
    resultado = "#"
    for i in [1, 3, 5]:  # rojo, verde y azul
        a = int(color1[i:i + 2], 16)
        b = int(color2[i:i + 2], 16)
        resultado = resultado + "%02x" % round(a + (b - a) * t)
    return resultado


class BotonPlano(tk.Label):
    """Botón hecho con un Label (en macOS el tk.Button ignora el color de fondo)."""

    def __init__(self, contenedor, texto, accion, fuente):
        tk.Label.__init__(self, contenedor, text=texto, font=fuente, width=12, bg=COLOR_BOTON,
                          fg=COLOR_TEXTO, disabledforeground=COLOR_TENUE, padx=6, pady=7,
                          cursor="hand2", bd=0, relief="flat", highlightthickness=1,
                          highlightbackground=COLOR_MARCO)
        self.accion = accion
        self.habilitado = True
        self.bind("<Button-1>", self.al_hacer_clic)
        self.bind("<Enter>", self.al_entrar)
        self.bind("<Leave>", self.al_salir)

    def al_hacer_clic(self, evento):
        if self.habilitado:
            self.accion()

    def al_entrar(self, evento):
        if self.habilitado:
            self.config(bg="#2d5582")

    def al_salir(self, evento):
        if self.habilitado:
            self.config(bg=COLOR_BOTON)

    def habilitar(self):
        self.habilitado = True
        self.config(state="normal", bg=COLOR_BOTON, cursor="hand2")

    def deshabilitar(self):
        self.habilitado = False
        self.config(state="disabled", bg="#15273d", cursor="arrow")


class VentanaJuego:
    def __init__(self, modo, conexion=None, soy_anfitrion=False, nombre="Jugador", nombre_rival=None):
        self.modo = modo  # "local" o "red"
        self.nombre = nombre or "Jugador"
        if nombre_rival:
            self.nombre_rival = nombre_rival
        else:
            self.nombre_rival = "CPU" if modo == "local" else "Rival"
        self.conexion = conexion
        self.soy_anfitrion = soy_anfitrion
        self.cerrado = False
        self.tareas = []        # tareas de after() que se cancelan al cerrar o reiniciar
        self.hover = None       # (canvas, fila, col) bajo el mouse
        self.animaciones = []   # explosiones, salpicaduras y proyectiles en curso
        self.confeti = []
        self.parpadeos = 0
        self.red_en_pausa = False
        self.momento_disparo = 0.0
        self.pendiente = None   # datos del disparo que espera a que termine su animación

        self.sonidos = sonidos.Sonidos()
        self.musica = sonidos.Musica()
        self.pistas = {"colocacion": sonidos.buscar_musica("musica_menu"),
                       "batalla": sonidos.buscar_musica("musica_batalla")}
        self.pista_actual = None

        self.reiniciar_estado()
        self.construir_ventana()
        if self.conexion is not None:
            self.cola = queue.Queue()
            threading.Thread(target=self.escuchar_red, daemon=True).start()
            self.id_cola = self.root.after(50, self.revisar_cola)
        self.id_cabecera = self.root.after(50, self.animar_cabecera)
        self.id_animacion = self.root.after(CUADRO, self.animar_tableros)
        self.dibujar()
        self.actualizar_estado()
        self.esperar(300, self.sonar_inicio)

    def reiniciar_estado(self):
        self.propio = gl.Tablero()
        self.seguimiento = gl.Seguimiento()
        self.horizontal = True
        self.historial = []        # barcos en el orden en que se colocaron
        self.formas_propias = {}   # nombre -> casillas (se guarda al pulsar ¡Listo!)
        self.hundidos_rival = {}   # nombre -> casillas conocidas ([] si no se saben)
        self.fase = "colocacion"   # "colocacion" -> "esperando" (red) -> "batalla" -> "fin"
        self.mi_turno = False
        self.esperando_resultado = False
        self.listo_local = False
        self.listo_rival = False
        self.gano = None
        self.disparos = 0
        self.aciertos = 0
        if self.modo == "local":
            self.rival = gl.Tablero()
            self.rival.colocar_flota_aleatoria()
            self.formas_rival = self.copiar_formas(self.rival)
            self.cpu = gl.CPU()

    def copiar_formas(self, tablero):
        """Casillas de cada barco de un tablero, ordenadas."""
        formas = {}
        for nombre in tablero.barcos:
            formas[nombre] = sorted(tablero.barcos[nombre])
        return formas

    # ---------------- Tareas programadas y sonido ----------------

    def esperar(self, milisegundos, funcion):
        if not self.cerrado:
            self.tareas.append(self.root.after(milisegundos, funcion))

    def cancelar_tareas(self):
        for id_tarea in self.tareas:
            self.root.after_cancel(id_tarea)
        self.tareas = []

    def sonar(self, nombre):
        self.sonidos.reproducir(nombre)

    def sonar_inicio(self):
        self.sonar("inicio")

    def sonar_derrota(self):
        self.sonar("derrota")

    def celebrar_victoria(self):
        self.sonar("victoria")
        self.lanzar_confeti()

    # ---------------- Construcción de la ventana ----------------

    def calcular_tamanos(self, alto_pantalla):
        """En pantallas bajas (por ejemplo de 768 px) todo se achica."""
        compacto = alto_pantalla < 900
        self.alto_cabecera = 84 if compacto else 112
        self.tam_logo = 30 if compacto else 40
        self.fila_panel = 14 if compacto else 16
        self.alto_panel = 5 * self.fila_panel + 10
        resto = self.alto_cabecera + 250 + 150 + (self.alto_panel - 62)  # textos, botones, Dock...
        self.celda = max(24, min(32, (alto_pantalla - resto - MARGEN - 4) // gl.TAMANO))
        self.lado = MARGEN + gl.TAMANO * self.celda + 4
        self.ancho_total = 2 * (self.lado + 2 * SEPARACION)
        self.bloque = 11 if self.lado < 330 else 13  # cuadritos del panel de flota

    def construir_ventana(self):
        self.root = tk.Tk()
        self.calcular_tamanos(self.root.winfo_screenheight())
        fuentes = tkfont.families()
        logo = "Helvetica"
        for nombre in ["Impact", "Arial Black", "Haettenschweiler", "DejaVu Sans"]:
            if nombre in fuentes:
                logo = nombre
                break
        self.familia = "Helvetica"
        for nombre in ["Segoe UI", "Helvetica Neue", "Helvetica", "DejaVu Sans"]:
            if nombre in fuentes:
                self.familia = nombre
                break
        self.f_logo = (logo, self.tam_logo, "bold")
        self.f_chica = (self.familia, 9, "bold")
        f_normal = (self.familia, 11, "normal")
        f_negrita = (self.familia, 12, "bold")

        if self.modo == "local":
            self.root.title("Batalla Naval - " + self.nombre + " vs CPU")
        else:
            self.root.title("Batalla Naval - " + self.nombre + " vs " + self.nombre_rival)
        self.root.configure(bg=COLOR_FONDO)
        self.root.protocol("WM_DELETE_WINDOW", self.cerrar)  # botón X
        try:
            self.root.createcommand("::tk::mac::Quit", self.cerrar)  # Cmd+Q en Mac
        except tk.TclError:
            pass
        self.poner_icono()

        self.cabecera = self.nuevo_canvas(self.ancho_total, self.alto_cabecera, COLOR_FONDO)
        self.cabecera.grid(row=0, column=0, columnspan=2)
        self.dibujar_cabecera()

        self.lbl_estado = self.nueva_etiqueta((self.familia, 15, "bold"), COLOR_TEXTO)
        self.lbl_estado.grid(row=1, column=0, columnspan=2, pady=(8, 0))
        self.lbl_detalle = self.nueva_etiqueta(f_normal, COLOR_TEXTO)
        self.lbl_detalle.grid(row=2, column=0, columnspan=2, pady=(0, 6))
        self.lbl_titulo_propio = self.nueva_etiqueta(f_negrita, COLOR_TEXTO)
        self.lbl_titulo_propio.grid(row=3, column=0)
        self.lbl_titulo_rival = self.nueva_etiqueta(f_negrita, COLOR_TEXTO)
        self.lbl_titulo_rival.grid(row=3, column=1)

        self.canvas_propio = self.nuevo_canvas(self.lado, self.lado, COLOR_FONDO, "hand2")
        self.canvas_propio.grid(row=4, column=0, padx=SEPARACION)
        self.canvas_rival = self.nuevo_canvas(self.lado, self.lado, COLOR_FONDO, "crosshair")
        self.canvas_rival.grid(row=4, column=1, padx=SEPARACION)
        self.panel_propio = self.nuevo_canvas(self.lado, self.alto_panel, COLOR_PANEL)
        self.panel_propio.grid(row=5, column=0, pady=(4, 0))
        self.panel_rival = self.nuevo_canvas(self.lado, self.alto_panel, COLOR_PANEL)
        self.panel_rival.grid(row=5, column=1, pady=(4, 0))
        self.lbl_stats = self.nueva_etiqueta(f_normal, COLOR_TENUE)
        self.lbl_stats.grid(row=6, column=0, columnspan=2, pady=(8, 0))

        # Mouse y teclado
        for canvas in [self.canvas_propio, self.canvas_rival]:
            canvas.bind("<Motion>", self.al_mover_mouse)
            canvas.bind("<Leave>", self.al_salir_mouse)
        self.canvas_propio.bind("<Button-1>", self.clic_propio)
        self.canvas_rival.bind("<Button-1>", self.clic_rival)
        for evento in ["<Button-2>", "<Button-3>", "<Control-Button-1>"]:  # clic derecho
            self.canvas_propio.bind(evento, self.tecla_rotar)
        for tecla in ["r", "R"]:
            self.root.bind("<KeyPress-" + tecla + ">", self.tecla_rotar)
        for tecla in ["m", "M"]:
            self.root.bind("<KeyPress-" + tecla + ">", self.tecla_sonido)

        # Botones
        marco = tk.Frame(self.root, bg=COLOR_FONDO)
        marco.grid(row=7, column=0, columnspan=2, pady=(8, 14))
        self.btn_rotar = BotonPlano(marco, "Rotar (R)", self.rotar, self.f_chica)
        self.btn_deshacer = BotonPlano(marco, "Deshacer", self.deshacer, self.f_chica)
        self.btn_azar = BotonPlano(marco, "Al azar", self.al_azar, self.f_chica)
        self.btn_listo = BotonPlano(marco, "¡Listo!", self.listo, self.f_chica)
        self.btn_sonido = BotonPlano(marco, "", self.alternar_sonido, self.f_chica)
        self.botones_colocacion = [self.btn_rotar, self.btn_deshacer, self.btn_azar, self.btn_listo]
        botones = self.botones_colocacion + [self.btn_sonido]
        if self.modo == "local":
            botones.append(BotonPlano(marco, "Nueva partida", self.nueva_partida, self.f_chica))
        for i in range(len(botones)):
            botones[i].grid(row=0, column=i, padx=4)
        self.actualizar_boton_sonido()

        # Fijar el tamaño real y centrar (en macOS, si no, la ventana sale encogida)
        self.root.update_idletasks()
        ancho = self.root.winfo_reqwidth()
        alto = self.root.winfo_reqheight()
        x = max(0, (self.root.winfo_screenwidth() - ancho) // 2)
        y = max(0, (self.root.winfo_screenheight() - alto) // 3)
        self.root.geometry("%dx%d+%d+%d" % (ancho, alto, x, y))
        self.root.minsize(ancho, alto)
        self.root.lift()
        self.root.focus_force()

    def nuevo_canvas(self, ancho, alto, fondo, cursor=""):
        return tk.Canvas(self.root, width=ancho, height=alto, bg=fondo, highlightthickness=0, cursor=cursor)

    def nueva_etiqueta(self, fuente, color):
        return tk.Label(self.root, text="", font=fuente, bg=COLOR_FONDO, fg=color)

    def poner_icono(self):
        """Ícono de la ventana (una mira), pintado píxel por píxel."""
        try:
            self.icono = tk.PhotoImage(width=32, height=32)
            filas = []
            for y in range(32):
                colores = []
                for x in range(32):
                    dx = x - 15.5
                    dy = y - 15.5
                    distancia = math.hypot(dx, dy)
                    if distancia > 15.5:
                        colores.append(COLOR_FONDO)
                    elif distancia < 3.5:
                        colores.append(COLOR_MAL)
                    elif abs(distancia - 11) < 1.4 or ((abs(dx) < 1 or abs(dy) < 1) and distancia < 14.5):
                        colores.append(COLOR_ORO)
                    else:
                        colores.append(COLOR_AGUA)
                filas.append("{" + " ".join(colores) + "}")
            self.icono.put(" ".join(filas))
            self.root.iconphoto(True, self.icono)
        except tk.TclError:
            pass

    # ---------------- Logo animado ----------------

    def dibujar_cabecera(self):
        c = self.cabecera
        ancho = self.ancho_total
        alto = self.alto_cabecera
        for i in range(alto):  # cielo en degradado
            c.create_line(0, i, ancho, i, fill=mezclar_color("#050d18", "#1a426e", i / (alto - 1)))
        estrellas = random.Random(5)  # semilla fija: siempre en el mismo lugar
        for i in range(40):
            x = estrellas.randrange(ancho)
            y = estrellas.randrange(alto - 40)
            c.create_oval(x, y, x + 2, y + 2, fill="#cfe3ff", outline="")
        c.create_oval(ancho - 140, 8, ancho - 116, 32, fill="#f4f1de", outline="")  # luna

        # Título: contorno oscuro (texto repetido alrededor), sombra y texto dorado
        cx = ancho // 2
        cy = round(alto * 0.37)
        for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2), (4, 5)]:
            c.create_text(cx + dx, cy + dy, text="BATALLA NAVAL", font=self.f_logo,
                          fill="#000000" if dx == 4 else "#02060c", tags="titulo_borde")
        c.create_text(cx, cy, text="BATALLA NAVAL", font=self.f_logo, fill=COLOR_ORO, tags="titulo")
        if self.modo == "local":
            subtitulo = (self.nombre + "  VS  CPU").upper()
        else:
            subtitulo = (self.nombre + "  VS  " + self.nombre_rival).upper()
        c.create_text(cx, cy + round(alto * 0.29), text=subtitulo, font=self.f_chica, fill=COLOR_TEXTO)

        base = alto - round(alto * 0.12)
        self.dibujar_barco_cabecera(78, base, 1, "barco_izq")
        self.dibujar_barco_cabecera(ancho - 78, base, -1, "barco_der")
        self.mecido = [0.0, 0.0]  # cuánto subió cada barco
        self.olas = [  # [id, altura base, amplitud, largo de onda, velocidad]
            [c.create_polygon(0, 0, 0, 0, 0, 0, fill="#1f5f9e"), alto - round(alto * 0.15), 3.0, 34, 1.0],
            [c.create_polygon(0, 0, 0, 0, 0, 0, fill="#0f3a66"), alto - round(alto * 0.07), 4.0, 26, -1.3],
        ]
        self.fase_olas = 0.0

    def dibujar_barco_cabecera(self, x, y, direccion, etiqueta):
        """Acorazado de perfil. direccion = 1 mira a la derecha, -1 a la izquierda."""
        piezas = [  # (forma, puntos relativos, color)
            ("linea", [0, -34, 0, -50], "#bdc3c7"),                  # mástil
            ("poligono", [0, -50, 14, -46, 0, -42], COLOR_MAL),      # bandera
            ("rect", [-28, -14, -20, -32], "#2c3e50"),               # chimenea
            ("ovalo", [-31, -40, -21, -34], "#7f8c8d"),              # humo
            ("ovalo", [-38, -50, -26, -43], "#95a5a6"),
            ("rect", [-18, -14, 16, -26], "#8a9ba8"),                # puente
            ("rect", [-8, -26, 8, -34], "#aab7c4"),
            ("canon", [30, -18, 50, -23], "#2c3e50"),                # cañón
            ("ovalo", [22, -22, 34, -13], "#5d6d7e"),                # torreta
            ("casco", [-50, 0, 44, 0, 60, -14, -56, -14], "#4b5d6e"),
        ]
        for k in range(-36, 40, 14):                                   # ventanitas
            piezas.append(("ovalo", [k, -9, k + 4, -5], COLOR_FUEGO_2))

        c = self.cabecera
        for forma, relativos, color in piezas:
            puntos = []
            for i in range(0, len(relativos), 2):
                puntos.append(x + relativos[i] * direccion)
                puntos.append(y + relativos[i + 1])
            if forma == "linea":
                c.create_line(puntos, fill=color, width=2, tags=etiqueta)
            elif forma == "canon":
                c.create_line(puntos, fill=color, width=3, tags=etiqueta)
            elif forma == "rect":
                c.create_rectangle(puntos, fill=color, outline="", tags=etiqueta)
            elif forma == "ovalo":
                c.create_oval(puntos, fill=color, outline="", tags=etiqueta)
            elif forma == "casco":
                c.create_polygon(puntos, fill=color, outline="#2c3e50", tags=etiqueta)
            else:
                c.create_polygon(puntos, fill=color, outline="", tags=etiqueta)

    def animar_cabecera(self):
        """Cada 50 ms: mueve las olas, los barcos y el confeti."""
        c = self.cabecera
        self.fase_olas = self.fase_olas + 0.12
        for id_ola, base, amplitud, largo, velocidad in self.olas:
            puntos = []
            for x in range(-20, self.ancho_total + 21, 14):
                puntos += [x, base + amplitud * math.sin(x / largo + self.fase_olas * velocidad)]
            puntos += [self.ancho_total + 20, self.alto_cabecera + 5, -20, self.alto_cabecera + 5]
            c.coords(id_ola, puntos)

        for i in [0, 1]:  # barcos que suben y bajan
            nuevo = 2.5 * math.sin(self.fase_olas * 0.8 + 2.0 * i)
            c.move(["barco_izq", "barco_der"][i], 0, nuevo - self.mecido[i])
            self.mecido[i] = nuevo

        siguen = []
        for papel in self.confeti:  # papel = [id, velocidad x, velocidad y]
            c.move(papel[0], papel[1], papel[2])
            if c.coords(papel[0])[1] < self.alto_cabecera + 10:
                papel[1] = papel[1] * 0.99  # el aire lo frena
                papel[2] = papel[2] + 0.08  # la gravedad lo acelera
                siguen.append(papel)
            else:
                c.delete(papel[0])
        self.confeti = siguen
        self.id_cabecera = self.root.after(50, self.animar_cabecera)

    def poner_titulo(self, texto, color):
        self.cabecera.itemconfig("titulo", text=texto, fill=color)
        self.cabecera.itemconfig("titulo_borde", text=texto)

    def lanzar_confeti(self):
        colores = [COLOR_ORO, COLOR_OK, COLOR_MAL, "#3498db", "#9b59b6", "#ffffff"]
        for i in range(90):
            x = random.uniform(0, self.ancho_total)
            y = random.uniform(-80, -5)
            tam = random.uniform(4, 8)
            id_papel = self.cabecera.create_rectangle(x, y, x + tam, y + tam * 0.6, outline="",
                                                      fill=random.choice(colores), tags="confeti")
            self.confeti.append([id_papel, random.uniform(-1.5, 1.5), random.uniform(1, 3)])

    # ---------------- Utilidades ----------------

    def celda_desde_evento(self, evento):
        """(fila, col) bajo el mouse, o None si está fuera del tablero."""
        if evento.x < MARGEN or evento.y < MARGEN:
            return None
        fila = (evento.y - MARGEN) // self.celda
        col = (evento.x - MARGEN) // self.celda
        if gl.dentro_del_tablero(fila, col):
            return (fila, col)
        return None

    def siguiente_barco(self):
        """Primer barco que falta colocar: (nombre, largo), o None."""
        for nombre, largo in gl.FLOTA:
            if nombre not in self.propio.barcos:
                return (nombre, largo)
        return None

    def coordenadas_barco(self, fila, col, largo):
        if self.horizontal:
            return [(fila, col + i) for i in range(largo)]
        return [(fila + i, col) for i in range(largo)]

    def enviar(self, mensaje):
        try:
            self.conexion.enviar(mensaje)
            return True
        except OSError:
            self.rival_desconectado()
            return False

    def tecla_rotar(self, evento):
        self.rotar()

    def tecla_sonido(self, evento):
        self.alternar_sonido()

    def alternar_sonido(self):
        self.sonidos.alternar()
        self.actualizar_boton_sonido()
        self.actualizar_musica()
        self.sonar("rotar")

    def actualizar_boton_sonido(self):
        if not self.sonidos.hay_audio():
            self.btn_sonido.config(text="Sin audio")
            self.btn_sonido.deshabilitar()
        elif self.sonidos.activo:
            self.btn_sonido.config(text="Sonido: Sí (M)")
        else:
            self.btn_sonido.config(text="Sonido: No (M)")

    def actualizar_musica(self):
        """Música según la fase. Solo cambia cuando cambia la fase (así no se reinicia)."""
        deseada = None
        if self.sonidos.activo and self.fase in ["colocacion", "esperando"]:
            deseada = "colocacion"
        elif self.sonidos.activo and self.fase == "batalla":
            deseada = "batalla"
        if deseada != self.pista_actual:
            self.pista_actual = deseada
            if deseada is None:
                self.musica.detener()
            else:
                self.musica.reproducir(self.pistas[deseada], repetir=True)

    def refrescar(self):
        self.dibujar()
        self.actualizar_estado()

    # ---------------- Colocación de barcos ----------------

    def rotar(self):
        if self.fase == "colocacion":
            self.horizontal = not self.horizontal
            self.sonar("rotar")
            self.refrescar()

    def deshacer(self):
        if self.fase == "colocacion" and len(self.historial) > 0:
            self.propio.quitar_barco(self.historial.pop())
            self.sonar("rotar")
            self.refrescar()

    def al_azar(self):
        if self.fase == "colocacion":
            self.propio.colocar_flota_aleatoria()
            self.historial = list(LARGOS)
            self.sonar("colocar")
            self.refrescar()

    def clic_propio(self, evento):
        celda = self.celda_desde_evento(evento)
        barco = self.siguiente_barco()
        if self.fase != "colocacion" or celda is None or barco is None:
            return
        nombre, largo = barco
        if self.propio.colocar_barco(nombre, celda[0], celda[1], largo, self.horizontal):
            self.historial.append(nombre)
            self.sonar("colocar")
        else:
            self.sonar("error")
        self.refrescar()

    def listo(self):
        if self.fase != "colocacion":
            return
        if not self.propio.flota_completa():
            self.sonar("error")
            return
        self.formas_propias = self.copiar_formas(self.propio)  # antes de que los toquen
        self.listo_local = True
        self.sonar("listo")
        if self.modo == "local":
            self.fase = "batalla"
            self.mi_turno = True
        else:
            self.fase = "esperando"
            if not self.enviar({"tipo": "listo"}):
                return
            self.intentar_empezar()
        for boton in self.botones_colocacion:
            boton.deshabilitar()
        self.refrescar()

    def intentar_empezar(self):
        """En red, la batalla empieza cuando los dos están listos. El Jugador 1 empieza."""
        if self.listo_local and self.listo_rival and self.fase == "esperando":
            self.fase = "batalla"
            self.mi_turno = self.soy_anfitrion
            self.refrescar()

    def nueva_partida(self):
        """Solo en modo local: empezar otra vez con barcos nuevos."""
        self.cancelar_tareas()
        self.animaciones = []
        self.parpadeos = 0
        self.reiniciar_estado()
        for boton in self.botones_colocacion:
            boton.habilitar()
        self.canvas_propio.delete("anim")
        self.canvas_rival.delete("anim")
        self.cabecera.delete("confeti")
        self.confeti = []
        self.poner_titulo("BATALLA NAVAL", COLOR_ORO)
        self.lbl_detalle.config(text="", fg=COLOR_TEXTO)
        self.refrescar()
        self.sonar("inicio")

    # ---------------- Batalla ----------------

    def clic_rival(self, evento):
        celda = self.celda_desde_evento(evento)
        if self.fase != "batalla" or not self.mi_turno or self.esperando_resultado or celda is None:
            return
        fila, col = celda
        if self.seguimiento.ya_disparado(fila, col):
            self.sonar("error")
            return
        if self.modo == "local":
            self.esperando_resultado = True
            self.pendiente = (fila, col)
            self.canonazo(self.canvas_rival, fila, col)
            self.esperar(RETARDO_IMPACTO, self.impacto_mi_disparo_local)
        elif self.enviar({"tipo": "disparo", "fila": fila, "col": col}):
            self.esperando_resultado = True
            self.momento_disparo = time.monotonic()
            self.canonazo(self.canvas_rival, fila, col)
        self.refrescar()

    def canonazo(self, canvas, fila, col):
        self.sonar("disparo")
        self.agregar_animacion(canvas, "proyectil", fila, col)

    def impacto_mi_disparo_local(self):
        fila, col = self.pendiente
        resultado, barco = self.rival.recibir_disparo(fila, col)
        self.aplicar_mi_resultado(fila, col, resultado, barco)
        if self.rival.flota_hundida():
            self.terminar(True)
            return
        self.mi_turno = False
        self.refrescar()
        self.esperar(RETARDO_CPU, self.turno_cpu)

    def turno_cpu(self):
        if self.fase != "batalla" or self.mi_turno:
            return
        self.pendiente = self.cpu.elegir()
        self.canonazo(self.canvas_propio, self.pendiente[0], self.pendiente[1])
        self.esperar(RETARDO_IMPACTO, self.impacto_disparo_cpu)

    def impacto_disparo_cpu(self):
        fila, col = self.pendiente
        resultado, barco = self.propio.recibir_disparo(fila, col)
        self.cpu.informar(fila, col, resultado)
        self.aplicar_disparo_rival(fila, col, resultado, barco)
        if self.propio.flota_hundida():
            self.terminar(False)
            return
        self.mi_turno = True
        self.refrescar()

    def aplicar_mi_resultado(self, fila, col, resultado, barco):
        """Anota mi disparo (local o red), con su texto, sonido y animación."""
        self.esperando_resultado = False
        self.seguimiento.registrar(fila, col, resultado)
        self.disparos = self.disparos + 1
        casillas = []
        coord = gl.nombre_coordenada(fila, col)
        if resultado == gl.R_HUNDIDO:
            self.aciertos = self.aciertos + 1
            if self.modo == "local":
                casillas = self.formas_rival[barco]
            else:
                casillas = self.adivinar_barco_hundido(fila, col, barco)
            self.hundidos_rival[barco] = casillas
            self.lbl_detalle.config(text="Disparaste a " + coord + ": ¡HUNDISTE el "
                                    + nombre_visible(barco) + "!", fg=COLOR_ORO)
        elif resultado == gl.R_TOCADO:
            self.aciertos = self.aciertos + 1
            self.lbl_detalle.config(text="Disparaste a " + coord + ": ¡tocado!", fg=COLOR_FUEGO)
        else:
            self.lbl_detalle.config(text="Disparaste a " + coord + ": agua.", fg=COLOR_ONDA)
        self.efecto_impacto(self.canvas_rival, fila, col, resultado, casillas)

    def aplicar_disparo_rival(self, fila, col, resultado, barco):
        """Muestra el disparo que recibí (de la CPU o del rival en red)."""
        quien = "La CPU" if self.modo == "local" else self.nombre_rival
        texto = quien + " disparó a " + gl.nombre_coordenada(fila, col) + ": "
        casillas = []
        if resultado == gl.R_HUNDIDO:
            casillas = self.formas_propias.get(barco, [])
            self.lbl_detalle.config(text=texto + "hundió tu " + nombre_visible(barco) + ".", fg=COLOR_MAL)
        elif resultado == gl.R_TOCADO:
            self.lbl_detalle.config(text=texto + "tocó tu " + nombre_visible(barco) + ".", fg=COLOR_FUEGO)
        else:
            self.lbl_detalle.config(text=texto + "agua.", fg=COLOR_ONDA)
        self.efecto_impacto(self.canvas_propio, fila, col, resultado, casillas)

    def adivinar_barco_hundido(self, fila, col, nombre):
        """En red solo llega el NOMBRE del barco hundido: se busca una línea de casillas
        tocadas, de su largo, que pase por el último disparo y no sea de otro barco."""
        largo = LARGOS[nombre]
        ocupadas = []
        for casillas in self.hundidos_rival.values():
            ocupadas = ocupadas + casillas
        for horizontal in [True, False]:
            for corrimiento in range(largo):
                linea = []
                for i in range(largo):
                    if horizontal:
                        linea.append((fila, col - corrimiento + i))
                    else:
                        linea.append((fila - corrimiento + i, col))
                sirve = True
                for f, c in linea:
                    if (not gl.dentro_del_tablero(f, c) or self.seguimiento.celdas[f][c] != gl.TOCADO
                            or (f, c) in ocupadas):
                        sirve = False
                if sirve:
                    return linea
        return []

    def terminar(self, gano):
        self.fase = "fin"
        self.mi_turno = False
        self.esperando_resultado = False
        self.gano = gano
        if gano:
            self.poner_titulo("¡VICTORIA!", COLOR_OK)
            self.esperar(900, self.celebrar_victoria)
        else:
            self.poner_titulo("DERROTA", COLOR_MAL)
            self.esperar(900, self.sonar_derrota)
        self.refrescar()

    # ---------------- Red ----------------

    def escuchar_red(self):
        """Corre en otro hilo: solo lee mensajes y los deja en la cola."""
        while True:
            mensaje = self.conexion.recibir()
            self.cola.put(mensaje)
            if mensaje is None:  # el rival se desconectó
                break

    def revisar_cola(self):
        while not self.red_en_pausa:
            try:
                mensaje = self.cola.get_nowait()
            except queue.Empty:
                break
            self.procesar_mensaje(mensaje)
        self.id_cola = self.root.after(50, self.revisar_cola)

    def procesar_mensaje(self, mensaje):
        if mensaje is None:
            self.rival_desconectado()
        elif self.fase == "fin":
            return
        elif mensaje["tipo"] == "listo":
            self.listo_rival = True
            self.intentar_empezar()
            self.actualizar_estado()
        elif mensaje["tipo"] == "disparo":
            # Me dispararon: calculo y envío el resultado ya; después solo falta animarlo
            fila = mensaje["fila"]
            col = mensaje["col"]
            resultado, barco = self.propio.recibir_disparo(fila, col)
            fin = self.propio.flota_hundida()
            self.enviar({"tipo": "resultado", "fila": fila, "col": col,
                         "resultado": resultado, "barco": barco, "fin": fin})
            self.red_en_pausa = True
            self.pendiente = (fila, col, resultado, barco, fin)
            self.canonazo(self.canvas_propio, fila, col)
            self.esperar(RETARDO_IMPACTO, self.impacto_disparo_rival_red)
        elif mensaje["tipo"] == "resultado":
            # Respuesta a mi disparo: se muestra cuando el proyectil llega
            transcurrido = int((time.monotonic() - self.momento_disparo) * 1000)
            self.red_en_pausa = True
            self.pendiente = mensaje
            self.esperar(max(0, RETARDO_IMPACTO - transcurrido), self.impacto_mi_disparo_red)

    def impacto_disparo_rival_red(self):
        self.red_en_pausa = False
        if self.fase == "fin":
            return
        fila, col, resultado, barco, fin = self.pendiente
        self.aplicar_disparo_rival(fila, col, resultado, barco)
        if fin:
            self.terminar(False)
        else:
            self.mi_turno = True
            self.refrescar()

    def impacto_mi_disparo_red(self):
        self.red_en_pausa = False
        if self.fase == "fin":
            return
        m = self.pendiente
        self.aplicar_mi_resultado(m["fila"], m["col"], m["resultado"], m.get("barco"))
        if m.get("fin"):
            self.terminar(True)
        else:
            self.mi_turno = False
            self.refrescar()

    def rival_desconectado(self):
        if self.fase != "fin":
            self.fase = "fin"
            self.gano = None
            self.mi_turno = False
            self.esperando_resultado = False
            self.poner_titulo("SIN CONEXIÓN", COLOR_MAL)
            self.lbl_detalle.config(text="Cierra la ventana para volver al menú.", fg=COLOR_TEXTO)
            self.sonar("error")
            self.refrescar()

    # ---------------- Textos de estado y paneles de flota ----------------

    def actualizar_estado(self):
        color = COLOR_TEXTO
        barco = self.siguiente_barco()
        if self.fase == "colocacion" and barco is not None:
            orientacion = "horizontal" if self.horizontal else "vertical"
            texto = ("Coloca tu " + nombre_visible(barco[0]) + " (" + str(barco[1])
                     + " casillas, " + orientacion + ")")
        elif self.fase == "colocacion":
            texto, color = "Flota completa: pulsa ¡Listo!", COLOR_OK
        elif self.fase == "esperando":
            texto = "Esperando a que " + self.nombre_rival + " termine de colocar sus barcos..."
        elif self.fase == "batalla" and self.esperando_resultado:
            texto, color = "¡Fuego!", COLOR_FUEGO
        elif self.fase == "batalla" and self.mi_turno:
            texto, color = "Tu turno, " + self.nombre + ": dispara en el tablero rival", COLOR_APUNTAR
        elif self.fase == "batalla":
            texto = "Turno de " + self.nombre_rival + "..."
        elif self.gano is True:
            texto, color = "¡GANASTE, " + self.nombre + "! Hundiste toda la flota rival.", COLOR_OK
        elif self.gano is False:
            texto, color = "Perdiste, " + self.nombre + ": hundieron toda tu flota.", COLOR_MAL
        else:
            texto, color = self.nombre_rival + " se desconectó.", COLOR_MAL
        self.lbl_estado.config(text=texto, fg=color)
        self.actualizar_musica()

        if self.fase == "colocacion":
            self.lbl_titulo_propio.config(text="FLOTA DE " + self.nombre.upper() + "  (" + str(len(self.propio.barcos)) + "/5 colocados)")
        else:
            a_flote = 0
            for nombre in LARGOS:
                if self.propio.barcos.get(nombre):  # le quedan casillas sin tocar
                    a_flote = a_flote + 1
            self.lbl_titulo_propio.config(text="FLOTA DE " + self.nombre.upper() + "  (" + str(a_flote) + "/5 a flote)")
        self.lbl_titulo_rival.config(text="FLOTA DE " + self.nombre_rival.upper() + "  (" + str(len(self.hundidos_rival)) + "/5 hundidos)")

        precision = "-"
        if self.disparos > 0:
            precision = str(100 * self.aciertos // self.disparos) + "%"
        self.lbl_stats.config(text="Disparos: " + str(self.disparos) + "     Aciertos: "
                              + str(self.aciertos) + "     Precisión: " + precision)
        self.dibujar_panel(self.panel_propio, True)
        self.dibujar_panel(self.panel_rival, False)

    def dibujar_panel(self, canvas, es_propio):
        """Una fila por barco: nombre, cuadritos de vida y 'HUNDIDO' / 'por colocar'."""
        canvas.delete("all")
        letra = 9 if self.bloque == 13 else 8
        # Medir los nombres con la fuente real (en Mac es más ancha) para no pegarlos
        medidor = tkfont.Font(family=self.familia, size=letra, weight="bold")
        ancho_nombres = 0
        for nombre in LARGOS:
            ancho_nombres = max(ancho_nombres, medidor.measure(nombre_visible(nombre)))
        x_bloques = 14 + ancho_nombres + 16
        x_etiqueta = x_bloques + 5 * self.bloque + 12

        for i in range(len(gl.FLOTA)):
            nombre, largo = gl.FLOTA[i]
            y = 5 + self.fila_panel // 2 + i * self.fila_panel
            colocado = True
            if es_propio:
                restantes = self.propio.barcos.get(nombre)  # casillas sin tocar
                colocado = restantes is not None
                en_batalla = colocado and self.fase != "colocacion"
                tocados = largo - len(restantes) if en_batalla else 0
                hundido = en_batalla and len(restantes) == 0
            else:
                hundido = nombre in self.hundidos_rival
                tocados = largo if hundido else 0

            if hundido:
                canvas.create_text(14, y, text=nombre_visible(nombre), anchor="w", fill=COLOR_MAL,
                                   font=(self.familia, letra, "bold overstrike"))
                canvas.create_text(x_etiqueta, y, text="HUNDIDO", anchor="w", fill=COLOR_MAL,
                                   font=(self.familia, letra - 1, "bold"))
            else:
                canvas.create_text(14, y, text=nombre_visible(nombre), anchor="w",
                                   fill=COLOR_TEXTO if colocado else COLOR_TENUE,
                                   font=(self.familia, letra, "bold"))
            if not colocado:
                canvas.create_text(x_etiqueta, y, text="por colocar", anchor="w", fill=COLOR_TENUE,
                                   font=(self.familia, letra - 1, "normal"))

            for k in range(largo):  # rojo = tocado, gris = sano, vacío = sin colocar
                if k < tocados:
                    relleno = COLOR_TOCADO
                elif not colocado:
                    relleno = ""
                else:
                    relleno = COLOR_BARCO if es_propio else COLOR_BARCO_RIVAL
                bx = x_bloques + k * self.bloque
                canvas.create_rectangle(bx, y - 4, bx + self.bloque - 2, y + 4, fill=relleno,
                                        outline="" if colocado else COLOR_TENUE)

    # ---------------- Dibujo de los tableros ----------------
    # Todo lleva la etiqueta "tablero" (se borra y redibuja); las animaciones, "anim".

    def rectangulo(self, fila, col):
        x0 = MARGEN + col * self.celda
        y0 = MARGEN + fila * self.celda
        return x0, y0, x0 + self.celda, y0 + self.celda

    def centro(self, fila, col):
        return MARGEN + col * self.celda + self.celda / 2, MARGEN + fila * self.celda + self.celda / 2

    def dibujar_casilla(self, canvas, fila, col, color=None):
        """Casilla de agua (dos tonos de azul) o del color indicado."""
        if color is None:
            color = COLOR_AGUA if (fila + col) % 2 == 0 else COLOR_AGUA_2
        canvas.create_rectangle(self.rectangulo(fila, col), fill=color, outline=COLOR_LINEA, tags="tablero")

    def marca_fallo(self, canvas, fila, col):
        cx, cy = self.centro(fila, col)
        canvas.create_oval(cx - 8, cy - 8, cx + 8, cy + 8, outline=COLOR_ONDA, tags="tablero")
        canvas.create_oval(cx - 4, cy - 4, cx + 4, cy + 4, fill=COLOR_TEXTO, outline="", tags="tablero")

    def marca_fuego(self, canvas, fila, col):
        cx, cy = self.centro(fila, col)
        canvas.create_polygon(cx, cy - 12, cx + 4, cy - 4, cx + 8, cy - 6, cx + 7, cy + 4, cx + 3, cy + 9,
                              cx - 3, cy + 9, cx - 7, cy + 4, cx - 8, cy - 5, cx - 4, cy - 3,
                              fill=COLOR_FUEGO, outline="#d35400", smooth=True, tags="tablero")
        canvas.create_polygon(cx, cy - 4, cx + 4, cy + 3, cx + 2, cy + 7, cx - 2, cy + 7, cx - 4, cy + 3,
                              fill=COLOR_FUEGO_2, outline="", smooth=True, tags="tablero")

    def dibujar_casco(self, canvas, casillas, relleno, borde, ancho=1, detalles=True):
        """Barco con forma de casco (proa en punta) sobre sus casillas."""
        casillas = sorted(casillas)
        horizontal = casillas[0][0] == casillas[-1][0]  # misma fila = horizontal
        x0, y0, _, _ = self.rectangulo(casillas[0][0], casillas[0][1])
        _, _, x1, y1 = self.rectangulo(casillas[-1][0], casillas[-1][1])
        x0, y0, x1, y1 = x0 + 4, y0 + 4, x1 - 4, y1 - 4
        largo = x1 - x0 if horizontal else y1 - y0
        grosor = y1 - y0 if horizontal else x1 - x0
        datos = (x0, y0, horizontal)
        canvas.create_polygon(self.ubicar(datos, [6, 0, largo - 12, 0, largo, grosor / 2, largo - 12, grosor,
                                      6, grosor, 0, grosor - 6, 0, 6]),
                              fill=relleno, outline=borde, width=ancho, tags="tablero")
        if not detalles:
            return
        canvas.create_polygon(self.ubicar(datos, [largo * 0.34, grosor * 0.27, largo * 0.56, grosor * 0.27,  # puente
                                      largo * 0.56, grosor * 0.73, largo * 0.34, grosor * 0.73]),
                              fill="#c9d3db", outline="", tags="tablero")
        n = len(casillas)
        for i in range(n):  # una torreta por casilla, menos donde está el puente
            if n <= 2 or i != n // 2:
                cx, cy = self.ubicar(datos, [self.celda * i + self.celda / 2 - 4, grosor / 2])
                canvas.create_oval(cx - 3, cy - 3, cx + 3, cy + 3, fill="#5d6d7e", outline="", tags="tablero")

    def ubicar(self, datos, puntos):
        """Puntos del barco en (u, v): u a lo largo y v a lo ancho. Si es vertical se giran."""
        x0, y0, horizontal = datos
        resultado = []
        for i in range(0, len(puntos), 2):
            if horizontal:
                resultado += [x0 + puntos[i], y0 + puntos[i + 1]]
            else:
                resultado += [x0 + puntos[i + 1], y0 + puntos[i]]
        return resultado

    def dibujar_marco(self, canvas, activo):
        """Borra el tablero y dibuja el borde (amarillo si está activo) y las coordenadas."""
        canvas.delete("tablero")
        fin = MARGEN + gl.TAMANO * self.celda
        canvas.create_rectangle(MARGEN - 3, MARGEN - 3, fin + 2, fin + 2, tags="tablero",
                                outline=COLOR_APUNTAR if activo else COLOR_MARCO, width=3 if activo else 1)
        for i in range(gl.TAMANO):
            centro = MARGEN + i * self.celda + self.celda // 2
            fuente = (self.familia, 10, "bold")
            canvas.create_text(centro, MARGEN // 2 - 1, text=str(i + 1), fill=COLOR_TENUE, font=fuente, tags="tablero")
            canvas.create_text(MARGEN // 2 - 1, centro, text=gl.LETRAS[i], fill=COLOR_TENUE, font=fuente, tags="tablero")
        for f in range(gl.TAMANO):
            for col in range(gl.TAMANO):
                self.dibujar_casilla(canvas, f, col)

    def dibujar(self):
        # ----- Mi tablero -----
        c = self.canvas_propio
        self.dibujar_marco(c, self.fase == "colocacion")
        for f in range(gl.TAMANO):
            for col in range(gl.TAMANO):
                if self.propio.celdas[f][col] == gl.FALLO:
                    self.marca_fallo(c, f, col)
        formas = self.formas_propias
        if self.fase == "colocacion":
            formas = self.copiar_formas(self.propio)
        for nombre in formas:
            if self.fase != "colocacion" and not self.propio.barcos.get(nombre):  # hundido
                self.dibujar_casco(c, formas[nombre], COLOR_HUNDIDO, COLOR_HUNDIDO_BORDE, 2)
            else:
                self.dibujar_casco(c, formas[nombre], COLOR_BARCO, "#e3e9ee")
        for f in range(gl.TAMANO):
            for col in range(gl.TAMANO):
                if self.propio.celdas[f][col] == gl.TOCADO:
                    self.marca_fuego(c, f, col)

        # Vista previa del barco bajo el mouse (verde = cabe, rojo = no cabe)
        barco = self.siguiente_barco()
        if self.fase == "colocacion" and barco and self.hover and self.hover[0] is c:
            fila, col = self.hover[1], self.hover[2]
            casillas = self.coordenadas_barco(fila, col, barco[1])
            ultima = casillas[-1]
            if gl.dentro_del_tablero(ultima[0], ultima[1]):
                cabe = self.propio.puede_colocar(fila, col, barco[1], self.horizontal)
                self.dibujar_casco(c, casillas, "", COLOR_OK if cabe else COLOR_MAL, 3, detalles=False)
            else:
                for f, cc in casillas:
                    if gl.dentro_del_tablero(f, cc):
                        x0, y0, x1, y1 = self.rectangulo(f, cc)
                        c.create_rectangle(x0 + 3, y0 + 3, x1 - 3, y1 - 3, outline=COLOR_MAL, width=3, tags="tablero")
        c.tag_raise("anim")  # las animaciones siempre encima

        # ----- Tablero rival -----
        r = self.canvas_rival
        apuntando = self.fase == "batalla" and self.mi_turno and not self.esperando_resultado
        self.dibujar_marco(r, apuntando)
        for f in range(gl.TAMANO):
            for col in range(gl.TAMANO):
                if self.seguimiento.celdas[f][col] == gl.FALLO:
                    self.marca_fallo(r, f, col)
        if self.modo == "local" and self.fase == "fin":  # revelar los barcos de la CPU
            for nombre in self.formas_rival:
                if nombre not in self.hundidos_rival:
                    self.dibujar_casco(r, self.formas_rival[nombre], COLOR_BARCO_RIVAL, COLOR_TENUE)
        hundidas = []
        for casillas in self.hundidos_rival.values():
            hundidas = hundidas + casillas
        for f in range(gl.TAMANO):
            for col in range(gl.TAMANO):
                if self.seguimiento.celdas[f][col] == gl.TOCADO and (f, col) not in hundidas:
                    self.dibujar_casilla(r, f, col, COLOR_TOCADO)
                    self.marca_fuego(r, f, col)
        for casillas in self.hundidos_rival.values():  # hundidos: barco rojo oscuro con X
            if len(casillas) > 0:
                for f, col in casillas:
                    self.dibujar_casilla(r, f, col, "#3a1414")
                self.dibujar_casco(r, casillas, COLOR_HUNDIDO, COLOR_HUNDIDO_BORDE, 2)
                for f, col in casillas:
                    x0, y0, x1, y1 = self.rectangulo(f, col)
                    r.create_line(x0 + 9, y0 + 9, x1 - 9, y1 - 9, fill=COLOR_HUNDIDO_BORDE, width=3, tags="tablero")
                    r.create_line(x0 + 9, y1 - 9, x1 - 9, y0 + 9, fill=COLOR_HUNDIDO_BORDE, width=3, tags="tablero")

        # Mira para apuntar
        if apuntando and self.hover and self.hover[0] is r:
            fila, col = self.hover[1], self.hover[2]
            if not self.seguimiento.ya_disparado(fila, col):
                cx, cy = self.centro(fila, col)
                a = self.celda / 2 - 3
                r.create_oval(cx - a, cy - a, cx + a, cy + a, outline=COLOR_APUNTAR, width=2, tags="tablero")
                for x_1, y_1, x_2, y_2 in [(-a - 4, 0, -4, 0), (4, 0, a + 4, 0), (0, -a - 4, 0, -4), (0, 4, 0, a + 4)]:
                    r.create_line(cx + x_1, cy + y_1, cx + x_2, cy + y_2, fill=COLOR_APUNTAR, width=2, tags="tablero")
                r.create_oval(cx - 2, cy - 2, cx + 2, cy + 2, fill=COLOR_MAL, outline="", tags="tablero")
        r.tag_raise("anim")

    # ---------------- Animaciones ----------------
    # Cada animación es un diccionario en self.animaciones. Cada 30 ms se borran
    # todas y se dibuja el siguiente cuadro de cada una.

    def agregar_animacion(self, canvas, tipo, fila, col, escala=1.0, espera=0):
        """tipo: "proyectil", "explosion" o "salpicadura". espera: cuadros antes de empezar."""
        cx, cy = self.centro(fila, col)
        chispas = [random.uniform(0, 2 * math.pi) for i in range(9)]
        gotas = [(random.uniform(-1, 1), random.uniform(0.6, 1.2)) for i in range(7)]
        self.animaciones.append({"canvas": canvas, "tipo": tipo, "cx": cx, "cy": cy, "paso": 0,
                                 "total": 13 if tipo == "proyectil" else 14, "espera": espera,
                                 "escala": escala, "chispas": chispas, "gotas": gotas})

    def animar_tableros(self):
        self.canvas_propio.delete("anim")
        self.canvas_rival.delete("anim")
        siguen = []
        for a in self.animaciones:
            if a["espera"] > 0:
                a["espera"] = a["espera"] - 1
            else:
                t = a["paso"] / (a["total"] - 1)  # avance de 0 a 1
                if a["tipo"] == "proyectil":
                    self.cuadro_proyectil(a["canvas"], a["cx"], a["cy"], t)
                elif a["tipo"] == "explosion":
                    self.cuadro_explosion(a["canvas"], a["cx"], a["cy"], t, a)
                else:
                    self.cuadro_salpicadura(a["canvas"], a["cx"], a["cy"], t, a)
                a["paso"] = a["paso"] + 1
            if a["paso"] < a["total"]:
                siguen.append(a)
        self.animaciones = siguen
        self.id_animacion = self.root.after(CUADRO, self.animar_tableros)

    def cuadro_proyectil(self, canvas, cx, cy, t):
        """Bala que cae en diagonal con una estela de fuego."""
        sx = cx + 90  # punto de salida
        sy = cy - 140
        for k in [1, 2, 3, 4]:
            te = max(0.0, t - k * 0.06)
            ex = sx + (cx - sx) * te
            ey = sy + (cy - sy) * te
            rad = 4 - k * 0.7
            canvas.create_oval(ex - rad, ey - rad, ex + rad, ey + rad, outline="", tags="anim",
                               fill=mezclar_color("#f9e04b", COLOR_AGUA, k / 5))
        x = sx + (cx - sx) * t
        y = sy + (cy - sy) * t
        canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#2c3e50", outline=COLOR_FUEGO_2, width=2, tags="anim")

    def cuadro_explosion(self, canvas, cx, cy, t, a):
        """Círculos de fuego que crecen y chispas hacia afuera."""
        rad = (6 + 20 * t) * a["escala"]
        color = mezclar_color("#fff3b0", COLOR_TOCADO, t)
        canvas.create_oval(cx - rad, cy - rad, cx + rad, cy + rad, fill="" if t > 0.6 else color,
                           outline=color, width=3, tags="anim")
        if t < 0.7:
            r2 = rad * 0.55
            canvas.create_oval(cx - r2, cy - r2, cx + r2, cy + r2, outline="", tags="anim",
                               fill=mezclar_color("#ffffff", COLOR_FUEGO, t * 1.4))
        for angulo in a["chispas"]:
            canvas.create_line(cx + rad * 0.7 * math.cos(angulo), cy + rad * 0.7 * math.sin(angulo),
                               cx + rad * 1.25 * math.cos(angulo), cy + rad * 1.25 * math.sin(angulo),
                               fill=mezclar_color(COLOR_FUEGO_2, "#5b1f1f", t), width=2, tags="anim")

    def cuadro_salpicadura(self, canvas, cx, cy, t, a):
        """Ondas en el agua y gotas que saltan y caen."""
        color = mezclar_color("#ffffff", COLOR_AGUA, t)
        for factor in [1.0, 0.6]:
            rad = (4 + 16 * t) * factor
            canvas.create_oval(cx - rad, cy - rad * 0.7, cx + rad, cy + rad * 0.7, outline=color, width=2, tags="anim")
        for dx, fuerza in a["gotas"]:
            gx = cx + dx * 16 * t
            gy = cy - 26 * fuerza * t + 34 * t * t  # sube y luego cae
            canvas.create_oval(gx - 2, gy - 2, gx + 2, gy + 2, fill=color, outline="", tags="anim")

    def efecto_impacto(self, canvas, fila, col, resultado, casillas_hundidas):
        """Sonido + animación según el resultado del disparo."""
        if resultado == gl.R_AGUA:
            self.sonar("agua")
            self.agregar_animacion(canvas, "salpicadura", fila, col)
        elif resultado == gl.R_TOCADO:
            self.sonar("tocado")
            self.agregar_animacion(canvas, "explosion", fila, col)
        elif resultado == gl.R_HUNDIDO:
            self.sonar("hundido")
            self.agregar_animacion(canvas, "explosion", fila, col, escala=1.4)
            numero = 1  # explosiones en cadena por el resto del barco, una cada 90 ms
            for casilla in casillas_hundidas:
                if casilla != (fila, col):
                    self.agregar_animacion(canvas, "explosion", casilla[0], casilla[1], 1.1, 3 * numero)
                    numero = numero + 1
            self.parpadeos = 6
            self.parpadear()

    def parpadear(self):
        """Hace titilar el texto del disparo entre dorado y rojo."""
        if self.parpadeos > 0:
            self.lbl_detalle.config(fg=COLOR_ORO if self.parpadeos % 2 == 0 else COLOR_MAL)
            self.parpadeos = self.parpadeos - 1
            self.esperar(120, self.parpadear)

    # ---------------- Mouse y cierre ----------------

    def al_mover_mouse(self, evento):
        celda = self.celda_desde_evento(evento)
        nuevo = None
        if celda is not None:
            nuevo = (evento.widget, celda[0], celda[1])
        if nuevo != self.hover:  # solo redibujar si cambió de casilla
            self.hover = nuevo
            self.dibujar()

    def al_salir_mouse(self, evento):
        if self.hover is not None:
            self.hover = None
            self.dibujar()

    def cerrar(self):
        if self.cerrado:
            return
        self.cerrado = True
        self.musica.detener()
        self.cancelar_tareas()
        self.root.after_cancel(self.id_cabecera)
        self.root.after_cancel(self.id_animacion)
        if self.conexion is not None:
            self.root.after_cancel(self.id_cola)
            self.conexion.cerrar()
        self.root.destroy()


def abrir_ventana(modo, conexion=None, soy_anfitrion=False, nombre="Jugador", nombre_rival=None):
    """Abre la ventana del juego y espera hasta que el jugador la cierre.
    modo: "local" (vs CPU) o "red" (requiere una Conexion de server/client)."""
    ventana = VentanaJuego(modo, conexion, soy_anfitrion, nombre, nombre_rival)
    try:
        ventana.root.mainloop()
    finally:
        ventana.musica.detener()  # si se salió por Ctrl+C o un error, igual se apaga la música

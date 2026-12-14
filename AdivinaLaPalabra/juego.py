import math
import tkinter as tk
from tkinter import messagebox

from client import ClienteJuego
from game_logic import (
    COSTO_PISTA_LETRA,
    COSTO_PISTA_TEXTO,
    EMOTES,
    MAX_INTENTOS,
    TIEMPO_RONDA,
    VALOR_INICIAL,
    LogicaJuego,
    normalizar_texto,
)
from server import ServidorJuego, obtener_ip_local

# los colores del fondo 

BG_FONDO = "#111827"          # Fondo general
BG_PANEL = "#1B2340"          # Contenedores internos
BG_SUPERFICIE = "#242E4A"     # Tarjetas principales
BG_SECUNDARIO = "#303B5C"     # Botones secundarios
BG_HOVER = "#3D4B75"          # Efecto al pasar el mouse
BORDE_SUAVE = "#465578"       # Bordes normales
BORDE_FUERTE = "#6476A6"      # Bordes destacados
TEXTO_PRINCIPAL = "#F8FAFC"   # Texto principal
TEXTO_SECUNDARIO = "#CBD5E1"  # Texto secundario
TEXTO_TENUE = "#94A3B8"       # Texto menos destacado

# Botones principales
BTN_PRIMARIO_BG = "#6756D9"   # Fondo violeta
BTN_PRIMARIO_FG = "#FFFFFF"   # Texto blanco
BTN_PRIMARIO_HOVER = "#5141B8" # Violeta al pasar el mouse
ACENTO_CORAL = "#FB7185"      # Indicador de turno
ACENTO_AZUL = "#38BDF8"       # Reloj /temporizador
ACENTO_CIRUELA = "#A78BFA"    # Etiqueta de nivel
ACENTO_CIRUELA_BG = "#2A2148" # Fondo de etiqueta
ESTADO_OK = "#34D399"         # Mensajes de éxito
ESTADO_OK_BG = "#123B35"      # Fondo de éxito
ESTADO_AVISO = "#FBBF24"      # Advertencias
ESTADO_AVISO_BG = "#443318"   # Fondo de advertencia
ESTADO_ERROR = "#FB7185"      # Errores
ESTADO_ERROR_BG = "#451F2B"   # Fondo de error


class JuegoPalabras:
    def __init__(self, root):
        self.root = root
        self.root.title("Adivina la Palabra")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_FONDO)
        self._centrar_ventana(630, 725)

        self.modo = None
        self.logica = LogicaJuego("solo")
        self.servidor = None
        self.cliente = None

        self.nombre_local = "Jugador"
        self.nombre_rival = "Amigo"
        self.puntos_local = 0
        self.puntos_rival = 0

        # el estado visual del host y eso
        self.pista_actual = []
        self.pistas_usadas = []
        self.intentos = MAX_INTENTOS
        self.valor_palabra = VALOR_INICIAL

        self.tiempo_total = TIEMPO_RONDA
        self.tiempo_restante = float(TIEMPO_RONDA)
        self.job_timer = None

        self.canvas_fichas = None
        self.canvas_barra = None
        self.barras_intentos = []
        self.botones_emote = []
        self.chat_log = None
        self.chat_vacio = True
        self.emote_en_cooldown = False

        self.mostrar_bienvenida()

    def _centrar_ventana(self, ancho, alto):
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - ancho) // 2
        y = max(20, (self.root.winfo_screenheight() - alto) // 2 - 20)
        self.root.geometry(f"{ancho}x{alto}+{x}+{y}")

    def _detener_timer(self):
        if self.job_timer:
            self.root.after_cancel(self.job_timer)
            self.job_timer = None

    def _limpiar_vista(self):
        self._detener_timer()
        self.root.unbind("<Return>")
        self.botones_emote.clear()
        self.chat_log = None
        for widget in self.root.winfo_children():
            widget.destroy()

    def cerrar_red(self):
        if self.servidor:
            self.servidor.cerrar()
            self.servidor = None
        if self.cliente:
            self.cliente.cerrar()
            self.cliente = None

    def _crear_boton(self, parent, texto, comando, variante="secundario", **kwargs):
        estilos = {
            "primario": (BTN_PRIMARIO_BG, BTN_PRIMARIO_FG, BTN_PRIMARIO_HOVER),
            "secundario": (BG_SECUNDARIO, TEXTO_PRINCIPAL, BG_HOVER),
            "superficie": (BG_SUPERFICIE, TEXTO_PRINCIPAL, BG_PANEL),
        }
        bg, fg, hover = estilos.get(variante, estilos["secundario"])

        btn = tk.Button(
            parent,
            text=texto,
            command=comando,
            bg=bg,
            fg=fg,
            activebackground=hover,
            activeforeground=fg,
            disabledforeground=TEXTO_TENUE,
            relief=tk.FLAT,
            bd=0,
            cursor="hand2",
            **kwargs
        )
        btn.bind("<Enter>", lambda _: btn.config(bg=hover) if btn["state"] == tk.NORMAL else None)
        btn.bind("<Leave>", lambda _: btn.config(bg=bg) if btn["state"] == tk.NORMAL else None)
        return btn

    def _crear_input(self, parent, font=("Segoe UI", 11), justify="left", width=None, bg_base=BG_SUPERFICIE):
        caja = tk.Frame(
            parent,
            bg=bg_base,
            highlightbackground=BORDE_SUAVE,
            highlightthickness=1,
            padx=12,
            pady=8
        )
        opciones = {
            "bg": bg_base,
            "fg": TEXTO_PRINCIPAL,
            "disabledbackground": BG_PANEL,
            "disabledforeground": TEXTO_TENUE,
            "insertbackground": TEXTO_PRINCIPAL,
            "relief": tk.FLAT,
            "bd": 0,
            "font": font,
            "justify": justify,
        }
        if width:
            opciones["width"] = width

        entry = tk.Entry(caja, **opciones)
        entry.pack(fill=tk.BOTH, expand=True)
        entry.bind("<FocusIn>", lambda _: caja.config(highlightbackground=ACENTO_AZUL, highlightthickness=2))
        entry.bind("<FocusOut>", lambda _: caja.config(highlightbackground=BORDE_SUAVE, highlightthickness=1))
        return caja, entry

    def _alternar_input(self, caja, entry, habilitado, bg_activo=BG_SUPERFICIE):
        if habilitado:
            caja.config(bg=bg_activo, highlightbackground=BORDE_SUAVE)
            entry.config(state=tk.NORMAL, bg=bg_activo)
        else:
            caja.config(bg=BG_PANEL, highlightbackground=BORDE_SUAVE, highlightthickness=1)
            entry.config(state=tk.DISABLED, bg=BG_PANEL)

    # --- la pantalla inicial-------

    def mostrar_bienvenida(self):
        self.cerrar_red()
        self._limpiar_vista()

        contenedor = tk.Frame(self.root, bg=BG_FONDO)
        contenedor.place(relx=0.5, rely=0.48, anchor="center")

        franja = tk.Frame(contenedor, bg=BG_FONDO)
        franja.pack(pady=(0, 14))
        for color in (ACENTO_CORAL, ESTADO_AVISO, ACENTO_AZUL):
            tk.Frame(franja, bg=color, width=16, height=4).pack(side=tk.LEFT, padx=2)

        tk.Label(
            contenedor,
            text="Adivina la Palabra",
            font=("Segoe UI", 26, "bold"),
            bg=BG_FONDO,
            fg=TEXTO_PRINCIPAL
        ).pack(pady=(0, 26))

        # --- Reglas del juego ---

        panel_reglas = tk.Frame(
            contenedor,
            bg=BG_PANEL,
            padx=20,
            pady=12
        )
        panel_reglas.pack(pady=(0, 18), fill=tk.X)

        tk.Label(
            panel_reglas,
            text="¿CÓMO JUGAR?",
            font=("Segoe UI", 12, "bold"),
            bg=BG_PANEL,
            fg=ACENTO_AZUL
        ).pack(anchor="w", pady=(0, 8))    

        reglas = (
            "• Adivina la palabra secreta según las pistas.\n"
            "• Tienes 4 intentos para descubrir cada palabra.\n"
            "• Cada ronda tiene un límite de 25 segundos.\n"
            "• Los errores descuentan 25 puntos.\n"
            "• Puedes utilizar pistas, pero tienen un costo:\n"
            "   - Pista de texto: Resta 10 puntos.\n"
            "   - Revelar una letra: Resta 15 puntos.\n"
            "• ¡Completa los niveles y consigue la mayor puntuación!"
        )
        tk.Label(
            panel_reglas,
            text=reglas,
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXTO_SECUNDARIO,
            justify=tk.LEFT,
            anchor="w"
        ).pack(anchor="w")

        btn_entrar = self._crear_boton(
            contenedor,
            "Entrar",
            self.mostrar_menu,
            variante="primario",
            font=("Segoe UI", 11, "bold"),
            width=18,
            pady=11
        )
        btn_entrar.pack()

        self.root.bind("<Return>", lambda _: self.mostrar_menu())
        tk.Label(
            contenedor,
            text="Desarrollado por:",
            font=("Segoe UI", 8, "bold"),
            bg=BG_FONDO,
            fg=ACENTO_AZUL
        ).pack(pady=(18, 3))

        tk.Label(
            contenedor,
            text="Mateo Rodriguez · Thaís Iza · Odhalis Sanmartin",
            font=("Segoe UI", 8),
            bg=BG_FONDO,    
            fg=TEXTO_TENUE
        ).pack()

    # --- elejir el modo ahi ---

    def mostrar_menu(self):
        self.cerrar_red()
        self._limpiar_vista()

        tarjeta = tk.Frame(
            self.root,
            bg=BG_SUPERFICIE,
            highlightbackground=BORDE_SUAVE,
            highlightthickness=1,
            padx=36,
            pady=30
        )
        tarjeta.place(relx=0.5, rely=0.5, anchor="center", width=435)

        tk.Label(
            tarjeta,
            text="Adivina la palabra",
            font=("Segoe UI", 19, "bold"),
            bg=BG_SUPERFICIE,
            fg=TEXTO_PRINCIPAL
        ).pack(anchor="w")

        tk.Label(
            tarjeta,
            text="Pon tu nombre y elige si juegas solo o con un amigo.",
            font=("Segoe UI", 10),
            bg=BG_SUPERFICIE,
            fg=TEXTO_SECUNDARIO
        ).pack(anchor="w", pady=(4, 22))

        tk.Label(
            tarjeta,
            text="Tu nombre",
            font=("Segoe UI", 9, "bold"),
            bg=BG_SUPERFICIE,
            fg=TEXTO_SECUNDARIO
        ).pack(anchor="w", pady=(0, 6))

        self.box_nombre, self.entry_nombre = self._crear_input(
            tarjeta, font=("Segoe UI", 11, "bold"), bg_base=BG_PANEL
        )
        self.entry_nombre.insert(0, self.nombre_local)
        self.box_nombre.pack(fill=tk.X, pady=(0, 14))

        self.btn_solo = self._crear_boton(
            tarjeta,
            "Jugar solo",
            self.iniciar_solo,
            variante="primario",
            font=("Segoe UI", 10, "bold"),
            pady=11
        )
        self.btn_solo.pack(fill=tk.X)

        fila_div = tk.Frame(tarjeta, bg=BG_SUPERFICIE)
        fila_div.pack(fill=tk.X, pady=20)
        tk.Frame(fila_div, bg=BORDE_SUAVE, height=1).pack(side=tk.LEFT, fill=tk.X, expand=True, pady=6)
        tk.Label(
            fila_div,
            text="o en la misma red",
            font=("Segoe UI", 9, "bold"),
            bg=BG_SUPERFICIE,
            fg=ACENTO_AZUL,
            padx=10
        ).pack(side=tk.LEFT)
        tk.Frame(fila_div, bg=BORDE_SUAVE, height=1).pack(side=tk.LEFT, fill=tk.X, expand=True, pady=6)

        tk.Label(
            tarjeta,
            text="IP de quien creó la sala",
            font=("Segoe UI", 9, "bold"),
            bg=BG_SUPERFICIE,
            fg=TEXTO_SECUNDARIO
        ).pack(anchor="w", pady=(0, 6))

        self.box_ip, self.entry_ip = self._crear_input(
            tarjeta, font=("Consolas", 11), bg_base=BG_PANEL
        )
        self.entry_ip.insert(0, "127.0.0.1")
        self.box_ip.pack(fill=tk.X, pady=(0, 12))

        fila_red = tk.Frame(tarjeta, bg=BG_SUPERFICIE)
        fila_red.pack(fill=tk.X)

        self.btn_host = self._crear_boton(
            fila_red,
            "Crear sala",
            self.iniciar_host,
            variante="secundario",
            font=("Segoe UI", 10, "bold"),
            pady=10
        )
        self.btn_host.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 6))

        self.btn_cliente = self._crear_boton(
            fila_red,
            "Unirme",
            self.iniciar_cliente,
            variante="secundario",
            font=("Segoe UI", 10, "bold"),
            pady=10
        )
        self.btn_cliente.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(6, 0))

        self.lbl_estado_menu = tk.Label(
            tarjeta,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg=BG_SUPERFICIE,
            fg=ACENTO_CORAL,
            wraplength=360,
            justify="left"
        )
        self.lbl_estado_menu.pack(anchor="w", pady=(10, 0))

        self.btn_cancelar_red = tk.Button(
            tarjeta,
            text="Cancelar",
            font=("Segoe UI", 9, "underline"),
            bg=BG_SUPERFICIE,
            fg=TEXTO_SECUNDARIO,
            activebackground=BG_SUPERFICIE,
            activeforeground=ESTADO_ERROR,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.cancelar_espera_red
        )

        btn_volver_inicio = tk.Button(
            tarjeta,
            text="Volver",
            font=("Segoe UI", 9),
            bg=BG_SUPERFICIE,
            fg=TEXTO_TENUE,
            activebackground=BG_SUPERFICIE,
            activeforeground=TEXTO_PRINCIPAL,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.mostrar_bienvenida
        )
        btn_volver_inicio.pack(anchor="w", pady=(10, 0))

    def _bloquear_controles_menu(self, bloqueado):
        estado = tk.DISABLED if bloqueado else tk.NORMAL
        self.btn_solo.config(state=estado)
        self.btn_host.config(state=estado)
        self.btn_cliente.config(state=estado)
        self._alternar_input(self.box_nombre, self.entry_nombre, not bloqueado, bg_activo=BG_PANEL)
        self._alternar_input(self.box_ip, self.entry_ip, not bloqueado, bg_activo=BG_PANEL)
        if bloqueado:
            self.btn_cancelar_red.pack(anchor="w", pady=(4, 0))
        else:
            self.btn_cancelar_red.pack_forget()

    def cancelar_espera_red(self):
        self.cerrar_red()
        self._bloquear_controles_menu(False)
        self.lbl_estado_menu.config(text="Espera cancelada.")


    # ---los modos ---

    def iniciar_solo(self):
        self.nombre_local = self.entry_nombre.get().strip() or "Jugador"
        self.modo = "solo"
        self.logica = LogicaJuego("solo")
        self.logica.iniciar_partida()
        self.puntos_local = 0

        self.construir_tablero()
        self.siguiente_palabra_solo()

    def iniciar_host(self):
        if self.servidor or self.cliente:
            return
        self.nombre_local = self.entry_nombre.get().strip() or "Anfitrión"
        self.modo = "host"
        self._bloquear_controles_menu(True)

        ip_local = obtener_ip_local()
        self.lbl_estado_menu.config(
            text=f"Sala lista. Pásale esta IP a tu amigo: {ip_local}\nEsperando a que entre..."
        )

        self.servidor = ServidorJuego(
            on_cliente_conectado=lambda: self.root.after(0, self.arrancar_partida_host),
            on_mensaje=lambda msg: self.root.after(0, lambda m=msg: self.procesar_mensaje(m)),
            on_error=lambda err: self.root.after(0, lambda e=err: self._error_conexion_menu(e)),
            on_desconexion=lambda: self.root.after(0, self._mostrar_alerta_desconexion),
        )
        self.servidor.iniciar()

    def iniciar_cliente(self):
        if self.servidor or self.cliente:
            return
        self.nombre_local = self.entry_nombre.get().strip() or "Invitado"
        ip = self.entry_ip.get().strip() or "127.0.0.1"
        self.modo = "cliente"
        self._bloquear_controles_menu(True)
        self.lbl_estado_menu.config(text=f"Buscando sala en {ip}...")

        self.cliente = ClienteJuego(
            on_conectado=lambda: self.root.after(0, self.arrancar_partida_cliente),
            on_mensaje=lambda msg: self.root.after(0, lambda m=msg: self.procesar_mensaje(m)),
            on_error=lambda err: self.root.after(0, lambda e=err: self._error_conexion_menu(e)),
            on_desconexion=lambda: self.root.after(0, self._mostrar_alerta_desconexion),
        )
        self.cliente.conectar(ip)

    def _error_conexion_menu(self, mensaje):
        self.cerrar_red()
        self._bloquear_controles_menu(False)
        self.lbl_estado_menu.config(text="")
        messagebox.showerror("No se pudo conectar", mensaje)

    def _mostrar_alerta_desconexion(self):
        self.cerrar_red()
        messagebox.showinfo("Partida terminada", "El otro jugador salió de la sala.")
        self.mostrar_menu()

    def _enviar_red(self, datos):
        if self.modo == "host" and self.servidor:
            self.servidor.enviar(datos)
        elif self.modo == "cliente" and self.cliente:
            self.cliente.enviar(datos)

    # --- tablero de la partida ---

    def construir_tablero(self):
        self._limpiar_vista()
        self.emote_en_cooldown = False
        self.chat_vacio = True
        margen = 36

        top_bar = tk.Frame(self.root, bg=BG_FONDO)
        top_bar.pack(fill=tk.X, padx=margen, pady=(18, 8))

        self.lbl_nivel = tk.Label(
            top_bar,
            text="Nivel 1 · Comida rápida",
            font=("Segoe UI", 10, "bold"),
            bg=ACENTO_CIRUELA_BG,
            fg=ACENTO_CIRUELA,
            padx=12,
            pady=4
        )
        self.lbl_nivel.pack(side=tk.LEFT)

        self.lbl_timer = tk.Label(
            top_bar,
            text=f"{TIEMPO_RONDA}s",
            font=("Consolas", 11, "bold"),
            bg=BG_SUPERFICIE,
            fg=ACENTO_AZUL,
            highlightbackground=BORDE_SUAVE,
            highlightthickness=1,
            padx=10,
            pady=3
        )
        self.lbl_timer.pack(side=tk.RIGHT)

        self.lbl_progreso = tk.Label(
            top_bar,
            text="Palabra 1 de 5",
            font=("Segoe UI", 9, "bold"),
            bg=BG_PANEL,
            fg=TEXTO_SECUNDARIO,
            padx=10,
            pady=4
        )
        self.lbl_progreso.pack(side=tk.RIGHT, padx=(0, 8))

        self.canvas_barra = tk.Canvas(self.root, height=5, bg=BG_SECUNDARIO, highlightthickness=0)
        self.canvas_barra.pack(fill=tk.X, padx=margen, pady=(0, 12))
        self.rect_barra = self.canvas_barra.create_rectangle(0, 0, 558, 5, fill=ACENTO_AZUL, width=0)

        zona_marcador = tk.Frame(self.root, bg=BG_FONDO)
        zona_marcador.pack(fill=tk.X, padx=margen, pady=(0, 12))

        if self.modo == "solo":
            self.card_local = tk.Frame(
                zona_marcador,
                bg=BG_SUPERFICIE,
                highlightbackground=BORDE_SUAVE,
                highlightthickness=1,
                padx=16,
                pady=10
            )
            self.card_local.pack(fill=tk.X)

            self.lbl_nombre_local = tk.Label(
                self.card_local,
                text=self.nombre_local,
                font=("Segoe UI", 10, "bold"),
                bg=BG_SUPERFICIE,
                fg=TEXTO_SECUNDARIO
            )
            self.lbl_nombre_local.pack(side=tk.LEFT)

            self.lbl_pts_local = tk.Label(
                self.card_local,
                text="0 pts",
                font=("Segoe UI", 12, "bold"),
                bg=BG_SUPERFICIE,
                fg=ACENTO_AZUL
            )
            self.lbl_pts_local.pack(side=tk.RIGHT)
        else:
            self.card_local = tk.Frame(
                zona_marcador,
                bg=BG_SUPERFICIE,
                highlightbackground=ACENTO_CORAL,
                highlightthickness=2,
                padx=14,
                pady=8
            )
            self.card_local.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 6))

            fila_l = tk.Frame(self.card_local, bg=BG_SUPERFICIE)
            fila_l.pack(fill=tk.X)
            self.lbl_nombre_local = tk.Label(
                fila_l,
                text=self.nombre_local,
                font=("Segoe UI", 10, "bold"),
                bg=BG_SUPERFICIE,
                fg=TEXTO_PRINCIPAL
            )
            self.lbl_nombre_local.pack(side=tk.LEFT)
            self.lbl_pts_local = tk.Label(
                fila_l,
                text="0 pts",
                font=("Segoe UI", 11, "bold"),
                bg=BG_SUPERFICIE,
                fg=ACENTO_CORAL
            )
            self.lbl_pts_local.pack(side=tk.RIGHT)

            self.lbl_estado_local = tk.Label(
                self.card_local,
                text="Tu turno",
                font=("Segoe UI", 8, "bold"),
                bg=BG_SUPERFICIE,
                fg=ACENTO_CORAL
            )
            self.lbl_estado_local.pack(anchor="w", pady=(2, 0))

            self.card_rival = tk.Frame(
                zona_marcador,
                bg=BG_PANEL,
                highlightbackground=BORDE_SUAVE,
                highlightthickness=1,
                padx=14,
                pady=8
            )
            self.card_rival.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(6, 0))

            fila_r = tk.Frame(self.card_rival, bg=BG_PANEL)
            fila_r.pack(fill=tk.X)
            self.lbl_nombre_rival = tk.Label(
                fila_r,
                text=self.nombre_rival,
                font=("Segoe UI", 10, "bold"),
                bg=BG_PANEL,
                fg=TEXTO_SECUNDARIO
            )
            self.lbl_nombre_rival.pack(side=tk.LEFT)
            self.lbl_pts_rival = tk.Label(
                fila_r,
                text="0 pts",
                font=("Segoe UI", 11, "bold"),
                bg=BG_PANEL,
                fg=TEXTO_SECUNDARIO
            )
            self.lbl_pts_rival.pack(side=tk.RIGHT)

            self.lbl_estado_rival = tk.Label(
                self.card_rival,
                text="Esperando...",
                font=("Segoe UI", 8),
                bg=BG_PANEL,
                fg=TEXTO_TENUE
            )
            self.lbl_estado_rival.pack(anchor="w", pady=(2, 0))

        tablero = tk.Frame(
            self.root,
            bg=BG_SUPERFICIE,
            highlightbackground=BORDE_SUAVE,
            highlightthickness=1,
            padx=20,
            pady=14
        )
        tablero.pack(fill=tk.X, padx=margen)

        fila_info_ronda = tk.Frame(tablero, bg=BG_SUPERFICIE)
        fila_info_ronda.pack(fill=tk.X)

        bloque_intentos = tk.Frame(fila_info_ronda, bg=BG_SUPERFICIE)
        bloque_intentos.pack(side=tk.LEFT)

        tk.Label(
            bloque_intentos,
            text="Oportunidades",
            font=("Segoe UI", 8, "bold"),
            bg=BG_SUPERFICIE,
            fg=TEXTO_SECUNDARIO
        ).pack(side=tk.LEFT, padx=(0, 8))

        self.barras_intentos = []
        for _ in range(MAX_INTENTOS):
            pip = tk.Frame(bloque_intentos, bg=ACENTO_AZUL, width=22, height=6)
            pip.pack(side=tk.LEFT, padx=2)
            self.barras_intentos.append(pip)

        self.lbl_valor = tk.Label(
            fila_info_ronda,
            text=f"Vale {VALOR_INICIAL} pts",
            font=("Segoe UI", 8, "bold"),
            bg=ESTADO_OK_BG,
            fg=ESTADO_OK,
            padx=10,
            pady=3
        )
        self.lbl_valor.pack(side=tk.RIGHT)

        self.canvas_fichas = tk.Canvas(tablero, width=518, height=74, bg=BG_SUPERFICIE, highlightthickness=0)
        self.canvas_fichas.pack(pady=(12, 8))

        caja_pistas = tk.Frame(
            tablero,
            bg=BG_PANEL,
            highlightbackground=BORDE_SUAVE,
            highlightthickness=1,
            padx=14,
            pady=9
        )
        caja_pistas.pack(fill=tk.X)

        tk.Label(
            caja_pistas,
            text="Pistas",
            font=("Segoe UI", 8, "bold"),
            bg=BG_PANEL,
            fg=ACENTO_AZUL
        ).pack(anchor="w", pady=(0, 3))

        self.lbl_pistas = tk.Label(
            caja_pistas,
            text="",
            font=("Segoe UI", 9),
            bg=BG_PANEL,
            fg=TEXTO_SECUNDARIO,
            justify="left",
            anchor="w",
            wraplength=486
        )
        self.lbl_pistas.pack(fill=tk.X)

        fila_respuesta = tk.Frame(self.root, bg=BG_FONDO)
        fila_respuesta.pack(fill=tk.X, padx=margen, pady=(12, 8))

        self.box_respuesta, self.entry_respuesta = self._crear_input(
            fila_respuesta,
            font=("Consolas", 13, "bold"),
            justify="center",
            bg_base=BG_SUPERFICIE
        )
        self.box_respuesta.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 8))
        self.entry_respuesta.bind("<Return>", lambda _: self.enviar_jugada())

        self.btn_comprobar = self._crear_boton(
            fila_respuesta,
            "Probar",
            self.enviar_jugada,
            variante="primario",
            font=("Segoe UI", 10, "bold"),
            padx=22,
            pady=10
        )
        self.btn_comprobar.pack(side=tk.LEFT)

        fila_ayudas = tk.Frame(self.root, bg=BG_FONDO)
        fila_ayudas.pack(fill=tk.X, padx=margen)

        self.btn_pista_texto = self._crear_boton(
            fila_ayudas,
            f"Pedir una pista (-{COSTO_PISTA_TEXTO} pts)",
            self.solicitar_pista_texto,
            variante="secundario",
            font=("Segoe UI", 9, "bold"),
            pady=8
        )
        self.btn_pista_texto.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        self.btn_pista_letra = self._crear_boton(
            fila_ayudas,
            f"Mostrar una letra (-{COSTO_PISTA_LETRA} pts)",
            self.solicitar_pista_letra,
            variante="secundario",
            font=("Segoe UI", 9, "bold"),
            pady=8
        )
        self.btn_pista_letra.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 0))

        self.lbl_feedback = tk.Label(
            self.root,
            text="",
            font=("Segoe UI", 9, "bold"),
            bg=BG_FONDO,
            fg=TEXTO_SECUNDARIO,
            height=1
        )
        self.lbl_feedback.pack(pady=(8, 6))

        # --- el mini chat god ---
        panel_chat = tk.Frame(
            self.root,
            bg=BG_PANEL,
            highlightbackground=BORDE_SUAVE,
            highlightthickness=1,
            padx=10,
            pady=8
        )
        panel_chat.pack(fill=tk.X, padx=margen)

        self.chat_log = tk.Text(
            panel_chat,
            height=3,
            bg=BG_SUPERFICIE,
            fg=TEXTO_PRINCIPAL,
            font=("Segoe UI", 8),
            relief=tk.FLAT,
            bd=0,
            padx=8,
            pady=5,
            wrap=tk.WORD,
            cursor="arrow",
            state=tk.DISABLED,
        )
        self.chat_log.pack(fill=tk.X, pady=(0, 6))
        self.chat_log.tag_config("placeholder", foreground=TEXTO_TENUE)
        self.chat_log.tag_config("autor_local", foreground=ACENTO_AZUL, font=("Segoe UI", 8, "bold"))
        self.chat_log.tag_config("autor_rival", foreground=ACENTO_CORAL, font=("Segoe UI", 8, "bold"))
        for idx, em in enumerate(EMOTES):
            self.chat_log.tag_config(f"emote_{idx}", foreground=em["color"], font=("Segoe UI", 8, "bold"))


        

        self._poner_placeholder_chat()

        fila_botones_chat = tk.Frame(panel_chat, bg=BG_PANEL)
        fila_botones_chat.pack(fill=tk.X)

        self.botones_emote = []
        for idx, em in enumerate(EMOTES):
            btn_em = tk.Button(
                fila_botones_chat,
                text=em["texto"],
                font=("Segoe UI", 8, "bold"),
                bg=BG_SUPERFICIE,
                fg=em["color"],
                activebackground=em["bg"],
                activeforeground=em["color"],
                relief=tk.FLAT,
                bd=0,
                padx=6,
                pady=4,
                cursor="hand2",
                command=lambda i=idx: self.enviar_emote(i),
            )
            btn_em.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0 if idx == 0 else 4, 0))
            btn_em.bind(
                "<Enter>",
                lambda _, b=btn_em, bg_h=em["bg"]: b.config(bg=bg_h) if b["state"] == tk.NORMAL else None,
            )
            btn_em.bind(
                "<Leave>",
                lambda _, b=btn_em: b.config(bg=BG_SUPERFICIE) if b["state"] == tk.NORMAL else None,
            )
            self.botones_emote.append(btn_em)

        btn_salir = tk.Button(
            self.root,
            text="Salir de la partida",
            font=("Segoe UI", 9),
            bg=BG_FONDO,
            fg=TEXTO_TENUE,
            activebackground=BG_FONDO,
            activeforeground=ACENTO_CORAL,
            relief=tk.FLAT,
            cursor="hand2",
            command=self.mostrar_menu
        )
        btn_salir.pack(side=tk.BOTTOM, pady=(6, 10))

        self.actualizar_marcador()

    # --- Mini chat discreto ---

    def _poner_placeholder_chat(self):
        if not self.chat_log:
            return
        self.chat_log.config(state=tk.NORMAL)
        self.chat_log.delete("1.0", tk.END)
        self.chat_log.insert(tk.END, "Chat rápido · Toca una palabra abajo para enviarla", "placeholder")
        self.chat_log.config(state=tk.DISABLED)
        self.chat_vacio = True

    def agregar_mensaje_chat(self, autor, idx, es_local=True):
        if not self.chat_log or not (0 <= idx < len(EMOTES)):
            return
        emote = EMOTES[idx]
        tag_autor = "autor_local" if es_local else "autor_rival"

        self.chat_log.config(state=tk.NORMAL)
        if self.chat_vacio:
            self.chat_log.delete("1.0", tk.END)
            self.chat_vacio = False
        else:
            self.chat_log.insert(tk.END, "\n")

        self.chat_log.insert(tk.END, f"{autor}: ", tag_autor)
        self.chat_log.insert(tk.END, emote["texto"], f"emote_{idx}")
        self.chat_log.see(tk.END)
        self.chat_log.config(state=tk.DISABLED)

    def enviar_emote(self, idx):
        if self.emote_en_cooldown or not (0 <= idx < len(EMOTES)):
            return

        self.emote_en_cooldown = True
        for b in self.botones_emote:
            b.config(state=tk.DISABLED, bg=BG_SECUNDARIO)

        self.agregar_mensaje_chat(self.nombre_local, idx, es_local=True)
        if self.modo in ("host", "cliente"):
            self._enviar_red({"tipo": "emote", "idx": idx})

        self.root.after(900, self._liberar_cooldown_emote)

    def _liberar_cooldown_emote(self):
        self.emote_en_cooldown = False
        for b in self.botones_emote:
            try:
                b.config(state=tk.NORMAL, bg=BG_SUPERFICIE)
            except tk.TclError:
                pass

    # --- lo visual---

    def dibujar_fichas(
        self,
        letras,
        color_borde=ACENTO_AZUL,
        color_relleno="#EBF1FC",
        idx_destacado=None
    ):
        if not self.canvas_fichas:
            return
        self.canvas_fichas.delete("all")
        total = len(letras)
        if total == 0:
            return

        ancho_disp = 498
        separacion = 7
        ancho_ficha = min(46, max(28, (ancho_disp - (total - 1) * separacion) // total))
        alto_ficha = 50
        inicio_x = (518 - (total * ancho_ficha + (total - 1) * separacion)) // 2

        for i, caracter in enumerate(letras):
            x1 = inicio_x + i * (ancho_ficha + separacion)
            y1 = 10
            x2 = x1 + ancho_ficha
            y2 = y1 + alto_ficha

            revelada = caracter != "_"
            if idx_destacado == i:
                fill = ESTADO_AVISO_BG
                outline = ESTADO_AVISO
                sombra = "#E6C78A"
                color_texto = ESTADO_AVISO
            elif revelada:
                fill = color_relleno
                outline = color_borde
                if color_relleno == ESTADO_OK_BG:
                    sombra = "#A3D6C3"
                    color_texto = ESTADO_OK
                elif color_relleno == ESTADO_ERROR_BG:
                    sombra = "#E2A8A8"
                    color_texto = ESTADO_ERROR
                else:
                    sombra = "#C4D4F2"
                    color_texto = ACENTO_AZUL
            else:
                fill = BG_PANEL
                outline = BORDE_SUAVE
                sombra = "#DCD5C7"
                color_texto = TEXTO_TENUE

            self.canvas_fichas.create_rectangle(x1, y1 + 3, x2, y2 + 3, fill=sombra, outline="")
            self.canvas_fichas.create_rectangle(x1, y1, x2, y2, fill=fill, outline=outline, width=1)

            simbolo = caracter if revelada else "·"
            fuente = ("Consolas", 18 if ancho_ficha >= 36 else 14, "bold")
            self.canvas_fichas.create_text(
                (x1 + x2) // 2,
                (y1 + y2) // 2,
                text=simbolo,
                font=fuente,
                fill=color_texto
            )

    def actualizar_marcador(self):
        self.lbl_nombre_local.config(text=self.nombre_local)
        self.lbl_pts_local.config(text=f"{self.puntos_local} pts")
        if self.modo != "solo":
            self.lbl_nombre_rival.config(text=self.nombre_rival)
            self.lbl_pts_rival.config(text=f"{self.puntos_rival} pts")

    def _actualizar_turno_tarjetas(self, es_mi_turno):
        if self.modo == "solo":
            return

        if es_mi_turno:
            self.card_local.config(bg=BG_SUPERFICIE, highlightbackground=ACENTO_CORAL, highlightthickness=2)
            for w in self.card_local.winfo_children():
                w.config(bg=BG_SUPERFICIE)
            self.lbl_nombre_local.config(fg=TEXTO_PRINCIPAL)
            self.lbl_pts_local.config(fg=ACENTO_CORAL)
            self.lbl_estado_local.config(text="Tu turno", fg=ACENTO_CORAL, font=("Segoe UI", 8, "bold"))

            self.card_rival.config(bg=BG_PANEL, highlightbackground=BORDE_SUAVE, highlightthickness=1)
            for w in self.card_rival.winfo_children():
                w.config(bg=BG_PANEL)
            self.lbl_nombre_rival.config(fg=TEXTO_SECUNDARIO)
            self.lbl_pts_rival.config(fg=TEXTO_SECUNDARIO)
            self.lbl_estado_rival.config(text="Esperando...", fg=TEXTO_TENUE, font=("Segoe UI", 8))
        else:
            self.card_rival.config(bg=BG_SUPERFICIE, highlightbackground=ACENTO_CORAL, highlightthickness=2)
            for w in self.card_rival.winfo_children():
                w.config(bg=BG_SUPERFICIE)
            self.lbl_nombre_rival.config(fg=TEXTO_PRINCIPAL)
            self.lbl_pts_rival.config(fg=ACENTO_CORAL)
            self.lbl_estado_rival.config(text="Jugando ahora", fg=ACENTO_CORAL, font=("Segoe UI", 8, "bold"))

            self.card_local.config(bg=BG_PANEL, highlightbackground=BORDE_SUAVE, highlightthickness=1)
            for w in self.card_local.winfo_children():
                w.config(bg=BG_PANEL)
            self.lbl_nombre_local.config(fg=TEXTO_SECUNDARIO)
            self.lbl_pts_local.config(fg=TEXTO_SECUNDARIO)
            self.lbl_estado_local.config(text="Esperando...", fg=TEXTO_TENUE, font=("Segoe UI", 8))

    def actualizar_estado_ronda(self, intentos, valor):
        restantes = max(0, intentos)
        color_activo = ESTADO_ERROR if restantes == 1 else ACENTO_AZUL
        for i, pip in enumerate(self.barras_intentos):
            pip.config(bg=color_activo if i < restantes else BORDE_SUAVE)

        if valor >= 75:
            fg, bg = ESTADO_OK, ESTADO_OK_BG
        elif valor >= 45:
            fg, bg = ESTADO_AVISO, ESTADO_AVISO_BG
        else:
            fg, bg = ESTADO_ERROR, ESTADO_ERROR_BG
        self.lbl_valor.config(text=f"Vale {valor} pts", fg=fg, bg=bg)

    def renderizar_pistas(self, lista_pistas):
        if not lista_pistas:
            self.lbl_pistas.config(
                text=f"Tiene {len(self.pista_actual)} letras. Si no sabes pide una pista abajo.",
                fg=TEXTO_TENUE
            )
        else:
            texto = "\n".join(f"{i + 1}. {p}" for i, p in enumerate(lista_pistas))
            self.lbl_pistas.config(text=texto, fg=TEXTO_PRINCIPAL)

    def actualizar_botones_ayuda(self, habilitado):
        if not habilitado:
            self.btn_pista_texto.config(state=tk.DISABLED, text=f"Pedir una pista (-{COSTO_PISTA_TEXTO} pts)")
            self.btn_pista_letra.config(state=tk.DISABLED, text=f"Mostrar una letra (-{COSTO_PISTA_LETRA} pts)")
            return

        restantes = 2 - len(self.pistas_usadas)
        if restantes > 0 and self.valor_palabra > COSTO_PISTA_TEXTO:
            num = len(self.pistas_usadas) + 1
            self.btn_pista_texto.config(state=tk.NORMAL, text=f"Pista {num} de 2 (-{COSTO_PISTA_TEXTO} pts)")
        else:
            self.btn_pista_texto.config(state=tk.DISABLED, text="Sin más pistas")

        ocultas = sum(1 for c in self.pista_actual if c == "_")
        if ocultas > 0 and self.valor_palabra > COSTO_PISTA_LETRA:
            self.btn_pista_letra.config(state=tk.NORMAL, text=f"Mostrar una letra (-{COSTO_PISTA_LETRA} pts)")
        else:
            self.btn_pista_letra.config(state=tk.DISABLED, text="Sin letras ocultas")

    # --- Temporizador ---

    def iniciar_timer(self, segundos=TIEMPO_RONDA):
        self._detener_timer()
        self.tiempo_total = segundos
        self.tiempo_restante = float(segundos)
        self.tick_timer()

    def tick_timer(self):
        proporcion = max(0.0, self.tiempo_restante / self.tiempo_total)
        if proporcion > 0.5:
            color = ACENTO_AZUL
        elif proporcion > 0.25:
            color = ESTADO_AVISO
        else:
            color = ESTADO_ERROR

        self.lbl_timer.config(text=f"{math.ceil(self.tiempo_restante)}s", fg=color)
        if self.canvas_barra:
            ancho = self.canvas_barra.winfo_width() or 558
            self.canvas_barra.coords(self.rect_barra, 0, 0, int(ancho * proporcion), 5)
            self.canvas_barra.itemconfig(self.rect_barra, fill=color)

        if self.tiempo_restante <= 0:
            self.manejar_tiempo_agotado()
            return

        self.tiempo_restante = max(0.0, self.tiempo_restante - 0.05)
        self.job_timer = self.root.after(50, self.tick_timer)

    def manejar_tiempo_agotado(self):
        palabra = self.logica.palabra_actual
        if self.modo == "solo":
            self.lbl_feedback.config(text=f"Se acabó el tiempo. Era: {palabra}", fg=ESTADO_ERROR)
            self.dibujar_fichas(list(palabra), color_borde=ESTADO_ERROR, color_relleno=ESTADO_ERROR_BG)
            self.logica.registrar_fin_ronda(0)
            self.root.after(1400, self.siguiente_palabra_solo)

        elif self.modo == "host":
            self._enviar_red({"tipo": "tiempo_fin", "palabra": palabra})
            self.lbl_feedback.config(text=f"Se acabó el tiempo. Era: {palabra}", fg=ESTADO_ERROR)
            self.dibujar_fichas(list(palabra), color_borde=ESTADO_ERROR, color_relleno=ESTADO_ERROR_BG)
            self.avanzar_turno_host(puntos_ganados=0)

    # --- Modo individual ---

    def siguiente_palabra_solo(self):
        if not self.logica.preparar_siguiente_ronda():
            titulo, subtitulo, detalle = self.logica.obtener_resumen_final(self.nombre_local)
            self.mostrar_pantalla_final(titulo, subtitulo, detalle)
            return

        info = self.logica.obtener_info_ronda()
        self.aplicar_estado_tablero(
            titulo_nivel=info["titulo_nivel"],
            progreso=info["progreso"],
            pista=info["pista"],
            pistas_usadas=info["pistas_usadas"],
            intentos=info["intentos"],
            valor=info["valor"],
            puede_jugar=True,
            tiempo=TIEMPO_RONDA,
        )

    # --- modo multijugador---

    def arrancar_partida_host(self):
        self.logica = LogicaJuego("multi")
        self.logica.iniciar_partida()
        self.puntos_local = 0
        self.puntos_rival = 0

        self.construir_tablero()
        self._enviar_red({"tipo": "hola", "nombre": self.nombre_local})
        self.iniciar_turno_host()

    def arrancar_partida_cliente(self):
        self.puntos_local = 0
        self.puntos_rival = 0
        self.construir_tablero()
        self._enviar_red({"tipo": "hola", "nombre": self.nombre_local})

    def iniciar_turno_host(self):
        if not self.logica.preparar_siguiente_ronda():
            titulo, subtitulo, detalle = self.logica.obtener_resumen_final(
                self.nombre_local, self.nombre_rival
            )
            self._enviar_red({"tipo": "fin", "titulo": titulo, "detalle": detalle})
            self.mostrar_pantalla_final(titulo, subtitulo, detalle)
            return

        info = self.logica.obtener_info_ronda()
        es_turno_host = info["turno_de"] == "host"

        self._enviar_red({
            "tipo": "estado",
            "titulo_nivel": info["titulo_nivel"],
            "progreso": info["progreso"],
            "turno_de": info["turno_de"],
            "pista": info["pista"],
            "pistas_usadas": info["pistas_usadas"],
            "intentos": info["intentos"],
            "valor": info["valor"],
            "puntos_host": info["puntos_host"],
            "puntos_cliente": info["puntos_cliente"],
            "tiempo": TIEMPO_RONDA,
        })

        self.aplicar_estado_tablero(
            titulo_nivel=info["titulo_nivel"],
            progreso=info["progreso"],
            pista=info["pista"],
            pistas_usadas=info["pistas_usadas"],
            intentos=info["intentos"],
            valor=info["valor"],
            puede_jugar=es_turno_host,
            tiempo=TIEMPO_RONDA,
        )

    def avanzar_turno_host(self, puntos_ganados):
        self._detener_timer()
        self.logica.registrar_fin_ronda(puntos_ganados)
        self.puntos_local = self.logica.puntos_host
        self.puntos_rival = self.logica.puntos_cliente
        self.actualizar_marcador()
        self.root.after(1400, self.iniciar_turno_host)

    def procesar_mensaje(self, msg):
        tipo = msg.get("tipo")

        if tipo == "hola":
            self.nombre_rival = msg.get("nombre", "Amigo")
            self.actualizar_marcador()

        elif tipo == "emote":
            idx = msg.get("idx", 0)
            if 0 <= idx < len(EMOTES):
                self.agregar_mensaje_chat(self.nombre_rival, idx, es_local=False)

        elif tipo == "estado":
            self.puntos_local = msg["puntos_cliente"]
            self.puntos_rival = msg["puntos_host"]
            self.actualizar_marcador()
            self.aplicar_estado_tablero(
                titulo_nivel=msg["titulo_nivel"],
                progreso=msg["progreso"],
                pista=msg["pista"],
                pistas_usadas=msg.get("pistas_usadas", []),
                intentos=msg["intentos"],
                valor=msg["valor"],
                puede_jugar=(msg["turno_de"] == "cliente"),
                tiempo=msg["tiempo"],
            )

        elif tipo == "jugada" and self.modo == "host":
            if self.logica.turno_de == "cliente":
                self.evaluar_intento_host(msg.get("intento", ""))

        elif tipo == "pedir_pista_texto" and self.modo == "host":
            if self.logica.turno_de == "cliente":
                self.procesar_pista_texto_host()

        elif tipo == "pedir_pista_letra" and self.modo == "host":
            if self.logica.turno_de == "cliente":
                self.procesar_pista_letra_host()

        elif tipo == "mostrar_pista_texto":
            self.pistas_usadas = msg["pistas_usadas"]
            self.valor_palabra = msg["valor"]
            self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
            self.renderizar_pistas(self.pistas_usadas)
            self.actualizar_botones_ayuda(self.entry_respuesta["state"] == tk.NORMAL)
            self.lbl_feedback.config(text=f"Pista desbloqueada (-{COSTO_PISTA_TEXTO} pts)", fg=ACENTO_AZUL)

        elif tipo == "actualizar_pista_letra":
            self.pista_actual = msg["pista"]
            self.valor_palabra = msg["valor"]
            self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
            self.dibujar_fichas(self.pista_actual, idx_destacado=msg.get("idx_revelado"))
            self.actualizar_botones_ayuda(self.entry_respuesta["state"] == tk.NORMAL)
            self.lbl_feedback.config(text=f"Letra revelada (-{COSTO_PISTA_LETRA} pts)", fg=ESTADO_AVISO)

        elif tipo == "error_intento":
            self.intentos = msg["intentos"]
            self.valor_palabra = msg["valor"]
            self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
            self.actualizar_botones_ayuda(self.entry_respuesta["state"] == tk.NORMAL)
            self.lbl_feedback.config(text=msg["texto"], fg=ESTADO_ERROR)
            self.dibujar_fichas(self.pista_actual, color_borde=ESTADO_ERROR, color_relleno=ESTADO_ERROR_BG)

        elif tipo == "acierto":
            self._detener_timer()
            self.puntos_local = msg["puntos_cliente"]
            self.puntos_rival = msg["puntos_host"]
            self.actualizar_marcador()
            self.lbl_feedback.config(text=msg["texto"], fg=ESTADO_OK)
            self.dibujar_fichas(list(msg["palabra"]), color_borde=ESTADO_OK, color_relleno=ESTADO_OK_BG)

        elif tipo == "tiempo_fin":
            self._detener_timer()
            palabra = msg.get("palabra", "")
            self.lbl_feedback.config(text=f"Turno terminado. Era: {palabra}", fg=ESTADO_ERROR)
            self.dibujar_fichas(list(palabra), color_borde=ESTADO_ERROR, color_relleno=ESTADO_ERROR_BG)

        elif tipo == "fin":
            self.mostrar_pantalla_final(msg.get("titulo", "Fin"), "Terminaron los 3 niveles", msg.get("detalle", ""))

    def aplicar_estado_tablero(
        self,
        titulo_nivel,
        progreso,
        pista,
        pistas_usadas,
        intentos,
        valor,
        puede_jugar,
        tiempo,
    ):
        self.pista_actual = list(pista)
        self.pistas_usadas = list(pistas_usadas)
        self.intentos = intentos
        self.valor_palabra = valor

        self.lbl_nivel.config(text=titulo_nivel)
        self.lbl_progreso.config(text=progreso)
        self.lbl_feedback.config(text="")
        self._actualizar_turno_tarjetas(puede_jugar)
        self.actualizar_estado_ronda(intentos, valor)
        self.dibujar_fichas(self.pista_actual)
        self.renderizar_pistas(self.pistas_usadas)

        self._alternar_input(self.box_respuesta, self.entry_respuesta, True)
        self.entry_respuesta.delete(0, tk.END)
        self._alternar_input(self.box_respuesta, self.entry_respuesta, puede_jugar)
        self.btn_comprobar.config(state=tk.NORMAL if puede_jugar else tk.DISABLED)
        self.actualizar_botones_ayuda(puede_jugar)

        if puede_jugar:
            self.entry_respuesta.focus_set()
        self.iniciar_timer(tiempo)

    # --- Sistema de pistass ---

    def solicitar_pista_texto(self):
        if self.modo == "solo":
            if self.logica.desbloquear_pista_texto():
                self.pistas_usadas = list(self.logica.pistas_usadas)
                self.valor_palabra = self.logica.valor_palabra
                self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
                self.renderizar_pistas(self.pistas_usadas)
                self.actualizar_botones_ayuda(True)
                self.lbl_feedback.config(text=f"Pista desbloqueada (-{COSTO_PISTA_TEXTO} pts)", fg=ACENTO_AZUL)
        elif self.modo == "host" and self.logica.turno_de == "host":
            self.procesar_pista_texto_host()
        elif self.modo == "cliente":
            self._enviar_red({"tipo": "pedir_pista_texto"})

    def procesar_pista_texto_host(self):
        if self.logica.desbloquear_pista_texto():
            self.pistas_usadas = list(self.logica.pistas_usadas)
            self.valor_palabra = self.logica.valor_palabra
            self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
            self.renderizar_pistas(self.pistas_usadas)
            self.actualizar_botones_ayuda(self.logica.turno_de == "host")
            self.lbl_feedback.config(text=f"Pista desbloqueada (-{COSTO_PISTA_TEXTO} pts)", fg=ACENTO_AZUL)
            self._enviar_red({
                "tipo": "mostrar_pista_texto",
                "pistas_usadas": self.pistas_usadas,
                "valor": self.valor_palabra,
            })

    def solicitar_pista_letra(self):
        if self.modo == "solo":
            idx = self.logica.revelar_letra()
            if idx is not None:
                self.pista_actual = list(self.logica.pista_actual)
                self.valor_palabra = self.logica.valor_palabra
                self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
                self.dibujar_fichas(self.pista_actual, idx_destacado=idx)
                self.actualizar_botones_ayuda(True)
                self.lbl_feedback.config(text=f"Letra revelada (-{COSTO_PISTA_LETRA} pts)", fg=ESTADO_AVISO)
        elif self.modo == "host" and self.logica.turno_de == "host":
            self.procesar_pista_letra_host()
        elif self.modo == "cliente":
            self._enviar_red({"tipo": "pedir_pista_letra"})

    def procesar_pista_letra_host(self):
        idx = self.logica.revelar_letra()
        if idx is not None:
            self.pista_actual = list(self.logica.pista_actual)
            self.valor_palabra = self.logica.valor_palabra
            self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
            self.dibujar_fichas(self.pista_actual, idx_destacado=idx)
            self.actualizar_botones_ayuda(self.logica.turno_de == "host")
            self.lbl_feedback.config(text=f"Letra revelada (-{COSTO_PISTA_LETRA} pts)", fg=ESTADO_AVISO)
            self._enviar_red({
                "tipo": "actualizar_pista_letra",
                "pista": self.pista_actual,
                "valor": self.valor_palabra,
                "idx_revelado": idx,
            })

    # --- esto evalua las jugadas ---

    def enviar_jugada(self):
        intento = normalizar_texto(self.entry_respuesta.get())
        if not intento:
            return
        self.entry_respuesta.delete(0, tk.END)

        if self.modo == "solo":
            res = self.logica.evaluar_intento(intento)
            estado = res["estado"]

            if estado == "acierto":
                self._detener_timer()
                self.logica.registrar_fin_ronda(res["ganados"])
                self.puntos_local = self.logica.puntos_host
                self.actualizar_marcador()
                self.lbl_feedback.config(text=f"¡Bien! +{res['ganados']} pts", fg=ESTADO_OK)
                self.dibujar_fichas(list(res["palabra"]), color_borde=ESTADO_OK, color_relleno=ESTADO_OK_BG)
                self.root.after(1400, self.siguiente_palabra_solo)

            elif estado == "sin_intentos":
                self._detener_timer()
                self.intentos = 0
                self.valor_palabra = self.logica.valor_palabra
                self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
                self.actualizar_botones_ayuda(False)
                self.lbl_feedback.config(
                    text=f"Te quedaste sin intentos. Era: {res['palabra']}",
                    fg=ESTADO_ERROR,
                )
                self.dibujar_fichas(list(res["palabra"]), color_borde=ESTADO_ERROR, color_relleno=ESTADO_ERROR_BG)
                self.logica.registrar_fin_ronda(0)
                self.root.after(1500, self.siguiente_palabra_solo)

            elif estado == "fallo":
                self.intentos = res["intentos"]
                self.valor_palabra = res["valor"]
                self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
                self.actualizar_botones_ayuda(True)
                self.lbl_feedback.config(
                    text=f"'{intento}' no era · Ahora vale {self.valor_palabra} pts",
                    fg=ESTADO_ERROR,
                )
                self.dibujar_fichas(self.pista_actual, color_borde=ESTADO_ERROR, color_relleno=ESTADO_ERROR_BG)

        elif self.modo == "host" and self.logica.turno_de == "host":
            self.evaluar_intento_host(intento)

        elif self.modo == "cliente":
            self._enviar_red({"tipo": "jugada", "intento": intento})

    def evaluar_intento_host(self, intento):
        res = self.logica.evaluar_intento(intento)
        estado = res["estado"]

        if estado == "acierto":
            ganados = res["ganados"]
            texto = f"¡'{res['intento']}' es correcta! +{ganados} pts"
            self.lbl_feedback.config(text=texto, fg=ESTADO_OK)
            self.dibujar_fichas(list(res["palabra"]), color_borde=ESTADO_OK, color_relleno=ESTADO_OK_BG)

            nuevo_host = self.logica.puntos_host + (ganados if self.logica.turno_de == "host" else 0)
            nuevo_cli = self.logica.puntos_cliente + (ganados if self.logica.turno_de == "cliente" else 0)

            self._enviar_red({
                "tipo": "acierto",
                "palabra": res["palabra"],
                "texto": texto,
                "puntos_host": nuevo_host,
                "puntos_cliente": nuevo_cli,
            })
            self.avanzar_turno_host(puntos_ganados=ganados)

        elif estado == "sin_intentos":
            self.intentos = 0
            self.valor_palabra = self.logica.valor_palabra
            self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
            self.actualizar_botones_ayuda(False)

            texto = f"Sin intentos. Era: {res['palabra']}"
            self.lbl_feedback.config(text=texto, fg=ESTADO_ERROR)
            self.dibujar_fichas(list(res["palabra"]), color_borde=ESTADO_ERROR, color_relleno=ESTADO_ERROR_BG)
            self._enviar_red({"tipo": "tiempo_fin", "palabra": res["palabra"]})
            self.avanzar_turno_host(puntos_ganados=0)

        elif estado == "fallo":
            self.intentos = res["intentos"]
            self.valor_palabra = res["valor"]
            self.actualizar_estado_ronda(self.intentos, self.valor_palabra)
            self.actualizar_botones_ayuda(self.logica.turno_de == "host")

            texto = f"'{res['intento']}' no era · Ahora vale {self.valor_palabra} pts"
            self.lbl_feedback.config(text=texto, fg=ESTADO_ERROR)
            self.dibujar_fichas(self.pista_actual, color_borde=ESTADO_ERROR, color_relleno=ESTADO_ERROR_BG)
            self._enviar_red({
                "tipo": "error_intento",
                "intentos": self.intentos,
                "valor": self.valor_palabra,
                "texto": texto,
            })

    # --- pantalla finals ---

    def mostrar_pantalla_final(self, titulo, subtitulo, detalle):
        self._limpiar_vista()

        tarjeta = tk.Frame(
            self.root,
            bg=BG_SUPERFICIE,
            highlightbackground=BORDE_SUAVE,
            highlightthickness=1,
            padx=40,
            pady=36
        )
        tarjeta.place(relx=0.5, rely=0.5, anchor="center", width=435)

        franja = tk.Frame(tarjeta, bg=BG_SUPERFICIE)
        franja.pack(pady=(0, 14))
        for color in (ACENTO_CORAL, ESTADO_AVISO, ACENTO_AZUL):
            tk.Frame(franja, bg=color, width=16, height=4).pack(side=tk.LEFT, padx=2)

        tk.Label(
            tarjeta,
            text=titulo,
            font=("Segoe UI", 19, "bold"),
            bg=BG_SUPERFICIE,
            fg=TEXTO_PRINCIPAL
        ).pack()

        tk.Label(
            tarjeta,
            text=subtitulo,
            font=("Segoe UI", 10),
            bg=BG_SUPERFICIE,
            fg=TEXTO_SECUNDARIO
        ).pack(pady=(4, 20))

        resumen = tk.Frame(
            tarjeta,
            bg=BG_PANEL,
            highlightbackground=BORDE_SUAVE,
            highlightthickness=1,
            padx=18,
            pady=14
        )
        resumen.pack(fill=tk.X, pady=(0, 24))

        tk.Label(
            resumen,
            text=detalle,
            font=("Segoe UI", 12, "bold"),
            bg=BG_PANEL,
            fg=ACENTO_AZUL
        ).pack()

        self._crear_boton(
            tarjeta,
            "Jugar otra vez",
            self.mostrar_menu,
            variante="primario",
            font=("Segoe UI", 10, "bold"),
            padx=22,
            pady=11
        ).pack(fill=tk.X)


if __name__ == "__main__":
    ventana = tk.Tk()
    app = JuegoPalabras(ventana)
    ventana.mainloop()

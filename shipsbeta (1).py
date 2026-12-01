import json
import os
import random
import socket
import threading
import tkinter as tk
from tkinter import messagebox, simpledialog

N = 5
LARGOS = [2, 4]
PUERTO_DEFECTO = 5000

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RUTA_TEXTURA_AGUA = os.path.join(BASE_DIR, "textura_agua.png")
RUTA_TEXTURA_EXPLOSION = os.path.join(BASE_DIR, "textura_explosion.png")
TAM_CASILLA_PX = 54

C_VACIO = "#d6eaf8"
C_BARCO = "#34495e"
C_TOCADO = "#e74c3c"
C_HUNDIDO = "#7f8c8d"
C_AGUA = "#5dade2"
C_OCULTO = "#bdc3c7"

PODERES_NOMBRES = {
    "otro_ataque": "Doble tiro",
    "cruz_fuego": "Mega explosión",
    "disparo_aleatorio": "Tiro certero",
}

PODERES_COLORES = {
    "otro_ataque": "#f4d03f",       # Amarillo -> Doble tiro
    "cruz_fuego": "#8e44ad",        # Morado -> Mega explosión
    "disparo_aleatorio": "#eb984e", # Naranja -> Tiro certero
}

PODERES_TEXTO_COLOR = {
    "otro_ataque": "#1c2833",
    "cruz_fuego": "#ffffff",
    "disparo_aleatorio": "#1c2833",
}

PODERES_ICONOS = {
    "otro_ataque": "⚡⚡",
    "cruz_fuego": "✚",
    "disparo_aleatorio": "🎯",
}

# Colores distintivos por jugador (J1 y J2)
ESTILO_JUGADOR = {
    1: {
        "nombre": "Jugador 1",
        "color_texto": "#1b4f72",
        "barco": "#1f618d",
        "vacio": "#d6eaf8",
    },
    2: {
        "nombre": "Jugador 2",
        "color_texto": "#78281f",
        "barco": "#922b21",
        "vacio": "#fadbd8",
    },
}


class BatallaNaval:
    def __init__(self, root):
        self.root = root
        root.title("Ships Madness - Batalla Naval")
        root.resizable(False, False)

        self.modo = None          # "local", "servidor" o "cliente"
        self.sock = None          # Socket activo (cliente o conexión aceptada)
        self.server_sock = None   # Socket de escucha del servidor
        self.conexion_activa = False
        self.after_transicion = None

        self.img_agua = self._cargar_textura(RUTA_TEXTURA_AGUA, TAM_CASILLA_PX)
        self.img_explosion = self._cargar_textura(RUTA_TEXTURA_EXPLOSION, TAM_CASILLA_PX)

        # ---------------- PANTALLA DE INICIO ("SHIPS MADNESS") ----------------
        self.pantalla_inicio = tk.Frame(root, padx=40, pady=35, bg="#eaf2f8")
        self.pantalla_inicio.pack(fill="both", expand=True)

        tk.Label(
            self.pantalla_inicio,
            text="SHIPS MADNESS",
            font=("Arial", 32, "bold"),
            fg="#154360",
            bg="#eaf2f8",
        ).pack(pady=(5, 6))

        tk.Label(
            self.pantalla_inicio,
            text="Batalla Naval 5x5 con Poderes",
            font=("Arial", 12, "italic"),
            fg="#2e4053",
            bg="#eaf2f8",
        ).pack(pady=(0, 24))

        tk.Button(
            self.pantalla_inicio,
            text="Modo Local",
            font=("Arial", 12, "bold"),
            width=28,
            pady=8,
            bg="#1f618d",
            fg="white",
            activebackground="#154360",
            activeforeground="white",
            cursor="hand2",
            command=lambda: self._elegir_modo_inicio("local"),
        ).pack(pady=6)

        tk.Button(
            self.pantalla_inicio,
            text="Multijugador - Servidor",
            font=("Arial", 12, "bold"),
            width=28,
            pady=8,
            bg="#2874a6",
            fg="white",
            activebackground="#1b4f72",
            activeforeground="white",
            cursor="hand2",
            command=lambda: self._elegir_modo_inicio("servidor"),
        ).pack(pady=6)

        tk.Button(
            self.pantalla_inicio,
            text="Multijugador - Cliente",
            font=("Arial", 12, "bold"),
            width=28,
            pady=8,
            bg="#922b21",
            fg="white",
            activebackground="#78281f",
            activeforeground="white",
            cursor="hand2",
            command=lambda: self._elegir_modo_inicio("cliente"),
        ).pack(pady=(6, 10))

        # ---------------- PANTALLA PRINCIPAL DEL JUEGO ----------------
        self.pantalla_juego = tk.Frame(root, padx=14, pady=12, bg="#f8fafc")

        self.titulo = tk.Label(
            self.pantalla_juego,
            text="SHIPS MADNESS",
            font=("Arial", 19, "bold"),
            fg="#154360",
            bg="#f8fafc",
        )
        self.titulo.pack(pady=(2, 0))

        self.subtitulo_red = tk.Label(
            self.pantalla_juego,
            text="Modo: Sin seleccionar",
            font=("Arial", 10, "italic"),
            bg="#f8fafc",
        )
        self.subtitulo_red.pack()

        # Indicador de IPv4 (esquina superior derecha), solo visible en modo red
        self.lbl_ip = tk.Label(
            self.pantalla_juego,
            text="",
            font=("Consolas", 9, "bold"),
            fg="#154360",
            bg="#eaf2f8",
            justify="right",
            padx=6,
            pady=2,
            relief="groove",
        )

        self.info = tk.Label(
            self.pantalla_juego,
            text="",
            font=("Arial", 11, "bold"),
            wraplength=580,
            height=3,
            bg="#f8fafc",
        )
        self.info.pack(pady=6)

        cuerpo_frame = tk.Frame(self.pantalla_juego, bg="#f8fafc")
        cuerpo_frame.pack(padx=6)

        # Panel izquierdo: tabla de poderes con iconos, nombres legibles y acceso directo
        self.panel_poderes = tk.LabelFrame(
            cuerpo_frame,
            text="Tabla de Poderes",
            font=("Arial", 11, "bold"),
            fg="#1b2631",
            bg="#ffffff",
            padx=10,
            pady=10,
            relief="ridge",
            bd=2,
        )
        self.panel_poderes.grid(row=0, column=0, padx=(0, 14), sticky="n")

        self.botones_poder_izq = {}
        orden_poderes = ["otro_ataque", "cruz_fuego", "disparo_aleatorio"]
        for idx, clave in enumerate(orden_poderes):
            color_bg = PODERES_COLORES[clave]
            fg_btn = PODERES_TEXTO_COLOR[clave]
            icono = PODERES_ICONOS[clave]
            nombre = PODERES_NOMBRES[clave]
            btn_p = tk.Button(
                self.panel_poderes,
                text=f"{icono}  {nombre}\nCantidad: 0",
                font=("Arial", 10, "bold"),
                width=21,
                height=2,
                bg=color_bg,
                fg=fg_btn,
                disabledforeground=fg_btn,
                activebackground=color_bg,
                activeforeground=fg_btn,
                relief="raised",
                bd=2,
                cursor="hand2",
                state="disabled",
                command=lambda p=clave: self.activar_poder_directo(p),
            )
            btn_p.grid(row=idx, column=0, pady=5)
            self.botones_poder_izq[clave] = btn_p

        # Cuadro derecho: tablero 5x5
        self.grid_frame = tk.Frame(cuerpo_frame, bg="#f8fafc")
        self.grid_frame.grid(row=0, column=1)

        for c in range(N):
            tk.Label(
                self.grid_frame,
                text=str(c + 1),
                font=("Arial", 10, "bold"),
                bg="#f8fafc",
            ).grid(row=0, column=c + 1)

        self.botones = []
        for f in range(N):
            tk.Label(
                self.grid_frame,
                text=str(f + 1),
                font=("Arial", 10, "bold"),
                bg="#f8fafc",
            ).grid(row=f + 1, column=0, padx=4)
            fila = []
            for c in range(N):
                b = tk.Button(
                    self.grid_frame,
                    width=5,
                    height=2,
                    bg=C_OCULTO,
                    font=("Arial", 12, "bold"),
                    command=lambda f=f, c=c: self.clic(f, c),
                )
                b.grid(row=f + 1, column=c + 1, padx=1, pady=1)
                fila.append(b)
            self.botones.append(fila)

        controles = tk.Frame(self.pantalla_juego, bg="#f8fafc")
        controles.pack(pady=(12, 4))

        self.btn_orient = tk.Button(
            controles,
            text="Orientación: Horizontal",
            font=("Arial", 10, "bold"),
            bg="#2e86c1",
            fg="white",
            activebackground="#21618c",
            activeforeground="white",
            disabledforeground="#d6eaf8",
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            command=self.cambiar_orient,
        )
        self.btn_orient.grid(row=0, column=0, padx=8)

        self.btn_reiniciar = tk.Button(
            controles,
            text="Jugar de nuevo",
            font=("Arial", 10, "bold"),
            bg="#27ae60",
            fg="white",
            activebackground="#1e8449",
            activeforeground="white",
            disabledforeground="#d5f5e3",
            relief="flat",
            padx=14,
            pady=7,
            cursor="hand2",
            state="disabled",
            command=self.volver_a_elegir_modo,
        )
        self.btn_reiniciar.grid(row=0, column=1, padx=8)

        self.root.protocol("WM_DELETE_WINDOW", self.cerrar_app)
        self.menu_modo()

    @staticmethod
    def obtener_ip_local():
        """IPv4 de la red local (la que usa la computadora para salir a la red)."""
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect(("10.255.255.255", 1))  # No envía datos; solo elige la interfaz
            return s.getsockname()[0]
        except Exception:
            try:
                return socket.gethostbyname(socket.gethostname())
            except Exception:
                return "127.0.0.1"
        finally:
            s.close()

    def _mostrar_ip(self, linea1, linea2=""):
        texto = linea1 if not linea2 else f"{linea1}\n{linea2}"
        self.lbl_ip.config(text=texto)
        self.lbl_ip.place(relx=1.0, x=-6, y=4, anchor="ne")
        self.lbl_ip.lift()

    def _ocultar_ip(self):
        self.lbl_ip.place_forget()

    def _mostrar_pantalla_juego(self):
        self.pantalla_inicio.pack_forget()
        self.pantalla_juego.pack(fill="both", expand=True)

    def _mostrar_pantalla_inicio(self):
        self.pantalla_juego.pack_forget()
        self.pantalla_inicio.pack(fill="both", expand=True)

    def _elegir_modo_inicio(self, opcion):
        self._ocultar_ip()
        self._mostrar_pantalla_juego()
        if opcion == "local":
            self.iniciar_local()
        elif opcion == "servidor":
            self.iniciar_servidor()
        elif opcion == "cliente":
            self.iniciar_cliente()

    def volver_a_elegir_modo(self):
        self.menu_modo()

    def _cargar_textura(self, ruta, tam_px):
        if not os.path.exists(ruta):
            return None
        try:
            from PIL import Image, ImageTk  # type: ignore

            img = Image.open(ruta).convert("RGBA").resize((tam_px, tam_px), Image.Resampling.LANCZOS)
            return ImageTk.PhotoImage(img)
        except Exception:
            try:
                img = tk.PhotoImage(file=ruta)
                w, h = img.width(), img.height()
                if w > tam_px and h > tam_px:
                    sx = max(1, round(w / tam_px))
                    sy = max(1, round(h / tam_px))
                    img = img.subsample(sx, sy)
                return img
            except Exception:
                return None

    def cancelar_transicion_pendiente(self):
        if self.after_transicion is not None:
            try:
                self.root.after_cancel(self.after_transicion)
            except Exception:
                pass
            self.after_transicion = None

    def jugador_local_actual(self):
        """En red: Servidor es Jugador 1 y Cliente es Jugador 2."""
        if self.modo == "servidor":
            return 1
        if self.modo == "cliente":
            return 2
        return getattr(self, "jug", None)

    def aplicar_tema_jugador(self, jugador):
        if jugador in ESTILO_JUGADOR:
            estilo = ESTILO_JUGADOR[jugador]
            self.info.config(fg=estilo["color_texto"])
            self.subtitulo_red.config(fg=estilo["color_texto"])
        else:
            self.info.config(fg="black")
            self.subtitulo_red.config(fg="black")

    def generar_casillas_poder(self, barcos):
        """Asigna aleatoriamente 3 casillas de agua (sin barcos) con los 3 poderes."""
        ocupadas_barcos = self.celdas_ocupadas_lista(barcos)
        aguas_disponibles = [
            (f, c)
            for f in range(N)
            for c in range(N)
            if (f, c) not in ocupadas_barcos
        ]
        cantidad = min(3, len(aguas_disponibles))
        elegidas = random.sample(aguas_disponibles, cantidad)
        tipos = ["otro_ataque", "cruz_fuego", "disparo_aleatorio"]
        random.shuffle(tipos)
        return {elegidas[i]: tipos[i] for i in range(cantidad)}

    def pintar_celda_descubierta(self, f, c, ocupadas, hundidas, poderes_descubiertos):
        if (f, c) in poderes_descubiertos:
            poder = poderes_descubiertos[(f, c)]
            color_poder = PODERES_COLORES.get(poder, C_AGUA)
            fg_poder = PODERES_TEXTO_COLOR.get(poder, "white")
            self.botones[f][c].config(bg=color_poder, text="★", fg=fg_poder)
        elif (f, c) in hundidas:
            self.botones[f][c].config(bg=C_HUNDIDO, text="X", fg="white")
        elif (f, c) in ocupadas:
            self.botones[f][c].config(bg=C_TOCADO, text="X", fg="white")
        else:
            self.botones[f][c].config(bg=C_AGUA, text="•", fg="white")

    def _refrescar_panel_izquierdo(self, inventario, habilitado):
        for clave, btn in self.botones_poder_izq.items():
            cant = inventario.get(clave, 0) if inventario else 0
            icono = PODERES_ICONOS[clave]
            nombre = PODERES_NOMBRES[clave]
            btn.config(
                text=f"{icono}  {nombre}\nCantidad: {cant}",
                state="normal" if (habilitado and cant > 0) else "disabled",
            )

    def actualizar_hud_poderes_local(self):
        if self.modo != "local" or not hasattr(self, "jug"):
            self._refrescar_panel_izquierdo(None, False)
            return
        inv = self.poderes_jug[self.jug]
        puede_usar = (
            getattr(self, "activo", False)
            and self.btn_orient["state"] == "disabled"
            and sum(inv.values()) > 0
        )
        self._refrescar_panel_izquierdo(inv, puede_usar)

    def actualizar_hud_poderes_red(self):
        if self.modo not in ("servidor", "cliente") or not hasattr(self, "mis_poderes"):
            self._refrescar_panel_izquierdo(None, False)
            return
        puede_usar = (
            getattr(self, "activo", False)
            and self.btn_orient["state"] == "disabled"
            and sum(self.mis_poderes.values()) > 0
        )
        self._refrescar_panel_izquierdo(self.mis_poderes, puede_usar)

    # ---------------- SELECCIÓN DE MODO ----------------

    def menu_modo(self):
        self.cancelar_transicion_pendiente()
        self.cerrar_sockets()
        self.activo = False
        self.modo = None
        self.poder_armado = None
        self.aplicar_tema_jugador(None)
        self.subtitulo_red.config(text="Modo: Sin seleccionar")
        self.btn_orient.config(state="disabled")
        self.btn_reiniciar.config(state="disabled")
        self._refrescar_panel_izquierdo(None, False)
        self.limpiar_tablero(C_OCULTO)
        self._ocultar_ip()
        self._mostrar_pantalla_inicio()

    def limpiar_tablero(self, color=C_OCULTO):
        for f in range(N):
            for c in range(N):
                self.botones[f][c].config(bg=color, text="", fg="black")

    # ---------------- UTILIDADES DE JUEGO ----------------

    def celdas_ocupadas_lista(self, barcos):
        ocupadas = set()
        for barco in barcos:
            for celda in barco:
                ocupadas.add(tuple(celda))
        return ocupadas

    def celdas_hundidas_lista(self, barcos, disparos):
        hundidas = set()
        for barco in barcos:
            celdas_barco = [tuple(celda) for celda in barco]
            if all(celda in disparos for celda in celdas_barco):
                for celda in celdas_barco:
                    hundidas.add(celda)
        return hundidas

    def casillas_barco_sin_disparar(self, barcos, disparos):
        """Devuelve casillas ocupadas por barcos enemigos que aún no han recibido disparo."""
        ocupadas = self.celdas_ocupadas_lista(barcos)
        return [celda for celda in ocupadas if celda not in disparos]

    def validar_y_construir_barco(self, f, c, largo, barcos_actuales):
        celdas = []
        for k in range(largo):
            ff = f if self.orient == "H" else f + k
            cc = c + k if self.orient == "H" else c
            if ff < 0 or ff >= N or cc < 0 or cc >= N:
                return None, "El barco se sale del tablero. Prueba otra casilla u orientación."
            celdas.append((ff, cc))

        ocupadas = self.celdas_ocupadas_lista(barcos_actuales)
        for celda in celdas:
            if celda in ocupadas:
                return None, "Se cruza con tu otro barco. Prueba otra posición."

        return celdas, None

    def barcos_restantes_lista(self, barcos, disparos):
        restantes = 0
        for barco in barcos:
            if not all(tuple(celda) in disparos for celda in barco):
                restantes += 1
        return restantes

    def evaluar_disparo(self, f, c, barcos_objetivo, disparos_objetivo, mapa_poderes_objetivo=None, poderes_descubiertos=None):
        """
        Evalúa un disparo sobre (f, c).
        Retorna (resultado, mensaje, celdas_hundidas, poder_obtenido).
        """
        if (f, c) in disparos_objetivo:
            return "repetido", "¡Ya dispararon ahí!", [], None

        disparos_objetivo.add((f, c))
        poder_obtenido = None
        if mapa_poderes_objetivo and (f, c) in mapa_poderes_objetivo:
            poder_obtenido = mapa_poderes_objetivo.pop((f, c))
            if poderes_descubiertos is not None:
                poderes_descubiertos[(f, c)] = poder_obtenido

        for barco in barcos_objetivo:
            celdas_barco = [tuple(celda) for celda in barco]
            if (f, c) in celdas_barco:
                hundido = all(celda in disparos_objetivo for celda in celdas_barco)
                if hundido:
                    return "hundido", f"¡TOCADO Y HUNDIDO! (barco de {len(celdas_barco)} casillas)", celdas_barco, poder_obtenido
                return "tocado", "¡TOCADO!", [], poder_obtenido

        return "agua", "¡Agua!", [], poder_obtenido

    def celdas_cruz(self, f, c):
        """Devuelve la casilla central y hasta 4 casillas adyacentes en cruz."""
        candidatas = [(f, c), (f - 1, c), (f + 1, c), (f, c - 1), (f, c + 1)]
        return [(ff, cc) for ff, cc in candidatas if 0 <= ff < N and 0 <= cc < N]

    def cambiar_orient(self):
        if self.orient == "H":
            self.orient = "V"
            self.btn_orient.config(text="Orientación: Vertical")
        else:
            self.orient = "H"
            self.btn_orient.config(text="Orientación: Horizontal")

    # ---------------- USO DE PODERES ----------------

    def activar_poder_directo(self, tipo_poder):
        if not getattr(self, "activo", False) or self.btn_orient["state"] != "disabled":
            return
        if self.modo == "local":
            inv = self.poderes_jug[self.jug]
            if inv.get(tipo_poder, 0) <= 0:
                return
            self._aplicar_poder(tipo_poder, inv, es_local=True)
        elif self.modo in ("servidor", "cliente"):
            inv = self.mis_poderes
            if inv.get(tipo_poder, 0) <= 0:
                return
            self._aplicar_poder(tipo_poder, inv, es_local=False)

    def _aplicar_poder(self, tipo_poder, inv, es_local):
        if tipo_poder == "disparo_aleatorio":
            self._usar_disparo_aleatorio(inv, es_local)
        elif tipo_poder == "cruz_fuego":
            inv["cruz_fuego"] -= 1
            self.poder_armado = "cruz_fuego"
            if es_local:
                self.actualizar_hud_poderes_local()
            else:
                self.actualizar_hud_poderes_red()
            self.info.config(text="¡Mega explosión lista! Haz clic en una casilla para atacar en cruz.")
        elif tipo_poder == "otro_ataque":
            inv["otro_ataque"] -= 1
            self.ataques_extra = getattr(self, "ataques_extra", 0) + 1
            if es_local:
                self.actualizar_hud_poderes_local()
            else:
                self.actualizar_hud_poderes_red()
            self.info.config(text="¡Doble tiro activado! Tendrás un disparo adicional en este turno.")

    def _usar_disparo_aleatorio(self, inv, es_local):
        if es_local:
            objetivos_posibles = self.casillas_barco_sin_disparar(
                self.barcos[self.enemigo], self.disparos[self.enemigo]
            )
            if not objetivos_posibles:
                self.info.config(text="No quedan casillas de barcos rivales intactas para Tiro certero.")
                return
            inv["disparo_aleatorio"] -= 1
            tf, tc = random.choice(objetivos_posibles)
            self.disparar_local(tf, tc)
        else:
            if self.modo == "servidor":
                objetivos_posibles = self.casillas_barco_sin_disparar(
                    self.barcos_cliente, self.disparos_al_cliente
                )
                if not objetivos_posibles:
                    self.info.config(text="No quedan casillas de barcos rivales intactas para Tiro certero.")
                    return
                inv["disparo_aleatorio"] -= 1
                tf, tc = random.choice(objetivos_posibles)
                self.disparar_red(tf, tc)
            else:
                inv["disparo_aleatorio"] -= 1
                quedan_extras = self.ataques_extra > 0
                if quedan_extras:
                    self.ataques_extra -= 1
                self.activo = False
                self._refrescar_panel_izquierdo(self.mis_poderes, False)
                self.enviar_json({"tipo": "poder_disparo_aleatorio", "extra": quedan_extras})
                self.info.config(text="Activaste 'Tiro certero'. Esperando resultado...")

    # ---------------- MODO LOCAL ----------------

    def iniciar_local(self):
        self.cancelar_transicion_pendiente()
        self.modo = "local"
        self.poder_armado = None
        self.ataques_extra = 0
        self.subtitulo_red.config(text="Modo: Local")
        self.barcos = {1: [], 2: []}
        self.disparos = {1: set(), 2: set()}
        self.casillas_poder = {1: {}, 2: {}}
        self.poderes_descubiertos = {1: {}, 2: {}}
        self.poderes_jug = {
            1: {"disparo_aleatorio": 0, "cruz_fuego": 0, "otro_ataque": 0},
            2: {"disparo_aleatorio": 0, "cruz_fuego": 0, "otro_ataque": 0},
        }
        self.orient = "H"
        self.btn_orient.config(text="Orientación: Horizontal")
        self.btn_reiniciar.config(state="disabled")
        self._refrescar_panel_izquierdo(self.poderes_jug[1], False)
        self.empezar_colocacion_local(1)

    def empezar_colocacion_local(self, p):
        self.jug = p
        self.aplicar_tema_jugador(p)
        self.indice = 0
        self.activo = True
        self.btn_orient.config(state="normal")
        self._refrescar_panel_izquierdo(self.poderes_jug[p], False)
        self.dibujar_propio_local(p)
        otro_jug = 3 - p
        self.info.config(
            text=f"Jugador {p}: coloca el barco de {LARGOS[0]} casillas.\n(El Jugador {otro_jug} no debe mirar)"
        )

    def dibujar_propio_local(self, p):
        estilo = ESTILO_JUGADOR[p]
        ocupadas = self.celdas_ocupadas_lista(self.barcos[p])
        hundidas = self.celdas_hundidas_lista(self.barcos[p], self.disparos[p])
        descubiertos = self.poderes_descubiertos.get(p, {})
        for f in range(N):
            for c in range(N):
                if (f, c) in self.disparos[p]:
                    self.pintar_celda_descubierta(f, c, ocupadas, hundidas, descubiertos)
                elif (f, c) in ocupadas:
                    self.botones[f][c].config(bg=estilo["barco"], text="", fg="black")
                else:
                    self.botones[f][c].config(bg=estilo["vacio"], text="", fg="black")

    def colocar_local(self, f, c):
        celdas, error = self.validar_y_construir_barco(f, c, LARGOS[self.indice], self.barcos[self.jug])
        if error:
            self.info.config(text=error)
            return

        self.barcos[self.jug].append(celdas)
        self.indice += 1
        self.dibujar_propio_local(self.jug)

        if self.indice < len(LARGOS):
            self.info.config(text=f"Jugador {self.jug}: ahora el barco de {LARGOS[self.indice]} casillas.")
        else:
            self.casillas_poder[self.jug] = self.generar_casillas_poder(self.barcos[self.jug])
            self.activo = False
            self.btn_orient.config(state="disabled")
            if self.jug == 1:
                self.info.config(text="¡Barcos del Jugador 1 listos! Pasando automáticamente al Jugador 2...")
                self.after_transicion = self.root.after(700, lambda: self.empezar_colocacion_local(2))
            else:
                self.info.config(text="¡Barcos del Jugador 2 listos! Iniciando turno del Jugador 1...")
                self.after_transicion = self.root.after(700, lambda: self.empezar_turno_local(1))

    def empezar_turno_local(self, p):
        self.jug = p
        self.enemigo = 3 - p
        self.poder_armado = None
        self.ataques_extra = 0
        self.aplicar_tema_jugador(p)
        self.activo = True
        self.dibujar_enemigo_local(self.enemigo, atacante=p)
        self.actualizar_hud_poderes_local()
        self.info.config(
            text=f"Turno del Jugador {p}: haz clic para disparar.\n"
                 f"Barcos enemigos restantes: {self.barcos_restantes_lista(self.barcos[self.enemigo], self.disparos[self.enemigo])}"
        )

    def dibujar_enemigo_local(self, enemigo, atacante=None):
        vacio_base = ESTILO_JUGADOR[atacante]["vacio"] if atacante in ESTILO_JUGADOR else C_VACIO
        ocupadas = self.celdas_ocupadas_lista(self.barcos[enemigo])
        hundidas = self.celdas_hundidas_lista(self.barcos[enemigo], self.disparos[enemigo])
        descubiertos = self.poderes_descubiertos.get(enemigo, {})
        for f in range(N):
            for c in range(N):
                if (f, c) in self.disparos[enemigo]:
                    self.pintar_celda_descubierta(f, c, ocupadas, hundidas, descubiertos)
                else:
                    self.botones[f][c].config(bg=vacio_base, text="", fg="black")

    def disparar_local(self, f, c):
        usar_cruz = (self.poder_armado == "cruz_fuego")
        self.poder_armado = None

        if not usar_cruz and (f, c) in self.disparos[self.enemigo]:
            self.info.config(text="Ya disparaste ahí. Elige otra casilla.")
            self.actualizar_hud_poderes_local()
            return

        objetivos = self.celdas_cruz(f, c) if usar_cruz else [(f, c)]
        mensajes_cruz = []
        poderes_ganados_atacante = []

        for tf, tc in objetivos:
            if (tf, tc) in self.disparos[self.enemigo]:
                continue
            res, msg, _, pod = self.evaluar_disparo(
                tf,
                tc,
                self.barcos[self.enemigo],
                self.disparos[self.enemigo],
                self.casillas_poder[self.enemigo],
                self.poderes_descubiertos[self.enemigo],
            )
            mensajes_cruz.append(f"({tf+1},{tc+1}): {msg}")
            if pod:
                self.poderes_jug[self.jug][pod] += 1
                poderes_ganados_atacante.append(PODERES_NOMBRES[pod])

        self.dibujar_enemigo_local(self.enemigo, atacante=self.jug)

        if self.barcos_restantes_lista(self.barcos[self.enemigo], self.disparos[self.enemigo]) == 0:
            self.activo = False
            self._refrescar_panel_izquierdo(self.poderes_jug[self.jug], False)
            self.info.config(text=f"¡EL JUGADOR {self.jug} GANA LA PARTIDA! Hundió todos los barcos rivales.")
            self.btn_reiniciar.config(state="normal")
            return

        extra_txt = ""
        if poderes_ganados_atacante:
            extra_txt += f" | ¡Jugador {self.jug} obtuvo: {', '.join(poderes_ganados_atacante)}!"

        if self.ataques_extra > 0:
            self.ataques_extra -= 1
            self.activo = True
            self.actualizar_hud_poderes_local()
            resumen = " / ".join(mensajes_cruz) if usar_cruz else mensajes_cruz[0]
            self.info.config(text=f"{resumen}{extra_txt}\n¡Te queda {self.ataques_extra + 1} disparo(s) más en este turno!")
            return

        self.activo = False
        self._refrescar_panel_izquierdo(self.poderes_jug[self.jug], False)
        resumen = " / ".join(mensajes_cruz) if usar_cruz else mensajes_cruz[0]
        siguiente = self.enemigo
        self.info.config(text=f"{resumen}{extra_txt}\nCambiando al turno del Jugador {siguiente}...")
        self.after_transicion = self.root.after(1100, lambda: self.empezar_turno_local(siguiente))

    # ---------------- RED TCP (SERVIDOR Y CLIENTE) ----------------

    def enviar_json(self, payload):
        if not self.sock:
            return
        data = (json.dumps(payload) + "\n").encode("utf-8")
        self.sock.sendall(data)

    def bucle_recepcion(self):
        buffer = ""
        try:
            while self.conexion_activa and self.sock:
                chunk = self.sock.recv(4096)
                if not chunk:
                    break
                buffer += chunk.decode("utf-8")
                while "\n" in buffer:
                    linea, buffer = buffer.split("\n", 1)
                    if linea.strip():
                        msg = json.loads(linea)
                        self.root.after(0, self.procesar_mensaje_red, msg)
        except Exception:
            pass
        finally:
            if self.conexion_activa:
                self.conexion_activa = False
                self.root.after(0, self.manejar_desconexion)

    def manejar_desconexion(self):
        self.activo = False
        self._refrescar_panel_izquierdo(None, False)
        self.btn_reiniciar.config(state="normal")
        self.subtitulo_red.config(text=f"Modo: {self.modo.capitalize()} (Desconectado)")
        self.info.config(text="Se perdió la conexión con el otro jugador.")
        self.lbl_ip.config(text=self.lbl_ip.cget("text") + "\n(Desconectado)")
        messagebox.showwarning("Conexión cerrada", "La conexión de red se interrumpió.")

    def cerrar_sockets(self):
        self.conexion_activa = False
        for s in (self.sock, self.server_sock):
            if s:
                try:
                    s.close()
                except Exception:
                    pass
        self.sock = None
        self.server_sock = None

    def cerrar_app(self):
        self.cancelar_transicion_pendiente()
        self.cerrar_sockets()
        self.root.destroy()

    # ---------------- SERVIDOR (JUGADOR 1) ----------------

    def iniciar_servidor(self):
        self.modo = "servidor"
        self.poder_armado = None
        self.ataques_extra = 0
        self.aplicar_tema_jugador(1)
        self.mis_barcos = []
        self.mis_poderes = {"disparo_aleatorio": 0, "cruz_fuego": 0, "otro_ataque": 0}
        self.mis_casillas_poder = {}
        self.mis_poderes_descubiertos = {}
        self.poderes_descubiertos_cliente = {}
        self.poderes_cliente = {"disparo_aleatorio": 0, "cruz_fuego": 0, "otro_ataque": 0}
        self.disparos_sobre_mi = set()
        self.disparos_al_cliente = set()
        self.estado_enemigo = {}
        self.cliente_listo = False
        self.mi_colocacion_lista = False
        self.orient = "H"
        self.btn_orient.config(text="Orientación: Horizontal")
        self.btn_reiniciar.config(state="disabled")
        self._refrescar_panel_izquierdo(self.mis_poderes, False)
        self.limpiar_tablero(C_OCULTO)

        puerto = simpledialog.askinteger("Servidor TCP", "Puerto de escucha:", initialvalue=PUERTO_DEFECTO, parent=self.root)
        if not puerto:
            self.menu_modo()
            return

        try:
            self.server_sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.server_sock.bind(("0.0.0.0", puerto))
            self.server_sock.listen(1)
            self.conexion_activa = True
            self.subtitulo_red.config(text=f"Modo: Servidor - Jugador 1 (Puerto {puerto})")
            self._mostrar_ip(f"Tu IPv4: {self.obtener_ip_local()}:{puerto}", "Cliente: esperando...")
            self.info.config(text="Esperando que el Cliente - Jugador 2 se conecte...")
            threading.Thread(target=self.esperar_cliente, daemon=True).start()
        except Exception as e:
            messagebox.showerror("Error de red", f"No se pudo iniciar el servidor:\n{e}")
            self.menu_modo()

    def esperar_cliente(self):
        try:
            conn, addr = self.server_sock.accept()
            self.sock = conn
            try:
                mi_ip, mi_puerto = conn.getsockname()[:2]
            except Exception:
                mi_ip, mi_puerto = self.obtener_ip_local(), ""
            self.root.after(0, self._mostrar_ip, f"Tu IPv4: {mi_ip}:{mi_puerto}", f"Cliente: {addr[0]}")
            self.root.after(0, self.preparar_colocacion_red, f"Cliente conectado desde {addr[0]}.")
            self.bucle_recepcion()
        except Exception:
            if self.conexion_activa:
                self.root.after(0, self.manejar_desconexion)

    # ---------------- CLIENTE (JUGADOR 2) ----------------

    def iniciar_cliente(self):
        self.modo = "cliente"
        self.poder_armado = None
        self.ataques_extra = 0
        self.aplicar_tema_jugador(2)
        self.mis_barcos = []
        self.mis_poderes = {"disparo_aleatorio": 0, "cruz_fuego": 0, "otro_ataque": 0}
        self.mis_casillas_poder = {}
        self.mis_poderes_descubiertos = {}
        self.poderes_descubiertos_servidor = {}
        self.disparos_sobre_mi = set()
        self.estado_enemigo = {}
        self.orient = "H"
        self.btn_orient.config(text="Orientación: Horizontal")
        self.btn_reiniciar.config(state="disabled")
        self._refrescar_panel_izquierdo(self.mis_poderes, False)
        self.limpiar_tablero(C_OCULTO)

        ip = simpledialog.askstring("Cliente TCP", "IP del Servidor (ej. 127.0.0.1 o IP LAN):", initialvalue="127.0.0.1", parent=self.root)
        if not ip:
            self.menu_modo()
            return
        puerto = simpledialog.askinteger("Cliente TCP", "Puerto del Servidor:", initialvalue=PUERTO_DEFECTO, parent=self.root)
        if not puerto:
            self.menu_modo()
            return

        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(5)
            self.sock.connect((ip.strip(), puerto))
            self.sock.settimeout(None)
            self.conexion_activa = True
            self.subtitulo_red.config(text=f"Modo: Cliente - Jugador 2 ({ip.strip()}:{puerto})")
            self._mostrar_ip(f"Tu IPv4: {self.sock.getsockname()[0]}", f"Servidor: {ip.strip()}:{puerto}")
            threading.Thread(target=self.bucle_recepcion, daemon=True).start()
            self.preparar_colocacion_red("Conectado al servidor.")
        except Exception as e:
            messagebox.showerror("Error de conexión", f"No se pudo conectar al servidor:\n{e}")
            self.menu_modo()

    # ---------------- LÓGICA COMPARTIDA DE RED ----------------

    def preparar_colocacion_red(self, aviso):
        jug = self.jugador_local_actual()
        self.aplicar_tema_jugador(jug)
        self.indice = 0
        self.activo = True
        self.btn_orient.config(state="normal")
        self._refrescar_panel_izquierdo(self.mis_poderes, False)
        self.dibujar_propio_red()
        self.info.config(
            text=f"{aviso} Coloca tu barco de {LARGOS[0]} casillas."
        )

    def dibujar_propio_red(self):
        jug = self.jugador_local_actual()
        estilo = ESTILO_JUGADOR.get(jug, {"barco": C_BARCO, "vacio": C_VACIO})
        ocupadas = self.celdas_ocupadas_lista(self.mis_barcos)
        hundidas = self.celdas_hundidas_lista(self.mis_barcos, self.disparos_sobre_mi)
        descubiertos = getattr(self, "mis_poderes_descubiertos", {})
        for f in range(N):
            for c in range(N):
                if (f, c) in self.disparos_sobre_mi:
                    self.pintar_celda_descubierta(f, c, ocupadas, hundidas, descubiertos)
                elif (f, c) in ocupadas:
                    self.botones[f][c].config(bg=estilo["barco"], text="", fg="black")
                else:
                    self.botones[f][c].config(bg=estilo["vacio"], text="", fg="black")

    def dibujar_ataque_red(self):
        jug = self.jugador_local_actual()
        vacio_base = ESTILO_JUGADOR[jug]["vacio"] if jug in ESTILO_JUGADOR else C_VACIO
        descubiertos = (
            getattr(self, "poderes_descubiertos_cliente", {})
            if self.modo == "servidor"
            else getattr(self, "poderes_descubiertos_servidor", {})
        )
        for f in range(N):
            for c in range(N):
                if (f, c) in descubiertos:
                    poder = descubiertos[(f, c)]
                    color_poder = PODERES_COLORES.get(poder, C_AGUA)
                    fg_poder = PODERES_TEXTO_COLOR.get(poder, "white")
                    self.botones[f][c].config(bg=color_poder, text="★", fg=fg_poder)
                    continue
                estado = self.estado_enemigo.get((f, c))
                if estado == "hundido":
                    self.botones[f][c].config(bg=C_HUNDIDO, text="X", fg="white")
                elif estado == "tocado":
                    self.botones[f][c].config(bg=C_TOCADO, text="X", fg="white")
                elif estado == "agua":
                    self.botones[f][c].config(bg=C_AGUA, text="•", fg="white")
                else:
                    self.botones[f][c].config(bg=vacio_base, text="", fg="black")

    def colocar_red(self, f, c):
        celdas, error = self.validar_y_construir_barco(f, c, LARGOS[self.indice], self.mis_barcos)
        if error:
            self.info.config(text=error)
            return

        self.mis_barcos.append(celdas)
        self.indice += 1
        self.dibujar_propio_red()

        if self.indice < len(LARGOS):
            self.info.config(text=f"Ahora coloca tu barco de {LARGOS[self.indice]} casillas.")
        else:
            self.mis_casillas_poder = self.generar_casillas_poder(self.mis_barcos)
            self.activo = False
            self.btn_orient.config(state="disabled")
            if self.modo == "servidor":
                self.mi_colocacion_lista = True
                self.enviar_json({"tipo": "barcos_listos", "barcos": self.mis_barcos})
                self.verificar_inicio_servidor()
            else:
                self.enviar_json({"tipo": "barcos_listos", "barcos": self.mis_barcos})
                self.info.config(text="Barcos colocados. Esperando que el Servidor inicie la partida...")

    def verificar_inicio_servidor(self):
        if self.mi_colocacion_lista and self.cliente_listo:
            self._ocultar_ip()
            self.activo = True
            self.ataques_extra = 0
            self.dibujar_ataque_red()
            self.actualizar_hud_poderes_red()
            self.enviar_json({"tipo": "esperar_turno", "mensaje": "El Servidor (Jugador 1) tiene el primer turno."})
            self.info.config(text="¡Ambos listos! Es tu turno: haz clic para disparar.")
        else:
            self.info.config(text="Tus barcos están listos. Esperando al Cliente...")

    def disparar_red(self, f, c):
        usar_cruz = (self.poder_armado == "cruz_fuego")
        self.poder_armado = None

        if not usar_cruz and (f, c) in self.estado_enemigo:
            self.info.config(text="Ya disparaste ahí. Elige otra casilla.")
            self.actualizar_hud_poderes_red()
            return

        objetivos = self.celdas_cruz(f, c) if usar_cruz else [(f, c)]
        quedan_extras = self.ataques_extra > 0
        if quedan_extras:
            self.ataques_extra -= 1

        self.activo = False
        self._refrescar_panel_izquierdo(self.mis_poderes, False)

        if self.modo == "cliente":
            self.enviar_json({"tipo": "disparo", "objetivos": objetivos, "extra": quedan_extras})
            self.info.config(text="Disparo enviado. Esperando respuesta del Servidor...")
        elif self.modo == "servidor":
            self.resolver_disparo_servidor(objetivos, origen="servidor", mantuvo_extra=quedan_extras)

    def resolver_disparo_servidor(self, objetivos, origen, mantuvo_extra=False):
        if origen == "servidor":
            detalles = []
            poderes_ganados_servidor = []
            for tf, tc in objetivos:
                if (tf, tc) in self.disparos_al_cliente:
                    continue
                resultado, mensaje, celdas_hundidas, pod = self.evaluar_disparo(
                    tf,
                    tc,
                    self.barcos_cliente,
                    self.disparos_al_cliente,
                    self.casillas_poder_cliente,
                    self.poderes_descubiertos_cliente,
                )
                self.estado_enemigo[(tf, tc)] = resultado
                if resultado == "hundido":
                    for hf, hc in celdas_hundidas:
                        self.estado_enemigo[(hf, hc)] = "hundido"
                if pod:
                    self.mis_poderes[pod] += 1
                    poderes_ganados_servidor.append(pod)
                detalles.append({
                    "f": tf,
                    "c": tc,
                    "resultado": resultado,
                    "celdas_hundidas": celdas_hundidas,
                    "mensaje": mensaje,
                    "poder": pod,
                })

            self.dibujar_ataque_red()
            self.actualizar_hud_poderes_red()
            gano_servidor = self.barcos_restantes_lista(self.barcos_cliente, self.disparos_al_cliente) == 0

            self.enviar_json({
                "tipo": "resultado_mi_disparo",
                "detalles": detalles,
                "poderes_rivales_ganados": [PODERES_NOMBRES[p] for p in poderes_ganados_servidor],
                "gano_servidor": gano_servidor,
                "mantuvo_extra": mantuvo_extra,
            })

            if gano_servidor:
                self.activo = False
                self._refrescar_panel_izquierdo(self.mis_poderes, False)
                self.btn_reiniciar.config(state="normal")
                self.info.config(text="¡GANASTE LA PARTIDA! Hundiste toda la flota del Cliente.")
            elif mantuvo_extra:
                self.activo = True
                self.actualizar_hud_poderes_red()
                pod_txt = (
                    f" | ¡Obtuviste: {', '.join(PODERES_NOMBRES[p] for p in poderes_ganados_servidor)}!"
                    if poderes_ganados_servidor else ""
                )
                self.info.config(text=f"¡Doble tiro usado!{pod_txt} Haz clic para tu siguiente disparo.")
            else:
                self.activo = False
                self.actualizar_hud_poderes_red()
                resumen = " / ".join(f"({d['f']+1},{d['c']+1}): {d['mensaje']}" for d in detalles) or "Sin casillas nuevas."
                pod_txt = (
                    f" | ¡Obtuviste: {', '.join(PODERES_NOMBRES[p] for p in poderes_ganados_servidor)}!"
                    if poderes_ganados_servidor else ""
                )
                self.info.config(text=f"{resumen}{pod_txt} Turno del Cliente...")
        else:
            detalles = []
            poderes_ganados_cliente = []
            for tf, tc in objetivos:
                if (tf, tc) in self.disparos_sobre_mi:
                    continue
                resultado, mensaje, celdas_hundidas, pod = self.evaluar_disparo(
                    tf,
                    tc,
                    self.mis_barcos,
                    self.disparos_sobre_mi,
                    self.mis_casillas_poder,
                    self.mis_poderes_descubiertos,
                )
                if pod:
                    self.poderes_cliente[pod] += 1
                    poderes_ganados_cliente.append(pod)
                detalles.append({
                    "f": tf,
                    "c": tc,
                    "resultado": resultado,
                    "celdas_hundidas": celdas_hundidas,
                    "mensaje": mensaje,
                    "poder": pod,
                })

            self.dibujar_propio_red()
            gano_cliente = self.barcos_restantes_lista(self.mis_barcos, self.disparos_sobre_mi) == 0

            self.enviar_json({
                "tipo": "resultado_disparo_cliente",
                "detalles": detalles,
                "poderes_ganados": poderes_ganados_cliente,
                "gano_cliente": gano_cliente,
                "mantuvo_extra": mantuvo_extra,
            })

            if gano_cliente:
                self.activo = False
                self._refrescar_panel_izquierdo(self.mis_poderes, False)
                self.btn_reiniciar.config(state="normal")
                self.info.config(text="¡EL CLIENTE GANÓ LA PARTIDA! Hundió toda tu flota.")
            elif mantuvo_extra:
                self.activo = False
                self.actualizar_hud_poderes_red()
                pod_txt = (
                    f" | El Cliente obtuvo: {', '.join(PODERES_NOMBRES[p] for p in poderes_ganados_cliente)}."
                    if poderes_ganados_cliente else ""
                )
                self.info.config(text=f"El Cliente usó un doble tiro...{pod_txt}")
            else:
                self.activo = True
                self.ataques_extra = 0
                self.dibujar_ataque_red()
                self.actualizar_hud_poderes_red()
                resumen = " / ".join(f"({d['f']+1},{d['c']+1}): {d['mensaje']}" for d in detalles) or "Sin casillas nuevas."
                pod_txt = (
                    f" | ¡El Cliente obtuvo: {', '.join(PODERES_NOMBRES[p] for p in poderes_ganados_cliente)}!"
                    if poderes_ganados_cliente else ""
                )
                self.info.config(text=f"El Cliente atacó -> {resumen}{pod_txt}\n¡Tu turno!")

    def procesar_mensaje_red(self, msg):
        tipo = msg.get("tipo")

        if self.modo == "servidor":
            if tipo == "barcos_listos":
                self.barcos_cliente = [[tuple(celda) for celda in barco] for barco in msg["barcos"]]
                self.casillas_poder_cliente = self.generar_casillas_poder(self.barcos_cliente)
                self.cliente_listo = True
                self.verificar_inicio_servidor()
            elif tipo == "poder_disparo_aleatorio":
                # Disparo del CLIENTE: apunta a los barcos del servidor (mis_barcos)
                extra_cliente = msg.get("extra", False)
                objetivos_posibles = self.casillas_barco_sin_disparar(
                    self.mis_barcos, self.disparos_sobre_mi
                )
                if not objetivos_posibles:
                    self.enviar_json({
                        "tipo": "sin_objetivo_aleatorio",
                        "mantuvo_extra": extra_cliente,
                    })
                    return
                tf, tc = random.choice(objetivos_posibles)
                self.resolver_disparo_servidor([(tf, tc)], origen="cliente", mantuvo_extra=extra_cliente)
            elif tipo == "disparo":
                self.resolver_disparo_servidor(
                    [(tuple(x)) for x in msg["objetivos"]],
                    origen="cliente",
                    mantuvo_extra=msg.get("extra", False),
                )

        elif self.modo == "cliente":
            if tipo == "sin_objetivo_aleatorio":
                self.mis_poderes["disparo_aleatorio"] += 1
                if msg.get("mantuvo_extra"):
                    self.ataques_extra += 1  # se devuelve también el doble tiro consumido
                self.activo = True
                self.actualizar_hud_poderes_red()
                self.info.config(text="No había casillas de barco rivales intactas. Poder devuelto; sigue tu turno.")
            elif tipo == "esperar_turno":
                self._ocultar_ip()
                self.activo = False
                self.ataques_extra = 0
                self.dibujar_propio_red()
                self.actualizar_hud_poderes_red()
                self.info.config(text=msg.get("mensaje", "Turno del rival..."))
            elif tipo == "resultado_disparo_cliente":
                # Resultado de MI disparo (cliente) sobre el tablero del servidor
                detalles = msg.get("detalles", [])
                for d in detalles:
                    f, c = d["f"], d["c"]
                    self.estado_enemigo[(f, c)] = d["resultado"]
                    if d.get("poder"):
                        self.poderes_descubiertos_servidor[(f, c)] = d["poder"]
                    if d["resultado"] == "hundido":
                        for hf, hc in d.get("celdas_hundidas", []):
                            self.estado_enemigo[(hf, hc)] = "hundido"
                ganados = msg.get("poderes_ganados", [])
                for p in ganados:
                    self.mis_poderes[p] += 1
                self.dibujar_ataque_red()
                self.actualizar_hud_poderes_red()
                pod_txt = f" | ¡Obtuviste: {', '.join(PODERES_NOMBRES[p] for p in ganados)}!" if ganados else ""
                if msg.get("gano_cliente"):
                    self.activo = False
                    self._refrescar_panel_izquierdo(self.mis_poderes, False)
                    self.btn_reiniciar.config(state="normal")
                    self.info.config(text="¡GANASTE LA PARTIDA! Hundiste toda la flota del Servidor.")
                elif msg.get("mantuvo_extra"):
                    self.activo = True
                    self.actualizar_hud_poderes_red()
                    self.info.config(text=f"¡Doble tiro usado!{pod_txt} Haz clic para tu siguiente disparo.")
                else:
                    self.activo = False
                    self.actualizar_hud_poderes_red()
                    resumen = " / ".join(f"({d['f']+1},{d['c']+1}): {d['mensaje']}" for d in detalles) or "Sin casillas nuevas."
                    self.info.config(text=f"{resumen}{pod_txt}\nTurno del Servidor...")
            elif tipo == "resultado_mi_disparo":
                # Disparo del SERVIDOR sobre MI tablero (cliente)
                detalles = msg.get("detalles", [])
                for d in detalles:
                    f, c = d["f"], d["c"]
                    self.disparos_sobre_mi.add((f, c))
                    if d.get("poder"):
                        self.mis_poderes_descubiertos[(f, c)] = d["poder"]
                poderes_rivales = msg.get("poderes_rivales_ganados", [])
                self.dibujar_propio_red()
                if msg.get("gano_servidor"):
                    self.activo = False
                    self._refrescar_panel_izquierdo(self.mis_poderes, False)
                    self.btn_reiniciar.config(state="normal")
                    self.info.config(text="¡PERDISTE! El Servidor hundió toda tu flota.")
                elif msg.get("mantuvo_extra"):
                    self.activo = False
                    self.actualizar_hud_poderes_red()
                    self.info.config(text="El Servidor usó un doble tiro...")
                else:
                    self.activo = True
                    self.ataques_extra = 0
                    self.dibujar_ataque_red()
                    self.actualizar_hud_poderes_red()
                    resumen = " / ".join(f"({d['f']+1},{d['c']+1}): {d['mensaje']}" for d in detalles) or "Sin casillas nuevas."
                    pods_txt = (
                        f" | ¡El Servidor obtuvo: {', '.join(poderes_rivales)}!"
                        if poderes_rivales else ""
                    )
                    self.info.config(text=f"El Servidor atacó -> {resumen}{pods_txt}\n¡Tu turno de disparar!")

    # ---------------- MANEJO DE CLICS ----------------

    def clic(self, f, c):
        if not self.activo or self.modo is None:
            return

        if self.modo == "local":
            if self.btn_orient["state"] == "normal":
                self.colocar_local(f, c)
            else:
                self.disparar_local(f, c)
        else:
            if self.btn_orient["state"] == "normal":
                self.colocar_red(f, c)
            else:
                self.disparar_red(f, c)


if __name__ == "__main__":
    root = tk.Tk()
    BatallaNaval(root)
    root.mainloop()
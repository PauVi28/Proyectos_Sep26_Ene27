#!/usr/bin/env python3
"""Blackjack 21 por red - Eduardo Tituaña, Gabriel Díaz, Stalyn Ojeda.

Archivo único: reglas del juego, protocolo de red, modo consola e interfaz
gráfica (Tkinter). No depende de ningún otro archivo del proyecto.

Uso:
  python juego.py                                  (menú interactivo)
  python juego.py gui-servidor [puerto]
  python juego.py gui-cliente  [ip-servidor] [puerto]
  python juego.py servidor     [puerto]                (consola)
  python juego.py cliente      [ip-servidor] [puerto]  (consola)
  python juego.py local                                (consola, 2 jugadores en un equipo)
"""
import json
import queue
import random
import socket
import sys
import threading

try:
    import tkinter as tk
    from tkinter import messagebox
except ImportError:  # Sin Tkinter siguen funcionando los modos de consola.
    tk = None
    messagebox = None

# Evita que un terminal con codificación limitada rompa al imprimir ♠ ♥ ♦ ♣.
for _flujo in (sys.stdout, sys.stderr):
    try:
        _flujo.reconfigure(errors='replace')
    except (AttributeError, ValueError, OSError):
        pass

# ======================================================================
# Constantes
# ======================================================================
PUERTO = 5000
HOST_POR_DEFECTO = '192.168.50.10'
TIMEOUT_CONEXION = 10        # segundos para conectar y recibir el saludo inicial
TIMEOUT_JUGADA = 120         # segundos de espera por una jugada (consola)
TIMEOUT_JUGADA_GUI = 180     # segundos de espera por una decisión (interfaz gráfica)
MAX_INVALIDAS = 3
PALOS = '♠♥♦♣'
VALORES = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
NOMBRES = {'J1': 'Jugador 1', 'J2': 'Jugador 2', 'CASA': 'la Casa'}
EMOJIS = ('😀', '😂', '😎', '😮', '👏', '🔥', '❤️', '😢')


# ======================================================================
# Reglas del juego
# ======================================================================
def nuevo_mazo():
    mazo = [v + p for p in PALOS for v in VALORES]
    random.shuffle(mazo)
    return mazo


def puntaje(mano):
    """Suma la mano; los ases valen 11 o 1. Las cartas ocultas ('??') no cuentan."""
    total = ases = 0
    for carta in mano:
        if carta == '??':
            continue
        valor = carta[:-1]
        if valor == 'A':
            total += 11
            ases += 1
        elif valor in ('J', 'Q', 'K'):
            total += 10
        else:
            total += int(valor)
    while total > 21 and ases:
        total -= 10
        ases -= 1
    return total


def resolver(p1, p2, pc):
    """Devuelve 'J1', 'J2', 'CASA' o 'EMPATE' según los puntajes finales."""
    candidatos = {k: v for k, v in {'J1': p1, 'J2': p2, 'CASA': pc}.items() if v <= 21}
    if not candidatos:
        return 'EMPATE'
    mejor = max(candidatos.values())
    ganadores = [k for k, v in candidatos.items() if v == mejor]
    return ganadores[0] if len(ganadores) == 1 else 'EMPATE'


# ======================================================================
# Red: protocolo JSON delimitado por saltos de línea
# ======================================================================
class Conexion:
    def __init__(self, sock):
        self.sock = sock
        self.sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
        self.buf = b''

    def enviar(self, obj):
        try:
            self.sock.sendall((json.dumps(obj, ensure_ascii=False) + '\n').encode('utf-8'))
        except OSError as e:
            raise ConnectionError('Se perdió la conexión.') from e

    def recibir(self, timeout=None):
        self.sock.settimeout(timeout)
        while b'\n' not in self.buf:
            try:
                datos = self.sock.recv(4096)
            except socket.timeout as e:
                raise TimeoutError('Tiempo de espera agotado.') from e
            except OSError as e:
                raise ConnectionError('Se perdió la conexión.') from e
            if not datos:
                raise ConnectionError('La otra parte cerró la conexión.')
            self.buf += datos
            if len(self.buf) > 1048576:
                raise ValueError('Mensaje demasiado grande')
        linea, self.buf = self.buf.split(b'\n', 1)
        try:
            msg = json.loads(linea.decode('utf-8'))
        except (UnicodeError, ValueError) as e:
            raise ValueError('JSON inválido') from e
        if not isinstance(msg, dict):
            raise ValueError('JSON inválido')
        return msg

    def cerrar(self):
        try:
            self.sock.close()
        except OSError:
            pass


def ip_local():
    """IP de este equipo en la red local (no envía tráfico). Si falla, la IP por defecto."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(('10.255.255.255', 1))
            return s.getsockname()[0]
    except OSError:
        return HOST_POR_DEFECTO


# ======================================================================
# Modo consola
# ======================================================================
def mostrar_mano(mano, p, casa_visible):
    print(f'Casa: {casa_visible} ?? | Tu mano: {" ".join(mano)} [{p}]')


def mostrar_resultado(res):
    print('Casa:', ' '.join(res['casa']), res['puntajes'])
    print('Ganador:', NOMBRES.get(res['ganador'], 'Empate'))


def leer_jugada(max_intentos=None):
    for _ in range(max_intentos or 999999):
        r = input('[H] Pedir / [S] Plantarse: ').strip().upper()
        if r in ('H', 'HIT'):
            return 'HIT'
        if r in ('S', 'STAND'):
            return 'STAND'
        print('Entrada inválida')
    return 'STAND'


def pedir_si_no(msg):
    while True:
        r = input(msg).strip().lower()
        if r in ('s', 'si', 'sí'):
            return True
        if r in ('n', 'no'):
            return False


class Local:
    """Jugador que juega en la consola de este mismo equipo."""
    remoto = False

    def __init__(self, nombre):
        self.nombre = nombre

    def mostrar(self, mano, casa_visible, tu_turno):
        print('\n' + self.nombre)
        mostrar_mano(mano, puntaje(mano), casa_visible)

    def pedir_jugada(self, mano, casa_visible):
        self.mostrar(mano, casa_visible, True)
        return leer_jugada(MAX_INVALIDAS)

    def quiere_otra(self):
        return pedir_si_no(self.nombre + ': ¿Otra ronda? [s/n]: ')


class Remoto:
    """Jugador que juega desde otro equipo a través de la red (consola)."""
    remoto = True

    def __init__(self, conn):
        self.nombre = 'Jugador 2'
        self.conn = conn

    def mostrar(self, mano, casa_visible, tu_turno):
        self.conn.enviar({'tipo': 'ESTADO', 'estado': 'TURNO_J2' if tu_turno else 'ESPERA',
                          'mano': list(mano), 'puntaje': puntaje(mano), 'casa_visible': casa_visible})

    def pedir_jugada(self, mano, casa_visible):
        self.mostrar(mano, casa_visible, True)
        for intento in range(MAX_INVALIDAS):
            try:
                msg = self.conn.recibir(TIMEOUT_JUGADA)
                if msg.get('tipo') == 'JUGADA' and msg.get('accion') in ('HIT', 'STAND'):
                    return msg['accion']
            except ValueError:
                pass
            self.conn.enviar({'tipo': 'ERROR', 'motivo': 'JUGADA_INVALIDA',
                              'reintentar': intento < MAX_INVALIDAS - 1})
        return 'STAND'

    def fin_ronda(self, res):
        self.conn.enviar(dict(res, tipo='FIN_RONDA'))

    def quiere_otra(self):
        try:
            msg = self.conn.recibir(TIMEOUT_JUGADA)
            return msg.get('tipo') == 'CONTROL' and msg.get('accion') == 'OTRA_RONDA'
        except (TimeoutError, ConnectionError, ValueError):
            return False

    def cerrar(self):
        self.conn.cerrar()


def turno(j, mano, casa, mazo):
    try:
        while puntaje(mano) < 21:
            if j.pedir_jugada(mano, casa[0]) == 'STAND':
                return 'ok'
            mano.append(mazo.pop())
        j.mostrar(mano, casa[0], False)
    except (TimeoutError, ConnectionError):
        return 'abandono'
    return 'bust' if puntaje(mano) > 21 else 'ok'


def jugar_ronda(j1, j2):
    mazo = nuevo_mazo()
    m1 = [mazo.pop(), mazo.pop()]
    m2 = [mazo.pop(), mazo.pop()]
    casa = [mazo.pop(), mazo.pop()]
    try:
        if j2.remoto:
            j2.mostrar(m2, casa[0], False)
    except ConnectionError:
        return False
    if turno(j1, m1, casa, mazo) == 'abandono':
        return False
    if turno(j2, m2, casa, mazo) == 'abandono':
        return False
    if puntaje(m1) <= 21 or puntaje(m2) <= 21:
        while puntaje(casa) < 17:
            casa.append(mazo.pop())
    res = {'ganador': resolver(puntaje(m1), puntaje(m2), puntaje(casa)), 'motivo': '', 'casa': casa,
           'j1_mano': m1, 'j2_mano': m2,
           'puntajes': {'J1': puntaje(m1), 'J2': puntaje(m2), 'CASA': puntaje(casa)}}
    mostrar_resultado(res)
    if j2.remoto:
        try:
            j2.fin_ronda(res)
        except ConnectionError:
            return False
    return True


def jugar(j1, j2):
    while jugar_ronda(j1, j2):
        if not (j1.quiere_otra() and j2.quiere_otra()):
            break


def modo_servidor(puerto=PUERTO):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as srv:
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.bind(('0.0.0.0', puerto))
        srv.listen(1)
        print(f'Servidor esperando en {ip_local()}:{puerto}...')
        sock, addr = srv.accept()
    print('Cliente conectado:', addr)
    j2 = Remoto(Conexion(sock))
    try:
        j2.conn.enviar({'tipo': 'CONEXION_OK'})
        jugar(Local('Jugador 1'), j2)
    finally:
        j2.cerrar()


def modo_cliente(host=HOST_POR_DEFECTO, puerto=PUERTO):
    conn = Conexion(socket.create_connection((host, puerto), timeout=TIMEOUT_CONEXION))
    try:
        if conn.recibir(TIMEOUT_CONEXION).get('tipo') != 'CONEXION_OK':
            raise ConnectionError('Respuesta inesperada del servidor.')
        while True:
            msg = conn.recibir()
            tipo = msg.get('tipo')
            if tipo == 'ESTADO':
                if 'mano' not in msg:
                    raise ConnectionError('El servidor es de la versión gráfica; usa "gui-cliente".')
                mostrar_mano(msg['mano'], msg['puntaje'], msg['casa_visible'])
                if msg.get('estado') == 'TURNO_J2':
                    conn.enviar({'tipo': 'JUGADA', 'accion': leer_jugada()})
            elif tipo == 'ERROR':
                if msg.get('reintentar'):
                    conn.enviar({'tipo': 'JUGADA', 'accion': leer_jugada()})
            elif tipo == 'FIN_RONDA':
                mostrar_resultado(msg)
                otra = pedir_si_no('¿Otra ronda? [s/n]: ')
                conn.enviar({'tipo': 'CONTROL', 'accion': 'OTRA_RONDA' if otra else 'SALIR'})
                if not otra:
                    break
    finally:
        conn.cerrar()


# ======================================================================
# Interfaz gráfica (Tkinter)
# ======================================================================
FONDO = '#14452f'
MESA = '#1b5e3f'


def dibujar_carta(parent, carta, ancho=54, alto=76):
    cv = tk.Canvas(parent, width=ancho, height=alto, bg=MESA, highlightthickness=0)
    if carta == '??':
        cv.create_rectangle(2, 2, ancho - 2, alto - 2, fill='#1d3557', outline='white', width=2)
        cv.create_text(ancho // 2, alto // 2, text='??', fill='white', font=('Arial', 12, 'bold'))
    else:
        valor, palo = carta[:-1], carta[-1]
        color = '#c1121f' if palo in '♥♦' else '#111827'
        cv.create_rectangle(2, 2, ancho - 2, alto - 2, fill='white', outline='#d8dee9', width=2)
        cv.create_text(11, 13, text=valor, fill=color, font=('Arial', 9, 'bold'))
        cv.create_text(11, 25, text=palo, fill=color, font=('Arial', 9, 'bold'))
        cv.create_text(ancho // 2, alto // 2 + 3, text=palo, fill=color, font=('Arial', 18, 'bold'))
        cv.create_text(ancho - 11, alto - 13, text=valor, fill=color, font=('Arial', 9, 'bold'))
    return cv


class VentanaBlackjack:
    """Ventana de un jugador. Los hilos de red hablan con ella solo mediante colas."""

    def __init__(self, root, jugador):
        self.root = root
        self.jugador = jugador
        self.cerrando = False
        self.eventos = queue.Queue()           # hilo de red -> interfaz
        self.respuestas = queue.Queue()        # interfaz -> hilo de red (botones)
        self.emojis_salientes = queue.Queue()  # interfaz -> hilo de red (reacciones)

        root.title(f'Blackjack LAN - Jugador {jugador}')
        root.geometry('820x760')
        root.minsize(700, 680)
        root.configure(bg=FONDO)
        tk.Label(root, text='♠ ♥ BLACKJACK ♦ ♣', font=('Arial', 18, 'bold'),
                 bg=FONDO, fg='white').pack(pady=(10, 2))
        self.info = tk.Label(root, text='Iniciando...', bg=FONDO, fg='#d8f3dc', font=('Arial', 10))
        self.info.pack(pady=2)

        casa = tk.LabelFrame(root, text='La Casa', bg=MESA, fg='white', padx=10, pady=6)
        casa.pack(fill='x', padx=20, pady=5)
        self.casa_info = tk.Label(casa, text='Cartas (segunda oculta)', bg=MESA, fg='#fff3b0')
        self.casa_info.pack(anchor='w')
        self.casa_cartas = tk.Frame(casa, bg=MESA)
        self.casa_cartas.pack(anchor='w')

        jugadores = tk.Frame(root, bg=FONDO)
        jugadores.pack(fill='x', padx=20, pady=5)
        jugadores.columnconfigure(0, weight=1)
        jugadores.columnconfigure(1, weight=1)
        self.paneles = {}
        self.cartas = {}
        self.puntos = {}
        for i, k in enumerate(('J1', 'J2')):
            f = tk.LabelFrame(jugadores, text=f'Jugador {i + 1}', bg=MESA, fg='white', padx=10, pady=6,
                              highlightthickness=2, highlightbackground='#2d6a4f')
            f.grid(row=0, column=i, sticky='nsew', padx=6)
            self.paneles[k] = f
            self.cartas[k] = tk.Frame(f, bg=MESA)
            self.cartas[k].pack(anchor='w')
            self.puntos[k] = tk.Label(f, text='Puntaje: 0', bg=MESA, fg='#b7e4c7', font=('Arial', 11, 'bold'))
            self.puntos[k].pack(anchor='w', pady=(6, 0))

        self.estado = tk.Label(root, text='Esperando conexión...', font=('Arial', 11, 'bold'),
                               bg=FONDO, fg='#ffd166', wraplength=680)
        self.estado.pack(pady=8)

        # Cartel de resultado estilo videojuego, visible en ambas ventanas.
        self.cartel = tk.Frame(root, bg='#123524', highlightthickness=3, highlightbackground='#ffd166')
        self.cartel_titulo = tk.Label(self.cartel, text='', font=('Arial', 23, 'bold'), bg='#123524', fg='white')
        self.cartel_titulo.pack(padx=16, pady=(8, 2))
        self.cartel_detalle = tk.Label(self.cartel, text='', font=('Arial', 11, 'bold'),
                                       bg='#123524', fg='white', wraplength=660)
        self.cartel_detalle.pack(padx=12, pady=(0, 8))

        acciones = tk.Frame(root, bg=FONDO)
        acciones.pack(pady=5)
        self.hit = tk.Button(acciones, text='⬇ Pedir carta (H)', width=18, bg='#2a9d8f', fg='white',
                             state='disabled', command=lambda: self.responder('JUGADA', 'HIT'))
        self.hit.grid(row=0, column=0, padx=8)
        self.stand = tk.Button(acciones, text='➔ Plantarse (S)', width=18, bg='#e76f51', fg='white',
                               state='disabled', command=lambda: self.responder('JUGADA', 'STAND'))
        self.stand.grid(row=0, column=1, padx=8)

        self.ronda = tk.Frame(root, bg=FONDO)
        self.ronda.pack(pady=5)
        self.otra = tk.Button(self.ronda, text='↻ Otra ronda (R)', width=18, bg='#f4a261',
                              state='disabled', command=lambda: self.responder('CONTROL', 'OTRA_RONDA'))
        self.otra.grid(row=0, column=0, padx=8)
        self.salir = tk.Button(self.ronda, text='✖ Salir', width=14, bg='#adb5bd',
                               state='disabled', command=lambda: self.responder('CONTROL', 'SALIR'))
        self.salir.grid(row=0, column=1, padx=8)

        # Reacciones disponibles en cualquier momento, incluso fuera del turno.
        reacciones = tk.Frame(root, bg=FONDO)
        reacciones.pack(pady=5)
        tk.Label(reacciones, text='Enviar reacción:', bg=FONDO, fg='white').pack(side='left', padx=6)
        for emoji in EMOJIS:
            tk.Button(reacciones, text=emoji, font=('Arial', 14), width=3,
                      command=lambda e=emoji: self.enviar_emoji(e)).pack(side='left', padx=2)
        self.reaccion = tk.Label(root, text='Reacciones: esperando...', bg=FONDO, fg='#fff3b0',
                                 font=('Arial', 11, 'bold'), wraplength=700)
        self.reaccion.pack(pady=3)

        for tecla, boton in (('h', self.hit), ('s', self.stand), ('r', self.otra)):
            for t in (tecla, tecla.upper()):
                root.bind(f'<KeyPress-{t}>',
                          lambda e, b=boton: b.invoke() if b['state'] == 'normal' else None)
        root.protocol('WM_DELETE_WINDOW', self.cerrar)
        root.after(50, self.procesar)

    # --- API para los hilos de red -------------------------------------
    def post(self, tipo, **datos):
        self.eventos.put((tipo, datos))

    def esperar(self, tipo):
        """Bloquea el hilo de red hasta que el usuario pulse un botón del tipo pedido."""
        while not self.cerrando:
            try:
                msg = self.respuestas.get(timeout=.2)
            except queue.Empty:
                continue
            if msg['tipo'] == tipo:
                return msg['accion']
        raise ConnectionError('Ventana cerrada')

    # --- Acciones del usuario ------------------------------------------
    def enviar_emoji(self, emoji):
        if not self.cerrando:
            self.emojis_salientes.put(emoji)
            self.reaccion.config(text=f'Tú enviaste {emoji}')

    def responder(self, tipo, accion):
        for b in (self.hit, self.stand, self.otra, self.salir):
            b.config(state='disabled')
        self.respuestas.put({'tipo': tipo, 'accion': accion})

    # --- Procesamiento de eventos (hilo de la interfaz) -----------------
    def render(self, contenedor, cartas):
        for w in contenedor.winfo_children():
            w.destroy()
        for carta in cartas:
            dibujar_carta(contenedor, carta).pack(side='left', padx=(0, 5))

    def procesar(self):
        if self.cerrando:
            return
        try:
            while True:
                try:
                    tipo, d = self.eventos.get_nowait()
                except queue.Empty:
                    break
                manejador = getattr(self, '_evt_' + tipo, None)
                if manejador is None:
                    continue
                try:
                    manejador(d)
                except Exception:  # Un evento defectuoso no debe congelar la interfaz.
                    import traceback
                    traceback.print_exc()
        finally:
            if not self.cerrando:
                try:
                    self.root.after(50, self.procesar)
                except tk.TclError:
                    pass

    def _evt_info(self, d):
        self.info.config(text=d['texto'])

    def _evt_estado(self, d):
        if not d.get('final'):
            self.cartel.pack_forget()
        self.render(self.casa_cartas, d['casa_cartas'])
        self.casa_info.config(text='Cartas finales de la Casa' if d.get('final') else 'Cartas (segunda oculta)')
        for k in ('J1', 'J2'):
            mano = d.get(k, [])
            self.render(self.cartas[k], mano)
            puntos = puntaje(mano)
            texto = 'Puntaje: ?' if '??' in mano else f'Puntaje: {puntos}'
            self.puntos[k].config(text=texto, fg='#ff6b6b' if puntos > 21 else '#b7e4c7')
            activo = d.get('activo') == k
            self.paneles[k].config(text=('➤ ' if activo else '') + NOMBRES[k],
                                   highlightbackground='#ffd166' if activo else '#2d6a4f')
        self.estado.config(text=d.get('mensaje', ''))

    def _evt_turno(self, d):
        self.hit.config(state='normal')
        self.stand.config(state='normal')
        self.estado.config(text='➤ Tu turno: pide carta o plántate.')

    def _evt_emoji(self, d):
        self.reaccion.config(text=f"Jugador {d['jugador']} te envió {d['emoji']}")

    def _evt_resultado(self, d):
        ganador = d['ganador']
        if ganador == 'EMPATE':
            titulo, color, fondo = '🤝 ¡EMPATE!', '#f4a261', '#594017'
        elif ganador == 'CASA':
            titulo, color, fondo = '💀 ¡LA CASA GANA!', '#ff5555', '#651c27'
        elif ganador == ('J1' if self.jugador == '1' else 'J2'):
            titulo, color, fondo = '🏆 ¡VICTORIA!', '#70e89c', '#174b34'
        else:
            titulo, color, fondo = '❌ ¡DERROTA!', '#ff5555', '#651c27'
        p = d['puntajes']
        detalle = f"Jugador 1: {p['J1']}  |  Jugador 2: {p['J2']}  |  Casa: {p['CASA']}"
        self.cartel.config(bg=fondo, highlightbackground=color)
        self.cartel_titulo.config(text=titulo, bg=fondo, fg=color)
        self.cartel_detalle.config(text=detalle, bg=fondo)
        self.cartel.pack(fill='x', padx=35, pady=(2, 5), before=self.ronda)

    def _evt_ronda(self, d):
        self.otra.config(state='normal')
        self.salir.config(state='normal')
        self.estado.config(text='¿Quieres jugar otra ronda?')

    def _evt_fin(self, d):
        for b in (self.hit, self.stand, self.otra, self.salir):
            b.config(state='disabled')
        self.estado.config(text=d.get('mensaje', 'Partida finalizada.'))

    def _evt_error(self, d):
        self.estado.config(text=d['mensaje'])
        try:
            messagebox.showwarning('Blackjack', d['mensaje'], parent=self.root)
        except tk.TclError:
            pass

    def cerrar(self):
        self.cerrando = True
        self.root.destroy()


# --- Mensajes de estado del modo gráfico --------------------------------
def _estado(m1, m2, casa, activo=None, final=False, mensaje=''):
    """Estado completo de la mesa (sin ocultar nada); _vista() lo filtra por jugador."""
    return {'tipo': 'ESTADO', 'j1_mano': list(m1), 'j2_mano': list(m2),
            'casa_cartas': list(casa) if final else [casa[0], '??'],
            'activo': activo, 'final': final, 'mensaje': mensaje}


def _vista(msg, jugador):
    """Durante la ronda solo se revelan las cartas propias; las del rival quedan ocultas."""
    resultado = dict(msg)
    if not msg.get('final'):
        rival = 'j2_mano' if jugador == 'J1' else 'j1_mano'
        resultado[rival] = ['??'] * len(msg[rival])
    return resultado


def _publicar(app, msg):
    app.post('estado', J1=msg['j1_mano'], J2=msg['j2_mano'], casa_cartas=msg['casa_cartas'],
             activo=msg.get('activo'), final=msg.get('final', False), mensaje=msg.get('mensaje', ''))


class CanalGUI:
    """Lector/escritor independiente para recibir emojis incluso durante un turno."""

    def __init__(self, conn, app, otro):
        self.conn = conn
        self.app = app
        self.otro = otro
        self.entrantes = queue.Queue()
        self.candado = threading.Lock()
        self.activo = True
        threading.Thread(target=self._leer, daemon=True).start()
        threading.Thread(target=self._enviar_emojis, daemon=True).start()

    def enviar(self, msg):
        with self.candado:
            self.conn.enviar(msg)

    def _leer(self):
        try:
            while self.activo and not self.app.cerrando:
                msg = self.conn.recibir()
                if msg.get('tipo') == 'EMOJI':
                    if msg.get('emoji') in EMOJIS:
                        self.app.post('emoji', jugador=self.otro, emoji=msg['emoji'])
                else:
                    self.entrantes.put(msg)
        except (OSError, ConnectionError, TimeoutError, ValueError) as e:
            self.entrantes.put({'tipo': 'DESCONEXION', 'mensaje': str(e)})

    def _enviar_emojis(self):
        while self.activo and not self.app.cerrando:
            try:
                emoji = self.app.emojis_salientes.get(timeout=.2)
            except queue.Empty:
                continue
            if emoji in EMOJIS:
                try:
                    self.enviar({'tipo': 'EMOJI', 'emoji': emoji})
                except ConnectionError:
                    break

    def recibir(self, timeout=None):
        try:
            msg = self.entrantes.get(timeout=timeout)
        except queue.Empty as e:
            raise TimeoutError('Tiempo de espera agotado.') from e
        if msg.get('tipo') == 'DESCONEXION':
            raise ConnectionError(msg['mensaje'])
        return msg

    def cerrar(self):
        self.activo = False
        self.conn.cerrar()


def _leer_jugada_remota(conn):
    """Espera la jugada del Jugador 2; tras MAX_INVALIDAS mensajes inválidos se planta."""
    for intento in range(MAX_INVALIDAS):
        msg = conn.recibir(TIMEOUT_JUGADA_GUI)
        if msg.get('tipo') == 'JUGADA' and msg.get('accion') in ('HIT', 'STAND'):
            return msg['accion']
        conn.enviar({'tipo': 'ERROR', 'motivo': 'JUGADA_INVALIDA', 'reintentar': intento < MAX_INVALIDAS - 1})
    return 'STAND'


def _ronda_servidor(app, conn):
    """Juega una ronda completa desde el servidor. Devuelve True si se juega otra."""
    mazo = nuevo_mazo()
    m1 = [mazo.pop(), mazo.pop()]
    m2 = [mazo.pop(), mazo.pop()]
    casa = [mazo.pop(), mazo.pop()]

    def actualizar(activo=None, mensaje=''):
        msg = _estado(m1, m2, casa, activo, mensaje=mensaje)
        _publicar(app, _vista(msg, 'J1'))
        conn.enviar(_vista(msg, 'J2'))

    actualizar(None, 'Nueva ronda: cartas repartidas')
    for jugador, mano in (('J1', m1), ('J2', m2)):
        while puntaje(mano) < 21:
            actualizar(jugador, f'Turno del {NOMBRES[jugador]}')
            if jugador == 'J1':
                app.post('turno')
                accion = app.esperar('JUGADA')
            else:
                accion = _leer_jugada_remota(conn)
            if accion == 'STAND':
                break
            mano.append(mazo.pop())
            actualizar(None, 'Carta recibida')

    if puntaje(m1) <= 21 or puntaje(m2) <= 21:
        while puntaje(casa) < 17:
            casa.append(mazo.pop())
    p1, p2, pc = puntaje(m1), puntaje(m2), puntaje(casa)
    puntajes = {'J1': p1, 'J2': p2, 'CASA': pc}
    ganador = resolver(p1, p2, pc)
    etiqueta = {'J1': 'Jugador 1', 'J2': 'Jugador 2', 'CASA': 'la Casa', 'EMPATE': 'Empate'}[ganador]
    final = _estado(m1, m2, casa, final=True,
                    mensaje=f'Resultado: {etiqueta} | J1: {p1} - J2: {p2} - Casa: {pc}')
    _publicar(app, final)
    app.post('resultado', ganador=ganador, puntajes=puntajes)
    # 'tipo' va después del desempaquetado para que no lo pise el 'ESTADO' de `final`.
    conn.enviar({**final, 'tipo': 'FIN_RONDA', 'ganador': ganador, 'puntajes': puntajes,
                 'casa': casa, 'motivo': ''})
    app.post('ronda')
    otra1 = app.esperar('CONTROL') == 'OTRA_RONDA'
    # El cliente ya puede elegir mientras el servidor decide.
    msg = conn.recibir(TIMEOUT_JUGADA_GUI)
    otra2 = msg.get('tipo') == 'CONTROL' and msg.get('accion') == 'OTRA_RONDA'
    if not (otra1 and otra2):
        conn.enviar({'tipo': 'FIN_PARTIDA', 'mensaje': 'Uno de los jugadores terminó la partida.'})
        return False
    conn.enviar({'tipo': 'SIGUIENTE_RONDA'})
    return True


def ejecutar_servidor_gui(root, puerto=PUERTO):
    app = VentanaBlackjack(root, '1')
    ip = ip_local()
    app.post('info', texto=f'Servidor {ip} | Puerto {puerto}')

    def worker():
        srv = conn = None
        mensaje_fin = 'Servidor detenido.'
        try:
            srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            srv.bind(('0.0.0.0', puerto))
            srv.listen(1)
            srv.settimeout(.5)
            app.post('info', texto=f'Esperando cliente en {ip}:{puerto}...')
            while not app.cerrando:
                try:
                    sock, addr = srv.accept()
                    break
                except socket.timeout:
                    continue
            else:
                return
            conn = Conexion(sock)
            conn.enviar({'tipo': 'CONEXION_OK'})
            conn = CanalGUI(conn, app, '2')
            app.post('info', texto=f'Cliente conectado: {addr[0]}')
            while not app.cerrando and _ronda_servidor(app, conn):
                pass
            mensaje_fin = 'Partida finalizada.'
        except Exception as e:  # Cualquier fallo se muestra en la ventana en vez de morir en silencio.
            if not app.cerrando:
                app.post('error', mensaje=str(e) or e.__class__.__name__)
        finally:
            if conn:
                conn.cerrar()
            if srv:
                srv.close()
            app.post('fin', mensaje=mensaje_fin)

    threading.Thread(target=worker, daemon=True).start()
    return app


def ejecutar_cliente_gui(root, host, puerto=PUERTO):
    app = VentanaBlackjack(root, '2')
    app.post('info', texto=f'Conectando a {host}:{puerto}...')

    def worker():
        conn = None
        mensaje_fin = 'Partida finalizada.'
        try:
            conn = Conexion(socket.create_connection((host, puerto), timeout=TIMEOUT_CONEXION))
            if conn.recibir(TIMEOUT_CONEXION).get('tipo') != 'CONEXION_OK':
                raise ConnectionError('Respuesta inesperada del servidor')
            conn = CanalGUI(conn, app, '1')
            app.post('info', texto=f'Conectado a {host}:{puerto}')
            while not app.cerrando:
                msg = conn.recibir()
                tipo = msg.get('tipo')
                if tipo in ('ESTADO', 'FIN_RONDA') and 'j1_mano' not in msg:
                    raise ConnectionError('El servidor no es de la versión gráfica; usa "gui-servidor" en él.')
                if tipo == 'ESTADO':
                    _publicar(app, msg)
                    if msg.get('activo') == 'J2':
                        app.post('turno')
                        conn.enviar({'tipo': 'JUGADA', 'accion': app.esperar('JUGADA')})
                elif tipo == 'ERROR':
                    app.post('error', mensaje='Jugada inválida, vuelve a intentarlo.')
                    if msg.get('reintentar'):
                        app.post('turno')
                        conn.enviar({'tipo': 'JUGADA', 'accion': app.esperar('JUGADA')})
                elif tipo == 'FIN_RONDA':
                    _publicar(app, msg)
                    app.post('resultado', ganador=msg['ganador'], puntajes=msg['puntajes'])
                    app.post('ronda')
                    accion = app.esperar('CONTROL')
                    conn.enviar({'tipo': 'CONTROL', 'accion': accion})
                    if accion == 'SALIR':
                        break
                    app.post('info', texto='Esperando confirmación de nueva ronda...')
                elif tipo == 'SIGUIENTE_RONDA':
                    app.post('info', texto='Nueva ronda iniciada')
                elif tipo == 'FIN_PARTIDA':
                    mensaje_fin = msg.get('mensaje', mensaje_fin)
                    break
        except Exception as e:  # Cualquier fallo se muestra en la ventana en vez de morir en silencio.
            if not app.cerrando:
                app.post('error', mensaje=f'Conexión finalizada: {e}')
        finally:
            if conn:
                conn.cerrar()
            app.post('fin', mensaje=mensaje_fin)

    threading.Thread(target=worker, daemon=True).start()
    return app


# ======================================================================
# Punto de entrada
# ======================================================================
def _puerto(valor):
    try:
        puerto = int(valor)
    except ValueError:
        puerto = 0
    if not 1 <= puerto <= 65535:
        raise ValueError(f'Puerto inválido: {valor!r} (debe estar entre 1 y 65535).')
    return puerto


def _menu():
    print(__doc__)
    print('1) Servidor gráfico\n2) Cliente gráfico\n3) Servidor consola\n4) Cliente consola\n'
          '5) Partida local (consola)')
    op = input('Elige [1-5]: ').strip()
    if op in ('2', '4'):
        ip = input(f'IP del servidor [{HOST_POR_DEFECTO}]: ').strip() or HOST_POR_DEFECTO
        return ['gui-cliente' if op == '2' else 'cliente', ip]
    return {'1': ['gui-servidor'], '3': ['servidor'], '5': ['local']}.get(op, [])


def _abrir_gui(crear):
    if tk is None:
        raise RuntimeError('Este Python no tiene Tkinter; usa los modos de consola (servidor / cliente).')
    try:
        root = tk.Tk()
    except tk.TclError as e:
        raise RuntimeError(f'No se pudo abrir la ventana gráfica: {e}') from e
    crear(root)
    root.mainloop()


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    try:
        if not args:
            args = _menu()
            if not args:
                return 0
        modo, resto = args[0].lower(), args[1:]
        if modo == 'gui-servidor':
            puerto = _puerto(resto[0]) if resto else PUERTO
            _abrir_gui(lambda root: ejecutar_servidor_gui(root, puerto))
        elif modo == 'gui-cliente':
            host = resto[0] if resto else HOST_POR_DEFECTO
            puerto = _puerto(resto[1]) if len(resto) > 1 else PUERTO
            _abrir_gui(lambda root: ejecutar_cliente_gui(root, host, puerto))
        elif modo == 'servidor':
            modo_servidor(_puerto(resto[0]) if resto else PUERTO)
        elif modo == 'cliente':
            modo_cliente(resto[0] if resto else HOST_POR_DEFECTO,
                         _puerto(resto[1]) if len(resto) > 1 else PUERTO)
        elif modo == 'local':
            jugar(Local('Jugador 1'), Local('Jugador 2'))
        else:
            print(__doc__)
            return 2
    except (KeyboardInterrupt, EOFError):
        print('\nInterrumpido.')
        return 130
    except (ValueError, RuntimeError, OSError, ConnectionError, TimeoutError) as e:
        print(f'Error: {e}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())

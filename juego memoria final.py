
import json
import math
import os
import queue
import random
import socket
import threading
import tkinter as tk
from tkinter import messagebox

PORT = 5000

SIMBOLOS = ["🐶", "🐱", "🦊", "🐼", "🐸", "🦁", "🐵", "🐰"]

TONOS_MADERA = ["#a0713e", "#a97b45", "#966a38", "#b0834c"]
COLOR_VETA = "#85582d"          
COLOR_UNION = "#5a3a1a"         
COLOR_PANEL = "#3e2610"         
COLOR_BORDE_PANEL = "#d9b382"
COLOR_TEXTO = "#fdf6e3"

COLOR_REVERSO = "#2e5a6b"       
COLOR_FRENTE = "#fff8e7"        
COLOR_NEUTRO = "#3e2610"        
COLOR_SELECCION = "#FDFD96"     
COLOR_ERROR = "#FF6961"         
COLOR_PAREJA = "#77DD77"        


TAM = 80            
CARTA = 90          
GAP = 14            
MARGEN = 30
ARRIBA = 125        
ELEVAR = 6          
ANCHO_JUEGO = 2 * MARGEN + 4 * CARTA + 3 * GAP
ALTO_JUEGO = ARRIBA + 4 * CARTA + 3 * GAP + 75

PASO_VOLTEO = 0.2  
MS_ANIMACION = 25   



def cargar_imagenes():

    carpeta = os.path.join(os.path.dirname(os.path.abspath(__file__)), "imagenes")
    if not os.path.isdir(carpeta):
        return None

    archivos = sorted(f for f in os.listdir(carpeta) if f.lower().endswith(".png"))
    if len(archivos) < 8:
        return None

    try:
        fotos = []
        for nombre in archivos[:8]:
            foto = tk.PhotoImage(file=os.path.join(carpeta, nombre))
            reduccion = math.ceil(max(foto.width(), foto.height()) / TAM)
            if reduccion > 1:
                foto = foto.subsample(reduccion)
            fotos.append(foto)
    except tk.TclError:
        return None

    return fotos


def dibujar_madera(canvas, ancho, alto):

    grosor = 70
    y = 0
    while y < alto:
        canvas.create_rectangle(0, y, ancho, y + grosor,
                                fill=random.choice(TONOS_MADERA), outline="")
        for _ in range(14):     
            vy = random.randint(y + 4, y + grosor - 4)
            x1 = random.randint(0, ancho)
            canvas.create_line(x1, vy, x1 + random.randint(40, 200), vy,
                               fill=COLOR_VETA)
        canvas.create_line(0, y, ancho, y, fill=COLOR_UNION, width=2)
        y += grosor


class MemoryGame:
    def __init__(self, rows=4, cols=4):
        self.rows = rows
        self.cols = cols
        self.total = rows * cols
        self.cards = self._create_cards()
        self.matched = set()
        self.scores = {1: 0, 2: 0}
        self.current_player = 1
        self.game_over = False
        self.last_picks = []
        self.message = "Comienza el Jugador 1."

    def _create_cards(self):
        pairs = self.total // 2
        values = list(range(1, pairs + 1)) * 2
        random.shuffle(values)
        return values

    def play(self, player, first, second):
        if self.game_over:
            return False, "La partida ya terminó."
        if player != self.current_player:
            return False, "No es el turno de ese jugador."
        if not all(isinstance(i, int) and not isinstance(i, bool) for i in (first, second)):
            return False, "Las posiciones deben ser números enteros."
        if first == second:
            return False, "Debes seleccionar dos cartas diferentes."
        if not (0 <= first < self.total and 0 <= second < self.total):
            return False, "Selecciona posiciones válidas."
        if first in self.matched or second in self.matched:
            return False, "Una de esas cartas ya está descubierta."

        self.last_picks = [first, second]
        if self.cards[first] == self.cards[second]:
            self.matched.update([first, second])
            self.scores[player] += 1
            result = "¡Pareja encontrada!"
        else:
            result = "Las cartas no coinciden."

        self.game_over = len(self.matched) == self.total
        if self.game_over:
            result += " La partida ha terminado."
        else:
            self.current_player = 2 if player == 1 else 1
            result += f" Ahora juega el Jugador {self.current_player}."

        self.message = result
        return True, result

    def public_state(self):
        visible = {}
        for index in self.matched:
            visible[index] = self.cards[index]
        for index in self.last_picks:
            visible[index] = self.cards[index]

        winner = None
        if self.game_over:
            if self.scores[1] > self.scores[2]:
                winner = 1
            elif self.scores[2] > self.scores[1]:
                winner = 2
            else:
                winner = 0

        return {
            "rows": self.rows,
            "cols": self.cols,
            "total": self.total,
            "visible": visible,
            "matched": sorted(self.matched),
            "scores": self.scores,
            "current_player": self.current_player,
            "game_over": self.game_over,
            "winner": winner,
            "message": self.message,
        }


def obtener_ip():
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
            s.connect(("8.8.8.8", 80))
            return s.getsockname()[0]
    except OSError:
        return "No disponible"


def leer_mensajes(conexion, cola):
    archivo = conexion.makefile("r", encoding="utf-8")
    try:
        for linea in archivo:
            cola.put(("mensaje", json.loads(linea)))
    except (OSError, ValueError):
        pass
    cola.put(("desconectado", None))


def esperar_cliente(servidor, cola):
    try:
        conexion, direccion = servidor.accept()
    except OSError:
        return
    cola.put(("conectado", conexion))
    leer_mensajes(conexion, cola)



class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Juego de Memoria")
        self.root.resizable(False, False)
        self.imagenes = cargar_imagenes()
        self.reiniciar()
        self.menu()
        self.root.mainloop()


    def reiniciar(self):
        self.modo = None            
        self.mi_numero = None       
        self.game = None
        self.estado = None
        self.visibles = {}
        self.cartas = []            
        self.seleccion = []         
        self.ocupado = False        
        self.conn = None
        self.sock_servidor = None
        self.cola = queue.Queue()
        self.timer = None
        self.after_id = None

    def cancelar_animaciones(self):
        for carta in self.cartas:
            if carta["timer"] is not None:
                self.root.after_cancel(carta["timer"])
                carta["timer"] = None

    def limpiar(self):

        self.cancelar_animaciones()
        self.cartas = []
        for widget in self.root.winfo_children():
            widget.destroy()

    def nueva_pantalla(self, ancho, alto):
        self.limpiar()
        self.canvas = tk.Canvas(self.root, width=ancho, height=alto,
                                highlightthickness=0)
        self.canvas.pack()
        dibujar_madera(self.canvas, ancho, alto)
        return self.canvas

    def panel(self, canvas, x1, y1, x2, y2):
        canvas.create_rectangle(x1, y1, x2, y2, fill=COLOR_PANEL,
                                outline=COLOR_BORDE_PANEL, width=3)

    def cerrar_red(self):
        for s in (self.conn, self.sock_servidor):
            if s is not None:
                try:
                    s.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
                try:
                    s.close()
                except OSError:
                    pass

    def volver(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        self.cancelar_animaciones()
        self.cerrar_red()
        self.reiniciar()
        self.menu()

    def enviar(self, datos):
        try:
            self.conn.sendall((json.dumps(datos) + "\n").encode("utf-8"))
        except OSError:
            pass

    def menu(self):
        c = self.nueva_pantalla(420, 340)
        self.panel(c, 30, 25, 390, 105)
        c.create_text(210, 65, text="JUEGO DE MEMORIA",
                      font=("Arial", 24, "bold"), fill=COLOR_TEXTO)

        opciones = [
            ("Modo local", self.iniciar_local),
            ("Multijugador: crear partida", self.iniciar_servidor),
            ("Multijugador: unirse a partida", self.pantalla_cliente),
            ("Salir", self.root.destroy),
        ]
        for n, (texto, comando) in enumerate(opciones):
            boton = tk.Button(c, text=texto, width=28, command=comando)
            c.create_window(210, 145 + n * 50, window=boton)

    def dibujar_tablero(self):
        c = self.nueva_pantalla(ANCHO_JUEGO, ALTO_JUEGO)


        self.panel(c, 12, 12, ANCHO_JUEGO - 12, 108)
        self.t_turno = c.create_text(ANCHO_JUEGO / 2, 36,
                                     font=("Arial", 16, "bold"), fill=COLOR_TEXTO)
        self.t_puntos = c.create_text(ANCHO_JUEGO / 2, 66,
                                     font=("Arial", 12), fill=COLOR_TEXTO)
        self.t_mensaje = c.create_text(ANCHO_JUEGO / 2, 90, font=("Arial", 10),
                                       fill="#e8d5b0", width=ANCHO_JUEGO - 40)


        self.cartas = []
        for i in range(16):
            fila, columna = divmod(i, 4)
            cx = MARGEN + CARTA / 2 + columna * (CARTA + GAP)
            cy = ARRIBA + CARTA / 2 + fila * (CARTA + GAP)
            marca = f"carta{i}"     

            rect = c.create_rectangle(0, 0, 0, 0, width=6, tags=marca)
            img = c.create_image(cx, cy, state="hidden", tags=marca)
            txt = c.create_text(cx, cy, text="?", font=("Arial", 30, "bold"),
                                state="hidden", tags=marca)

            c.tag_bind(marca, "<Button-1>", lambda evento, i=i: self.clic(i))

            self.cartas.append({
                "rect": rect, "img": img, "txt": txt,
                "cx": cx, "cy": cy,
                "cara": None,        
                "obj_cara": None,    
                "color": COLOR_NEUTRO,
                "dy": 0,             
                "obj_dy": 0,         
                "escala": 1.0,       
                "fase": None,        
                "timer": None,
            })
            self.redibujar_carta(i)

        boton = tk.Button(c, text="Volver al menú", command=self.volver)
        c.create_window(ANCHO_JUEGO / 2, ALTO_JUEGO - 35, window=boton)

    def redibujar_carta(self, i):
        c = self.cartas[i]
        canvas = self.canvas

        mitad = CARTA * c["escala"] / 2        
        x = c["cx"]
        y = c["cy"] + c["dy"]
        canvas.coords(c["rect"], x - mitad, y - CARTA / 2, x + mitad, y + CARTA / 2)
        canvas.coords(c["img"], x, y)
        canvas.coords(c["txt"], x, y)

        relleno = COLOR_REVERSO if c["cara"] is None else COLOR_FRENTE
        canvas.itemconfig(c["rect"], fill=relleno, outline=c["color"])

        if c["escala"] < 1:
            canvas.itemconfig(c["img"], state="hidden")
            canvas.itemconfig(c["txt"], state="hidden")
        elif c["cara"] is None:
            canvas.itemconfig(c["img"], state="hidden")
            canvas.itemconfig(c["txt"], text="?", fill=COLOR_TEXTO, state="normal")
        elif self.imagenes is not None:
            canvas.itemconfig(c["img"], image=self.imagenes[c["cara"] - 1],
                              state="normal")
            canvas.itemconfig(c["txt"], state="hidden")
        else:
            canvas.itemconfig(c["img"], state="hidden")
            canvas.itemconfig(c["txt"], text=SIMBOLOS[c["cara"] - 1],
                              fill="#222222", state="normal")

    def animar(self, i):
        c = self.cartas[i]

        if c["dy"] != c["obj_dy"]:
            c["dy"] += 2 if c["obj_dy"] > c["dy"] else -2

        if c["fase"] == "cerrando":
            c["escala"] = round(c["escala"] - PASO_VOLTEO, 2)
            if c["escala"] <= 0:
                c["escala"] = 0
                c["cara"] = c["obj_cara"]      
                c["fase"] = "abriendo"
        elif c["fase"] == "abriendo":
            c["escala"] = round(c["escala"] + PASO_VOLTEO, 2)
            if c["escala"] >= 1:
                c["escala"] = 1
                c["fase"] = None
        elif c["cara"] != c["obj_cara"]:
            c["fase"] = "cerrando"

        self.redibujar_carta(i)

        sigue = (c["fase"] is not None or c["dy"] != c["obj_dy"]
                 or c["cara"] != c["obj_cara"])
        if sigue:
            c["timer"] = self.root.after(MS_ANIMACION, lambda: self.animar(i))
        else:
            c["timer"] = None

    def poner_carta(self, i, valor, color, elevada):
        c = self.cartas[i]
        c["obj_cara"] = valor
        c["color"] = color
        c["obj_dy"] = -ELEVAR if elevada else 0
        if c["timer"] is None:      
            self.animar(i)

    def decir(self, texto):
        self.canvas.itemconfig(self.t_mensaje, text=texto)

    def actualizar(self, estado):
        self.estado = estado
        self.visibles = {int(k): v for k, v in estado["visible"].items()}
        puntos = {int(k): v for k, v in estado["scores"].items()}

        for i in range(estado["total"]):
            if i in estado["matched"]:
                self.poner_carta(i, self.visibles[i], COLOR_PAREJA, False)
            elif i in self.visibles:
                self.poner_carta(i, self.visibles[i], COLOR_ERROR, False)
            elif i in self.seleccion:
                self.poner_carta(i, None, COLOR_SELECCION, True)
            else:
                self.poner_carta(i, None, COLOR_NEUTRO, False)

        if estado["game_over"]:
            if estado["winner"] == 0:
                texto = "¡Empate!"
            else:
                texto = f"¡Ganó el Jugador {estado['winner']}!"
        else:
            texto = f"Turno del Jugador {estado['current_player']}"
            if self.modo != "local":
                if estado["current_player"] == self.mi_numero:
                    texto += " (¡eres tú!)"
                else:
                    texto += " (esperando...)"

        self.canvas.itemconfig(self.t_turno, text=texto)
        self.canvas.itemconfig(
            self.t_puntos,
            text=f"Jugador 1: {puntos[1]}   |   Jugador 2: {puntos[2]}")
        self.decir(estado["message"])

    def mostrar_estado(self, estado):

        self.seleccion = []
        if self.timer is not None:
            self.root.after_cancel(self.timer)
            self.timer = None
        self.actualizar(estado)

        if len(estado["visible"]) > len(estado["matched"]):
            self.ocupado = True
            self.timer = self.root.after(1500, self.ocultar_cartas)
        else:
            self.ocupado = False

    def ocultar_cartas(self):
        self.timer = None
        estado = self.estado
        estado["visible"] = {k: v for k, v in estado["visible"].items()
                             if int(k) in estado["matched"]}
        self.ocupado = False
        self.actualizar(estado)
    def clic(self, i):
        if self.ocupado or self.estado["game_over"]:
            return
        if self.modo != "local" and self.estado["current_player"] != self.mi_numero:
            self.decir("Todavía no es tu turno.")
            return
        if i in self.visibles or i in self.seleccion:
            return

        self.seleccion.append(i)
        self.actualizar(self.estado)

        if len(self.seleccion) < 2:
            return

        primera, segunda = self.seleccion

        if self.modo == "cliente":
            self.ocupado = True
            self.enviar({"type": "play", "cards": [primera, segunda]})
        else:
            valido, mensaje = self.aplicar_jugada(
                self.game.current_player, primera, segunda)
            if not valido:
                self.seleccion = []
                self.actualizar(self.estado)
                self.decir(mensaje)

    def aplicar_jugada(self, jugador, primera, segunda):
        valido, mensaje = self.game.play(jugador, primera, segunda)
        if valido:
            estado = self.game.public_state()
            if self.modo == "servidor":
                self.enviar({"type": "state", "state": estado})
            self.mostrar_estado(estado)
        return valido, mensaje
    def iniciar_local(self):
        self.modo = "local"
        self.game = MemoryGame()
        self.dibujar_tablero()
        self.actualizar(self.game.public_state())

    def iniciar_servidor(self):
        try:
            servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            servidor.bind(("0.0.0.0", PORT))
            servidor.listen(1)
        except OSError as error:
            messagebox.showerror("Error", f"No se pudo crear la partida: {error}")
            return

        self.sock_servidor = servidor
        self.modo = "servidor"
        self.mi_numero = 1
        self.game = MemoryGame()

        c = self.nueva_pantalla(420, 260)
        self.panel(c, 30, 25, 390, 175)
        c.create_text(210, 70, text=f"Tu IP: {obtener_ip()}",
                      font=("Arial", 16, "bold"), fill=COLOR_TEXTO)
        c.create_text(210, 125, text="Esperando al Jugador 2...",
                      font=("Arial", 13), fill=COLOR_TEXTO)
        boton = tk.Button(c, text="Cancelar", command=self.volver)
        c.create_window(210, 215, window=boton)

        threading.Thread(target=esperar_cliente,
                         args=(servidor, self.cola), daemon=True).start()
        self.revisar_cola()

    def pantalla_cliente(self):
        c = self.nueva_pantalla(420, 270)
        self.panel(c, 30, 25, 390, 85)
        c.create_text(210, 55, text="IP del equipo que creó la partida:",
                      font=("Arial", 13), fill=COLOR_TEXTO)

        entrada = tk.Entry(c, font=("Arial", 14), justify="center", width=20)
        c.create_window(210, 125, window=entrada)

        conectar = tk.Button(c, text="Conectar", width=16,
                             command=lambda: self.conectar_cliente(entrada.get()))
        c.create_window(210, 175, window=conectar)
        volver = tk.Button(c, text="Volver al menú", width=16, command=self.volver)
        c.create_window(210, 220, window=volver)

    def conectar_cliente(self, ip):
        try:
            conexion = socket.create_connection((ip.strip(), PORT), timeout=5)
        except OSError as error:
            messagebox.showerror(
                "Error",
                f"No se pudo conectar: {error}\n\nRevisa la IP y que ambos "
                "equipos estén en la misma red.")
            return

        conexion.settimeout(None)
        self.conn = conexion
        self.modo = "cliente"
        self.mi_numero = 2

        c = self.nueva_pantalla(420, 200)
        self.panel(c, 30, 25, 390, 105)
        c.create_text(210, 65, text="Conectado. Esperando al servidor...",
                      font=("Arial", 13), fill=COLOR_TEXTO)
        boton = tk.Button(c, text="Volver al menú", command=self.volver)
        c.create_window(210, 150, window=boton)

        threading.Thread(target=leer_mensajes,
                         args=(conexion, self.cola), daemon=True).start()
        self.revisar_cola()

    def revisar_cola(self):
        while True:
            if self.modo == "servidor" and self.ocupado:
                break
            try:
                tipo, dato = self.cola.get_nowait()
            except queue.Empty:
                break
            self.procesar(tipo, dato)
            if self.modo is None:   
                return
        self.after_id = self.root.after(100, self.revisar_cola)

    def procesar(self, tipo, dato):
        if tipo == "conectado":
            self.conn = dato
            self.dibujar_tablero()
            estado = self.game.public_state()
            self.actualizar(estado)
            self.enviar({"type": "state", "state": estado})

        elif tipo == "desconectado":
            if self.estado is None or not self.estado["game_over"]:
                messagebox.showinfo("Conexión", "La conexión se cerró.")
                self.volver()

        elif tipo == "mensaje":
            if not isinstance(dato, dict):
                return
            if self.modo == "servidor":
                self.mensaje_del_cliente(dato)
            else:
                self.mensaje_del_servidor(dato)

    def mensaje_del_cliente(self, dato):
        cartas = dato.get("cards")
        if dato.get("type") != "play" or not isinstance(cartas, list) or len(cartas) != 2:
            self.enviar({"type": "error", "message": "Jugada no válida."})
            return
        valido, mensaje = self.aplicar_jugada(2, cartas[0], cartas[1])
        if not valido:
            self.enviar({"type": "error", "message": mensaje})

    def mensaje_del_servidor(self, dato):
        if dato.get("type") == "state":
            if not self.cartas:
                self.dibujar_tablero()
            self.mostrar_estado(dato["state"])
        elif dato.get("type") == "error":
            self.ocupado = False
            self.seleccion = []
            self.actualizar(self.estado)
            self.decir(dato.get("message", "Error."))


if __name__ == "__main__":
    App()

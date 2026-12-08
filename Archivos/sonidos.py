"""sonidos.py

Efectos de sonido y música de Batalla Naval.

1) EFECTOS: se crean con código (ondas y ruido), sin archivos de audio de
   terceros. La primera vez se guardan como .wav en la carpeta temporal del
   sistema y después se reproducen con el programa que tenga cada sistema:
     - Windows: winsound (viene con Python)
     - macOS:   afplay (viene con el sistema)
     - Linux:   paplay, pw-play, aplay o ffplay (el primero que exista)
   Si no hay cómo reproducir audio, el juego sigue funcionando en silencio.

2) MÚSICA: archivos que pone el equipo en la carpeta del proyecto
   (o en una subcarpeta "musica"), en .mp3, .wav o .m4a:
     - musica_menu    -> suena mientras colocas tus barcos
     - musica_batalla -> suena durante toda la batalla

Para escuchar todos los efectos:  python sonidos.py
"""

import array
import atexit
import math
import os
import random
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import wave

FRECUENCIA = 22050  # muestras de audio por segundo
VERSION = 1         # súbela si cambias un sonido, para que se vuelvan a crear los .wav
CARPETA_SONIDOS = os.path.join(tempfile.gettempdir(), "batalla_naval_sonidos_v" + str(VERSION))
if getattr(sys, "frozen", False):  # programa empaquetado con PyInstaller
    CARPETA_PROYECTO = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
else:
    CARPETA_PROYECTO = os.path.dirname(os.path.abspath(__file__))

# Volumen de la música (0.0 = muda, 1.0 = volumen original). Va bajo para que
# los efectos (cañonazos, explosiones) se escuchen por encima de la canción.
VOLUMEN_MUSICA = 0.3


# ===========================================================================
# PARTE 1: herramientas para fabricar sonidos
# Un sonido es una lista de números entre -1 y 1 (las "muestras").
# ===========================================================================

def cantidad_muestras(segundos):
    return int(segundos * FRECUENCIA)


def silencio(segundos):
    return [0.0] * cantidad_muestras(segundos)


def tono(segundos, frecuencia_inicial, frecuencia_final=None, forma="seno",
         volumen=1.0, ataque=0.005, caida=None):
    """Crea un tono. Si frecuencia_final es distinta, el tono sube o baja.

    forma: "seno" (suave), "cuadrada" (tipo videojuego) o "triangulo".
    ataque: segundos que tarda en llegar a su volumen.
    caida: qué tan rápido se apaga (número más alto = se apaga más rápido).
           Si es None, se mantiene y se apaga suave al final.
    """
    if frecuencia_final is None:
        frecuencia_final = frecuencia_inicial

    total = cantidad_muestras(segundos)
    final_suave = max(1, cantidad_muestras(0.02))
    muestras = []
    fase = 0.0

    for i in range(total):
        t = i / FRECUENCIA  # segundo en el que va la muestra
        frecuencia = frecuencia_inicial + (frecuencia_final - frecuencia_inicial) * (i / total)
        fase = fase + frecuencia / FRECUENCIA
        x = fase % 1.0  # posición dentro de una vuelta de la onda (0 a 1)

        if forma == "seno":
            valor = math.sin(2 * math.pi * x)
        elif forma == "cuadrada":
            if x < 0.5:
                valor = 1.0
            else:
                valor = -1.0
        else:  # triangulo
            valor = 4 * abs(x - 0.5) - 1

        # La "envolvente" controla el volumen a lo largo del tiempo
        if ataque > 0:
            envolvente = min(1.0, t / ataque)
        else:
            envolvente = 1.0
        if caida is not None:
            envolvente = envolvente * math.exp(-t * caida)
        else:
            envolvente = envolvente * min(1.0, (total - i) / final_suave)

        muestras.append(valor * envolvente * volumen)
    return muestras


def ruido(segundos, suavizado=0.2, volumen=1.0, ataque=0.002, caida=5.0, semilla=1):
    """Ruido (como una explosión o el agua).

    suavizado bajo = ruido grave (explosión); alto = ruido agudo (chispas).
    semilla: hace que el ruido salga siempre igual.
    """
    generador = random.Random(semilla)
    total = cantidad_muestras(segundos)
    muestras = []
    y = 0.0
    for i in range(total):
        t = i / FRECUENCIA
        y = y + suavizado * (generador.uniform(-1, 1) - y)
        envolvente = min(1.0, t / ataque) * math.exp(-t * caida)
        muestras.append(y * envolvente * volumen)
    return muestras


def mezclar(capas):
    """Suma varios sonidos. capas = lista de [sonido, segundo_en_que_empieza]."""
    largo = 0
    for capa in capas:
        fin = cantidad_muestras(capa[1]) + len(capa[0])
        if fin > largo:
            largo = fin

    resultado = [0.0] * largo
    for capa in capas:
        sonido = capa[0]
        desde = cantidad_muestras(capa[1])
        for i in range(len(sonido)):
            resultado[desde + i] = resultado[desde + i] + sonido[i]
    return resultado


def unir(partes):
    """Pone varios sonidos uno detrás de otro."""
    resultado = []
    for parte in partes:
        resultado = resultado + parte
    return resultado


def nota(segundos, frecuencia, volumen=1.0, caida=None):
    """Nota tipo trompeta: onda triangular + la misma nota una octava arriba."""
    return mezclar([
        [tono(segundos, frecuencia, forma="triangulo", volumen=volumen, caida=caida), 0],
        [tono(segundos, frecuencia * 2, volumen=volumen * 0.25, caida=caida), 0],
    ])


# ===========================================================================
# PARTE 2: los efectos del juego
# ===========================================================================

def sonido_inicio():
    """Ping de sonar con eco."""
    return mezclar([
        [tono(1.3, 1046, volumen=0.9, caida=3.5), 0],
        [tono(1.0, 1046, volumen=0.35, caida=4.5), 0.45],
        [tono(0.8, 1046, volumen=0.12, caida=5.0), 0.9],
    ])


def sonido_disparo():
    """Cañonazo: golpe grave + estallido corto."""
    return mezclar([
        [ruido(0.45, 0.12, 1.0, caida=9, semilla=3), 0],
        [tono(0.40, 110, 38, volumen=0.9, caida=8), 0],
        [ruido(0.05, 0.6, 0.5, caida=60, semilla=4), 0],
    ])


def sonido_agua():
    """Salpicadura: ruido suave + 'bloop' + gotitas."""
    generador = random.Random(8)
    capas = [
        [ruido(0.7, 0.35, 1.0, ataque=0.03, caida=6, semilla=7), 0],
        [tono(0.18, 420, 140, volumen=0.5, caida=14), 0],
    ]
    for i in range(6):
        frecuencia = generador.uniform(1200, 2200)
        inicio = generador.uniform(0.12, 0.5)
        capas.append([tono(0.04, frecuencia, volumen=0.18, caida=60), inicio])
    return mezclar(capas)


def sonido_tocado():
    """Explosión con chisporroteo."""
    generador = random.Random(13)
    capas = [
        [ruido(0.9, 0.22, 1.0, caida=4.5, semilla=11), 0],
        [tono(0.8, 70, 35, volumen=1.0, caida=5), 0],
    ]
    for k in range(10):
        chispa = ruido(0.03, 0.8, 0.5, caida=80, semilla=20 + k)
        inicio = generador.uniform(0.05, 0.6)
        capas.append([chispa, inicio])
    return mezclar(capas)


def sonido_hundido():
    """Gran explosión doble + un tono que 'se hunde'."""
    return mezclar([
        [ruido(1.6, 0.18, 1.0, caida=2.2, semilla=31), 0],
        [tono(1.2, 60, 30, volumen=1.0, caida=3), 0],
        [ruido(1.2, 0.25, 0.8, caida=3, semilla=32), 0.25],
        [tono(1.4, 220, 50, forma="triangulo", volumen=0.35, caida=1.5), 0.1],
    ])


def sonido_colocar():
    """'Clank' metálico al colocar un barco."""
    return mezclar([
        [tono(0.09, 330, forma="triangulo", volumen=0.7, caida=40), 0],
        [tono(0.09, 660, volumen=0.3, caida=50), 0],
        [ruido(0.04, 0.7, 0.5, caida=90, semilla=41), 0],
    ])


def sonido_rotar():
    return tono(0.06, 880, 1250, volumen=0.5, caida=40)


def sonido_error():
    return unir([
        tono(0.12, 150, forma="cuadrada", volumen=0.4),
        silencio(0.05),
        tono(0.16, 110, forma="cuadrada", volumen=0.4),
    ])


def sonido_listo():
    return unir([nota(0.14, 392, 0.8), nota(0.30, 587, 0.8, caida=4)])


def sonido_victoria():
    acorde_final = mezclar([
        [nota(0.7, 1047, caida=2.5), 0],
        [nota(0.7, 784, 0.5, caida=2.5), 0],
        [nota(0.7, 659, 0.4, caida=2.5), 0],
    ])
    return unir([nota(0.13, 523), nota(0.13, 659), nota(0.13, 784), acorde_final])


def sonido_derrota():
    return unir([
        nota(0.30, 392, 0.8),
        nota(0.30, 370, 0.8),
        nota(0.30, 349, 0.8),
        nota(0.90, 330, 0.8, caida=2),
    ])


# Nombre de cada efecto -> función que lo crea
SONIDOS = {
    "inicio": sonido_inicio,
    "disparo": sonido_disparo,
    "agua": sonido_agua,
    "tocado": sonido_tocado,
    "hundido": sonido_hundido,
    "colocar": sonido_colocar,
    "rotar": sonido_rotar,
    "error": sonido_error,
    "listo": sonido_listo,
    "victoria": sonido_victoria,
    "derrota": sonido_derrota,
}


def guardar_wav(ruta, muestras):
    """Guarda las muestras como archivo .wav (16 bits, mono)."""
    pico = 0.0
    for m in muestras:
        if abs(m) > pico:
            pico = abs(m)
    if pico == 0:
        pico = 1.0
    escala = 0.85 * 32767 / pico  # el sonido más fuerte queda al 85 %

    datos = array.array("h")  # "h" = enteros de 16 bits
    for m in muestras:
        datos.append(int(m * escala))
    if sys.byteorder == "big":
        datos.byteswap()  # el formato .wav guarda los números al revés

    archivo = wave.open(ruta, "wb")
    archivo.setnchannels(1)
    archivo.setsampwidth(2)
    archivo.setframerate(FRECUENCIA)
    archivo.writeframes(datos.tobytes())
    archivo.close()


# ===========================================================================
# PARTE 3: reproductor de efectos
# ===========================================================================

class Sonidos:
    """Crea los .wav en segundo plano y los reproduce sin congelar la ventana."""

    def __init__(self):
        self.activo = True        # False cuando el jugador silencia con M
        self.rutas = {}           # nombre del efecto -> ruta del .wav
        self.terminado = False    # True cuando ya se crearon todos los .wav
        self.tipo_reproductor = None  # "winsound", "comando" o None (sin audio)
        self.programa = []            # por ejemplo ["afplay"] o ["aplay", "-q"]
        self.buscar_reproductor()

        # Crear los archivos en otro hilo, para que la ventana abra al instante
        hilo = threading.Thread(target=self.preparar_archivos, daemon=True)
        hilo.start()

    def preparar_archivos(self):
        try:
            os.makedirs(CARPETA_SONIDOS, exist_ok=True)
            for nombre in SONIDOS:
                ruta = os.path.join(CARPETA_SONIDOS, nombre + ".wav")
                if not os.path.exists(ruta):
                    crear_sonido = SONIDOS[nombre]
                    temporal = ruta + "." + str(os.getpid()) + ".tmp"
                    guardar_wav(temporal, crear_sonido())
                    os.replace(temporal, ruta)  # así nunca queda un .wav a medias
                self.rutas[nombre] = ruta
        except OSError:
            pass  # sin carpeta temporal: el juego sigue sin sonido
        self.terminado = True

    def buscar_reproductor(self):
        if sys.platform.startswith("win"):
            try:
                import winsound
                self.tipo_reproductor = "winsound"
                self.winsound = winsound
            except ImportError:
                self.tipo_reproductor = None
            return

        candidatos = []
        if sys.platform == "darwin":
            candidatos.append(["afplay"])
        candidatos.append(["paplay"])
        candidatos.append(["pw-play"])
        candidatos.append(["aplay", "-q"])
        candidatos.append(["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet"])

        for programa in candidatos:
            if shutil.which(programa[0]):
                self.tipo_reproductor = "comando"
                self.programa = programa
                return

    def hay_audio(self):
        return self.tipo_reproductor is not None

    def alternar(self):
        """Activa o desactiva el sonido. Devuelve el nuevo estado."""
        self.activo = not self.activo
        return self.activo

    def reproducir(self, nombre):
        if not self.activo or not self.hay_audio():
            return
        if nombre not in self.rutas:
            return  # todavía se está creando
        ruta = self.rutas[nombre]
        try:
            if self.tipo_reproductor == "winsound":
                w = self.winsound
                w.PlaySound(ruta, w.SND_FILENAME | w.SND_ASYNC | w.SND_NODEFAULT)
            else:
                subprocess.Popen(
                    self.programa + [ruta],
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
        except (OSError, RuntimeError):
            pass


# ===========================================================================
# PARTE 4: música de fondo (archivos que agrega el equipo)
# ===========================================================================

EXTENSIONES_MUSICA = [".mp3", ".wav", ".m4a", ".aiff", ".ogg"]


def buscar_musica(nombre):
    """Devuelve la ruta de 'nombre.mp3' (o .wav, .m4a...) o None si no existe."""
    carpetas = [CARPETA_PROYECTO, os.path.join(CARPETA_PROYECTO, "musica")]
    for carpeta in carpetas:
        for extension in EXTENSIONES_MUSICA:
            ruta = os.path.join(carpeta, nombre + extension)
            if os.path.isfile(ruta):
                return ruta
    return None


# Pequeño programa de terminal (sh) que hace de "guardián" de la canción:
# la reproduce y, cada 0.2 segundos, revisa si Python sigue abierto.
# Si Python se cerró de cualquier forma (Cmd+Q, cerrar la terminal, botón de
# detener del editor, un error), el guardián apaga la canción.
#   $1 = número de proceso de Python;  el resto = comando que reproduce la canción
GUARDIAN = """
padre=$1
shift
"$@" &
hijo=$!
trap 'kill $hijo 2>/dev/null; exit 0' TERM INT
while kill -0 $padre 2>/dev/null && kill -0 $hijo 2>/dev/null; do
    sleep 0.2
done
kill $hijo 2>/dev/null
"""


class Musica:
    """Reproduce UNA canción a la vez (en bucle o una sola vez) y se puede detener.

    - Windows: MCI de Windows (por ctypes); acepta mp3 y wav.
    - macOS: afplay.   Linux: ffplay o mpg123 (mp3), paplay/aplay (solo wav).
    """

    def __init__(self):
        self.ruta_actual = None   # canción que está sonando
        self.proceso = None       # programa que reproduce la canción
        self.numero_pista = 0     # cambia cada vez que se pone o se detiene una canción
        self.mci = None
        if sys.platform.startswith("win"):
            try:
                import ctypes
                self.mci = ctypes.windll.winmm.mciSendStringW
            except (ImportError, AttributeError, OSError):
                self.mci = None
        atexit.register(self.detener)  # que la música no siga sonando al cerrar Python

    def volumen(self):
        """VOLUMEN_MUSICA limitado entre 0 y 1."""
        return max(0.0, min(1.0, VOLUMEN_MUSICA))

    def comando_para(self, ruta):
        """Arma el comando de terminal que reproduce la canción, o None."""
        v = self.volumen()
        if sys.platform == "darwin":
            if shutil.which("afplay"):
                return ["afplay", "-v", "%.2f" % v, ruta]
            return None

        if shutil.which("ffplay"):
            return ["ffplay", "-nodisp", "-autoexit", "-loglevel", "quiet",
                    "-volume", str(int(v * 100)), ruta]
        if shutil.which("mpg123"):
            return ["mpg123", "-q", "-f", str(int(v * 32768)), ruta]
        if ruta.lower().endswith(".wav"):
            if shutil.which("paplay"):
                return ["paplay", "--volume=" + str(int(v * 65536)), ruta]
            if shutil.which("pw-play"):
                return ["pw-play", "--volume=" + "%.2f" % v, ruta]
            if shutil.which("aplay"):
                return ["aplay", "-q", ruta]  # aplay no permite cambiar el volumen
        return None

    def reproducir(self, ruta, repetir=True):
        """Detiene lo que suene y reproduce 'ruta'. Si ruta es None no hace nada."""
        self.detener()
        if ruta is None or not os.path.isfile(ruta):
            return
        self.ruta_actual = ruta

        if self.mci is not None:  # Windows
            self.mci('close bn_musica', None, 0, None)
            self.mci('open "' + ruta + '" type mpegvideo alias bn_musica', None, 0, None)
            volumen = int(self.volumen() * 1000)
            self.mci("setaudio bn_musica volume to " + str(volumen), None, 0, None)
            if repetir:
                self.mci("play bn_musica repeat", None, 0, None)
            else:
                self.mci("play bn_musica", None, 0, None)
            return

        comando = self.comando_para(ruta)
        if comando is None:
            return
        if shutil.which("sh"):
            # Envolver el comando con el guardián (ver GUARDIAN arriba)
            comando = ["sh", "-c", GUARDIAN, "guardian", str(os.getpid())] + comando
        # La canción corre en otro hilo para que no congele el juego
        hilo = threading.Thread(target=self.bucle, args=(comando, repetir, self.numero_pista),
                                daemon=True)
        hilo.start()

    def bucle(self, comando, repetir, numero):
        """Corre en otro hilo. Repite la canción mientras siga siendo la actual."""
        while numero == self.numero_pista:
            try:
                proceso = subprocess.Popen(
                    comando,
                    stdin=subprocess.DEVNULL,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
            except OSError:
                return
            if numero != self.numero_pista:  # la detuvieron justo ahora
                proceso.terminate()
                return
            self.proceso = proceso
            proceso.wait()  # esperar a que termine la canción
            if not repetir:
                return

    def detener(self):
        self.ruta_actual = None
        self.numero_pista = self.numero_pista + 1  # el hilo anterior deja de repetir
        if self.proceso is not None and self.proceso.poll() is None:
            try:
                self.proceso.terminate()
            except OSError:
                pass
        self.proceso = None
        if self.mci is not None:
            self.mci("stop bn_musica", None, 0, None)
            self.mci("close bn_musica", None, 0, None)


# Prueba: python sonidos.py
if __name__ == "__main__":
    efectos = Sonidos()
    while not efectos.terminado:
        time.sleep(0.1)
    if not efectos.hay_audio():
        print("No se encontró un reproductor de audio en este sistema.")
    print("Archivos en:", CARPETA_SONIDOS)
    for nombre in SONIDOS:
        print("Reproduciendo:", nombre)
        efectos.reproducir(nombre)
        time.sleep(1.8)

import random

PUERTO = 5555
TIEMPO_RONDA = 25
MAX_INTENTOS = 4
VALOR_INICIAL = 100
PENALIZACION_ERROR = 25
COSTO_PISTA_TEXTO = 10
COSTO_PISTA_LETRA = 15

RNG = random.SystemRandom()

EMOTES = [
    {"id": "risa", "texto": "malo", "color": "#D97706", "bg": "#FEF3C7"},
    {"id": "lloro", "texto": "suerte", "color": "#2563EB", "bg": "#DBEAFE"},
    {"id": "enojo", "texto": "ops", "color": "#DC2626", "bg": "#FEE2E2"},
    {"id": "pulgar", "texto": "buuu", "color": "#059669", "bg": "#D1FAE5"},
    {"id": "sorpresa", "texto": "Ok", "color": "#7C3AED", "bg": "#EDE9FE"},
    {"id": "fuego", "texto": "dificil", "color": "#EA580C", "bg": "#FFEDD5"},
]

NIVELES = {
    1: {
        "titulo": "Nivel 1 · Comida rápida",
        "items": [
            {
                "palabra": "HAMBURGUESA",
                "pistas": [
                    "Carne redonda a la parrilla servida dentro de un pan.",
                    "Suele llevar queso cheddar, lechuga, tomate y salsa."
                ]
            },
            {
                "palabra": "PIZZA",
                "pistas": [
                    "Masa horneada de origen italiano con forma circular.",
                    "Lleva salsa de tomate, queso derretido y pepperoni."
                ]
            },
            {
                "palabra": "TACOS",
                "pistas": [
                    "Platillo tradicional mexicano hecho con tortilla doblada.",
                    "Se rellena con carne asada, cilantro, cebolla y limón."
                ]
            },
            {
                "palabra": "HOTDOG",
                "pistas": [
                    "Pan alargado muy popular en puestos callejeros y estadios.",
                    "Lleva una salchicha caliente con kétchup y mostaza."
                ]
            },
            {
                "palabra": "NUGGETS",
                "pistas": [
                    "Bocados pequeños y crujientes hechos de pollo.",
                    "Son dorados por fuera y se comen mojados en salsas."
                ]
            }
        ]
    },
    2: {
        "titulo": "Nivel 2 · Utensilios de cocina",
        "items": [
            {
                "palabra": "SARTEN",
                "pistas": [
                    "Recipiente metálico plano con mango largo para la estufa.",
                    "Se usa para freír huevos, carnes o saltear verduras."
                ]
            },
            {
                "palabra": "CUCHILLO",
                "pistas": [
                    "Herramienta manual con mango y hoja metálica afilada.",
                    "Sirve para cortar, picar o rebanar alimentos."
                ]
            },
            {
                "palabra": "TENEDOR",
                "pistas": [
                    "Cubierto de mesa con mango y varias puntas metálicas.",
                    "Se usa para pinchar y llevar comida sólida a la boca."
                ]
            },
            {
                "palabra": "LICUADORA",
                "pistas": [
                    "Electrodoméstico con vaso alto y cuchillas en el fondo.",
                    "Tritura frutas y líquidos para hacer batidos o jugos."
                ]
            },
            {
                "palabra": "COLADOR",
                "pistas": [
                    "Utensilio con malla o muchos agujeros pequeños.",
                    "Separa líquidos de sólidos, como al escurrir pasta."
                ]
            }
        ]
    },
    3: {
        "titulo": "Nivel 3 · Animales",
        "items": [
            {
                "palabra": "ELEFANTE",
                "pistas": [
                    "El mamífero terrestre más grande del planeta.",
                    "Tiene orejas enormes, colmillos de marfil y una larga trompa."
                ]
            },
            {
                "palabra": "COCODRILO",
                "pistas": [
                    "Reptil semiacuático grande con piel escamosa y dura.",
                    "Vive en ríos y pantanos, y tiene una mandíbula muy poderosa."
                ]
            },
            {
                "palabra": "PINGUINO",
                "pistas": [
                    "Ave marina que no puede volar, vestida de blanco y negro.",
                    "Nada a gran velocidad y vive en zonas muy frías como la Antártida."
                ]
            },
            {
                "palabra": "TIBURON",
                "pistas": [
                    "Depredador marino con esqueleto de cartílago y aleta dorsal.",
                    "Tiene varias filas de dientes afilados y un olfato increíble."
                ]
            },
            {
                "palabra": "CAMALEON",
                "pistas": [
                    "Reptil pequeño famoso por cambiar el color de su piel.",
                    "Mueve sus ojos por separado y caza insectos con su lengua larga."
                ]
            }
        ]
    }
}


def normalizar_texto(texto):
    reemplazos = str.maketrans("ÁÉÍÓÚÜ", "AEIOUU")
    return texto.strip().upper().translate(reemplazos)


def crear_pista_inicial(palabra):
    largo = len(palabra)
    cantidad = 3 if largo >= 9 else 2
    visibles = set(RNG.sample(range(largo), min(cantidad, largo)))
    return [letra if i in visibles else "_" for i, letra in enumerate(palabra)]


class LogicaJuego:
    def __init__(self, modo="solo"):
        self.modo = modo
        self.puntos_host = 0
        self.puntos_cliente = 0
        self.nivel_actual = 1
        self.idx_host = 0
        self.idx_cliente = 0
        self.mazos_host = {}
        self.mazos_cliente = {}
        self.turno_de = "solo" if modo == "solo" else "host"

        self.palabra_actual = ""
        self.pista_actual = []
        self.pistas_disponibles = []
        self.pistas_usadas = []
        self.intentos = MAX_INTENTOS
        self.valor_palabra = VALOR_INICIAL

    def preparar_mazos(self):
        self.mazos_host = {}
        self.mazos_cliente = {}
        for nivel, info in NIVELES.items():
            lista_a = list(info["items"])
            lista_b = list(info["items"])
            RNG.shuffle(lista_a)
            RNG.shuffle(lista_b)

            intentos_mezcla = 0
            while any(a["palabra"] == b["palabra"] for a, b in zip(lista_a, lista_b)) and intentos_mezcla < 25:
                RNG.shuffle(lista_b)
                intentos_mezcla += 1

            self.mazos_host[nivel] = lista_a
            self.mazos_cliente[nivel] = lista_b

    def iniciar_partida(self):
        self.puntos_host = 0
        self.puntos_cliente = 0
        self.nivel_actual = 1
        self.idx_host = 0
        self.idx_cliente = 0
        self.turno_de = "solo" if self.modo == "solo" else RNG.choice(["host", "cliente"])
        self.preparar_mazos()

    def preparar_siguiente_ronda(self):
        if self.nivel_actual > 3:
            return False

        if self.modo == "solo" or self.turno_de == "host":
            idx = self.idx_host
            mazo = self.mazos_host
        else:
            idx = self.idx_cliente
            mazo = self.mazos_cliente

        item = mazo[self.nivel_actual][idx]
        self.palabra_actual = item["palabra"]
        self.pistas_disponibles = list(item["pistas"])
        self.pistas_usadas = []
        self.pista_actual = crear_pista_inicial(self.palabra_actual)
        self.intentos = MAX_INTENTOS
        self.valor_palabra = VALOR_INICIAL
        return True

    def obtener_info_ronda(self):
        idx = self.idx_host if (self.modo == "solo" or self.turno_de == "host") else self.idx_cliente
        return {
            "titulo_nivel": NIVELES[self.nivel_actual]["titulo"],
            "progreso": f"Palabra {idx + 1} de 5",
            "pista": list(self.pista_actual),
            "pistas_usadas": list(self.pistas_usadas),
            "intentos": self.intentos,
            "valor": self.valor_palabra,
            "turno_de": self.turno_de,
            "puntos_host": self.puntos_host,
            "puntos_cliente": self.puntos_cliente,
        }

    def desbloquear_pista_texto(self):
        idx = len(self.pistas_usadas)
        if idx >= len(self.pistas_disponibles) or self.valor_palabra <= COSTO_PISTA_TEXTO:
            return False
        self.pistas_usadas.append(self.pistas_disponibles[idx])
        self.valor_palabra = max(10, self.valor_palabra - COSTO_PISTA_TEXTO)
        return True

    def revelar_letra(self):
        ocultas = [i for i, c in enumerate(self.pista_actual) if c == "_"]
        if not ocultas or self.valor_palabra <= COSTO_PISTA_LETRA:
            return None
        idx = RNG.choice(ocultas)
        self.pista_actual[idx] = self.palabra_actual[idx]
        self.valor_palabra = max(10, self.valor_palabra - COSTO_PISTA_LETRA)
        return idx

    def evaluar_intento(self, intento_crudo):
        intento = normalizar_texto(intento_crudo)
        if not intento:
            return {"estado": "vacio"}

        if intento == self.palabra_actual:
            return {
                "estado": "acierto",
                "intento": intento,
                "ganados": self.valor_palabra,
                "palabra": self.palabra_actual,
            }

        self.intentos -= 1
        self.valor_palabra = max(0, self.valor_palabra - PENALIZACION_ERROR)

        if self.intentos <= 0:
            return {
                "estado": "sin_intentos",
                "intento": intento,
                "palabra": self.palabra_actual,
            }

        return {
            "estado": "fallo",
            "intento": intento,
            "intentos": self.intentos,
            "valor": self.valor_palabra,
        }

    def registrar_fin_ronda(self, puntos_ganados=0):
        if self.modo == "solo":
            self.puntos_host += puntos_ganados
            self.idx_host += 1
            if self.idx_host >= 5:
                self.idx_host = 0
                self.nivel_actual += 1
            return

        if self.turno_de == "host":
            self.puntos_host += puntos_ganados
            self.idx_host += 1
            self.turno_de = "cliente"
        else:
            self.puntos_cliente += puntos_ganados
            self.idx_cliente += 1
            self.turno_de = "host"

        if self.idx_host >= 5 and self.idx_cliente >= 5:
            self.idx_host = 0
            self.idx_cliente = 0
            self.nivel_actual += 1

    def obtener_resumen_final(self, nombre_host, nombre_cliente="Amigo"):
        if self.modo == "solo":
            return (
                "Partida terminada",
                f"Buen trabajo, {nombre_host}",
                f"Hiciste {self.puntos_host} de 1500 puntos",
            )

        if self.puntos_host > self.puntos_cliente:
            titulo = f"Ganó {nombre_host}"
        elif self.puntos_cliente > self.puntos_host:
            titulo = f"Ganó {nombre_cliente}"
        else:
            titulo = "Quedaron empatados"

        detalle = f"{nombre_host}: {self.puntos_host} pts   ·   {nombre_cliente}: {self.puntos_cliente} pts"
        return titulo, "Terminaron los 3 niveles", detalle

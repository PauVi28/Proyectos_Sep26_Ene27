"""Reglas de Blackjack y compatibilidad con modos de consola."""
import random
PUERTO = 5000
TIMEOUT_CONEXION = 60
TIMEOUT_JUGADA = 120
MAX_INVALIDAS = 3
PALOS = '♠♥♦♣'
VALORES = ['A','2','3','4','5','6','7','8','9','10','J','Q','K']
NOMBRES = {'J1':'Jugador 1','J2':'Jugador 2','CASA':'la Casa'}

def nuevo_mazo():
    mazo = [v+p for p in PALOS for v in VALORES]
    random.shuffle(mazo)
    return mazo

def puntaje(mano):
    total = ases = 0
    for carta in mano:
        if carta == '??':
            continue
        v = carta[:-1]
        if v == 'A':
            total += 11; ases += 1
        elif v in ('J','Q','K'):
            total += 10
        else:
            total += int(v)
    while total > 21 and ases:
        total -= 10; ases -= 1
    return total

def resolver(p1,p2,pc):
    candidatos = {k:v for k,v in {'J1':p1,'J2':p2,'CASA':pc}.items() if v <= 21}
    if not candidatos:
        return 'EMPATE'
    mejor = max(candidatos.values())
    ganadores = [k for k,v in candidatos.items() if v == mejor]
    return ganadores[0] if len(ganadores)==1 else 'EMPATE'

def mostrar_mano(mano,p,casa_visible):
    print(f'Casa: {casa_visible} ?? | Tu mano: {" ".join(mano)} [{p}]')

def mostrar_resultado(res):
    print('Casa:', ' '.join(res['casa']), res['puntajes'])
    print('Ganador:', NOMBRES.get(res['ganador'], 'Empate'))

def leer_jugada(max_intentos=None):
    for _ in range(max_intentos or 999999):
        r = input('[H] Pedir / [S] Plantarse: ').strip().upper()
        if r in ('H','HIT'): return 'HIT'
        if r in ('S','STAND'): return 'STAND'
        print('Entrada inválida')
    return 'STAND'

def pedir_si_no(msg):
    while True:
        r=input(msg).strip().lower()
        if r in ('s','si','sí'): return True
        if r in ('n','no'): return False

class Local:
    remoto = False
    def __init__(self,nombre): self.nombre=nombre
    def mostrar(self,mano,casa_visible,tu_turno):
        print('\n'+self.nombre); mostrar_mano(mano,puntaje(mano),casa_visible)
    def pedir_jugada(self,mano,casa_visible):
        self.mostrar(mano,casa_visible,True)
        return leer_jugada(MAX_INVALIDAS)
    def quiere_otra(self): return pedir_si_no(self.nombre+': ¿Otra ronda? [s/n]: ')

def turno(j,mano,casa,mazo):
    try:
        while puntaje(mano)<21:
            if j.pedir_jugada(mano,casa[0])=='STAND': return 'ok'
            mano.append(mazo.pop())
        j.mostrar(mano,casa[0],False)
    except (TimeoutError,ConnectionError): return 'abandono'
    return 'bust' if puntaje(mano)>21 else 'ok'

def jugar_ronda(j1,j2):
    mazo=nuevo_mazo(); m1=[mazo.pop(),mazo.pop()]; m2=[mazo.pop(),mazo.pop()]; casa=[mazo.pop(),mazo.pop()]
    if j2.remoto: j2.mostrar(m2,casa[0],False)
    r1=turno(j1,m1,casa,mazo)
    if r1=='abandono': return False
    r2=turno(j2,m2,casa,mazo)
    if r2=='abandono': return False
    if puntaje(m1)<=21 or puntaje(m2)<=21:
        while puntaje(casa)<17: casa.append(mazo.pop())
    res={'ganador':resolver(puntaje(m1),puntaje(m2),puntaje(casa)), 'motivo':'', 'casa':casa,
         'j1_mano':m1,'j2_mano':m2,'puntajes':{'J1':puntaje(m1),'J2':puntaje(m2),'CASA':puntaje(casa)}}
    mostrar_resultado(res)
    if j2.remoto: j2.fin_ronda(res)
    return True

def jugar(j1,j2):
    while jugar_ronda(j1,j2):
        if not (j1.quiere_otra() and j2.quiere_otra()): break

"""Interfaz Tkinter para los dos jugadores conectados por TCP."""
import queue
import socket
import threading
import tkinter as tk
from tkinter import messagebox
from game_logic import PUERTO, nuevo_mazo, puntaje, resolver
from server import Conexion

FONDO='#14452f'; MESA='#1b5e3f'

def dibujar_carta(parent,carta,ancho=54,alto=76):
    cv=tk.Canvas(parent,width=ancho,height=alto,bg=MESA,highlightthickness=0)
    if carta=='??':
        cv.create_rectangle(2,2,ancho-2,alto-2,fill='#1d3557',outline='white',width=2)
        cv.create_text(ancho//2,alto//2,text='??',fill='white',font=('Arial',12,'bold'))
    else:
        valor,palo=carta[:-1],carta[-1]
        color='#c1121f' if palo in '♥♦' else '#111827'
        cv.create_rectangle(2,2,ancho-2,alto-2,fill='white',outline='#d8dee9',width=2)
        cv.create_text(11,13,text=valor,fill=color,font=('Arial',9,'bold'))
        cv.create_text(11,25,text=palo,fill=color,font=('Arial',9,'bold'))
        cv.create_text(ancho//2,alto//2+3,text=palo,fill=color,font=('Arial',18,'bold'))
        cv.create_text(ancho-11,alto-13,text=valor,fill=color,font=('Arial',9,'bold'))
    return cv

class VentanaBlackjack:
    def __init__(self,root,jugador):
        self.root=root; self.jugador=jugador; self.cerrando=False
        self.eventos=queue.Queue(); self.respuestas=queue.Queue(); self.emojis_salientes=queue.Queue()
        root.title(f'Blackjack LAN - Jugador {jugador}')
        root.geometry('800x690'); root.minsize(680,600); root.configure(bg=FONDO)
        tk.Label(root,text='♠ ♥ BLACKJACK ♦ ♣',font=('Arial',18,'bold'),bg=FONDO,fg='white').pack(pady=(10,2))
        self.info=tk.Label(root,text='Iniciando...',bg=FONDO,fg='#d8f3dc',font=('Arial',10))
        self.info.pack(pady=2)
        casa=tk.LabelFrame(root,text='La Casa',bg=MESA,fg='white',padx=10,pady=6)
        casa.pack(fill='x',padx=20,pady=5)
        self.casa_info=tk.Label(casa,text='Cartas (segunda oculta)',bg=MESA,fg='#fff3b0')
        self.casa_info.pack(anchor='w')
        self.casa_cartas=tk.Frame(casa,bg=MESA); self.casa_cartas.pack(anchor='w')
        jugadores=tk.Frame(root,bg=FONDO); jugadores.pack(fill='x',padx=20,pady=5)
        jugadores.columnconfigure(0,weight=1); jugadores.columnconfigure(1,weight=1)
        self.paneles={}; self.cartas={}; self.puntos={}
        for i,k in enumerate(('J1','J2')):
            f=tk.LabelFrame(jugadores,text=f'Jugador {i+1}',bg=MESA,fg='white',padx=10,pady=6,
                            highlightthickness=2,highlightbackground='#2d6a4f')
            f.grid(row=0,column=i,sticky='nsew',padx=6)
            self.paneles[k]=f
            self.cartas[k]=tk.Frame(f,bg=MESA); self.cartas[k].pack(anchor='w')
            self.puntos[k]=tk.Label(f,text='Puntaje: 0',bg=MESA,fg='#b7e4c7',font=('Arial',11,'bold'))
            self.puntos[k].pack(anchor='w',pady=(6,0))
        self.estado=tk.Label(root,text='Esperando conexión...',font=('Arial',11,'bold'),bg=FONDO,fg='#ffd166',wraplength=680)
        self.estado.pack(pady=8)
        # Cartel de resultado estilo videojuego, visible en ambas ventanas.
        self.cartel=tk.Frame(root,bg='#123524',highlightthickness=3,highlightbackground='#ffd166')
        self.cartel_titulo=tk.Label(self.cartel,text='',font=('Arial',23,'bold'),bg='#123524',fg='white')
        self.cartel_titulo.pack(padx=16,pady=(8,2))
        self.cartel_detalle=tk.Label(self.cartel,text='',font=('Arial',11,'bold'),bg='#123524',fg='white',wraplength=660)
        self.cartel_detalle.pack(padx=12,pady=(0,8))
        acciones=tk.Frame(root,bg=FONDO); acciones.pack(pady=5)
        self.hit=tk.Button(acciones,text='⬇ Pedir carta (H)',width=18,bg='#2a9d8f',fg='white',state='disabled',
                           command=lambda:self.responder('JUGADA','HIT'))
        self.hit.grid(row=0,column=0,padx=8)
        self.stand=tk.Button(acciones,text='➔ Plantarse (S)',width=18,bg='#e76f51',fg='white',state='disabled',
                             command=lambda:self.responder('JUGADA','STAND'))
        self.stand.grid(row=0,column=1,padx=8)
        ronda=tk.Frame(root,bg=FONDO); ronda.pack(pady=5)
        self.otra=tk.Button(ronda,text='↻ Otra ronda (R)',width=18,bg='#f4a261',state='disabled',
                            command=lambda:self.responder('CONTROL','OTRA_RONDA'))
        self.otra.grid(row=0,column=0,padx=8)
        self.salir=tk.Button(ronda,text='✖ Salir',width=14,bg='#adb5bd',state='disabled',
                             command=lambda:self.responder('CONTROL','SALIR'))
        self.salir.grid(row=0,column=1,padx=8)
        # Reacciones disponibles en cualquier momento, incluso fuera del turno.
        reacciones=tk.Frame(root,bg=FONDO)
        reacciones.pack(pady=5)
        tk.Label(reacciones,text='Enviar reacción:',bg=FONDO,fg='white').pack(side='left',padx=6)
        for emoji in ('😀','😂','😎','😮','👏','🔥','❤️','😢'):
            tk.Button(reacciones,text=emoji,font=('Arial',14),width=3,
                      command=lambda e=emoji:self.enviar_emoji(e)).pack(side='left',padx=2)
        self.reaccion=tk.Label(root,text='Reacciones: esperando...',bg=FONDO,fg='#fff3b0',
                               font=('Arial',11,'bold'),wraplength=700)
        self.reaccion.pack(pady=3)
        root.bind('<KeyPress-h>',lambda e:self.hit.invoke() if self.hit['state']=='normal' else None)
        root.bind('<KeyPress-s>',lambda e:self.stand.invoke() if self.stand['state']=='normal' else None)
        root.bind('<KeyPress-r>',lambda e:self.otra.invoke() if self.otra['state']=='normal' else None)
        root.protocol('WM_DELETE_WINDOW',self.cerrar)
        root.after(50,self.procesar)

    def post(self,tipo,**datos): self.eventos.put((tipo,datos))
    def enviar_emoji(self,emoji):
        if not self.cerrando:
            self.emojis_salientes.put(emoji)
            self.reaccion.config(text=f'Tú enviaste {emoji}')

    def responder(self,tipo,accion):
        self.hit.config(state='disabled'); self.stand.config(state='disabled')
        self.otra.config(state='disabled'); self.salir.config(state='disabled')
        self.respuestas.put({'tipo':tipo,'accion':accion})
    def esperar(self,tipo):
        while not self.cerrando:
            try: msg=self.respuestas.get(timeout=.2)
            except queue.Empty: continue
            if msg['tipo']==tipo: return msg['accion']
        raise ConnectionError('Ventana cerrada')
    def render(self,contenedor,cartas):
        for w in contenedor.winfo_children(): w.destroy()
        for carta in cartas:
            dibujar_carta(contenedor,carta).pack(side='left',padx=(0,5))
    def procesar(self):
        if self.cerrando: return
        try:
            while True:
                tipo,d=self.eventos.get_nowait()
                if tipo=='info': self.info.config(text=d['texto'])
                elif tipo=='estado':
                    if not d.get('final'): self.cartel.pack_forget()
                    self.render(self.casa_cartas,d['casa_cartas'])
                    self.casa_info.config(text='Cartas finales de la Casa' if d.get('final') else 'Cartas (segunda oculta)')
                    for k in ('J1','J2'):
                        mano=d.get(k,[])
                        self.render(self.cartas[k],mano)
                        puntos=puntaje(mano)
                        texto='Puntaje: ?' if '??' in mano else f'Puntaje: {puntos}'
                        self.puntos[k].config(text=texto,fg='#ff6b6b' if puntos>21 else '#b7e4c7')
                        activo=d.get('activo')==k
                        self.paneles[k].config(text=('➤ ' if activo else '')+('Jugador 1' if k=='J1' else 'Jugador 2'),
                                               highlightbackground='#ffd166' if activo else '#2d6a4f')
                    self.estado.config(text=d.get('mensaje',''))
                elif tipo=='turno':
                    self.hit.config(state='normal'); self.stand.config(state='normal')
                    self.estado.config(text='➤ Tu turno: pide carta o plántate.')
                elif tipo=='emoji':
                    self.reaccion.config(text=f"Jugador {d['jugador']} te envió {d['emoji']}")
                elif tipo=='resultado':
                    ganador=d['ganador']
                    if ganador=='EMPATE':
                        titulo='🤝 ¡EMPATE!'; color='#f4a261'; fondo='#594017'
                    elif ganador=='CASA':
                        titulo='💀 ¡LA CASA GANA!'; color='#ff5555'; fondo='#651c27'
                    elif ganador==('J1' if self.jugador=='1' else 'J2'):
                        titulo='🏆 ¡VICTORIA!'; color='#70e89c'; fondo='#174b34'
                    else:
                        titulo='❌ ¡DERROTA!'; color='#ff5555'; fondo='#651c27'
                    p=d['puntajes']
                    detalle=f"Jugador 1: {p['J1']}  |  Jugador 2: {p['J2']}  |  Casa: {p['CASA']}"
                    self.cartel.config(bg=fondo,highlightbackground=color)
                    self.cartel_titulo.config(text=titulo,bg=fondo,fg=color)
                    self.cartel_detalle.config(text=detalle,bg=fondo)
                    self.cartel.pack(fill='x',padx=35,pady=(2,5),before=self.otra.master)
                elif tipo=='ronda':
                    self.otra.config(state='normal'); self.salir.config(state='normal')
                    self.estado.config(text='¿Quieres jugar otra ronda?')
                elif tipo=='fin':
                    for b in (self.hit,self.stand,self.otra,self.salir): b.config(state='disabled')
                    self.estado.config(text=d.get('mensaje','Partida finalizada.'))
                elif tipo=='error':
                    self.estado.config(text=d['mensaje'])
                    messagebox.showwarning('Blackjack',d['mensaje'])
        except queue.Empty: pass
        if not self.cerrando: self.root.after(50,self.procesar)
    def cerrar(self):
        self.cerrando=True
        self.root.destroy()

def _estado(m1,m2,casa,activo=None,final=False,mensaje=''):
    # Durante la ronda solo se revelan las cartas propias; el rival permanece oculto.
    return {'tipo':'ESTADO','j1_mano':list(m1),'j2_mano':list(m2),
            'casa_cartas':list(casa) if final else [casa[0],'??'],
            'activo':activo,'final':final,'mensaje':mensaje}

def _vista(msg,jugador):
    resultado=dict(msg)
    if not msg.get('final'):
        rival='j2_mano' if jugador=='J1' else 'j1_mano'
        resultado[rival]=['??']*len(msg[rival])
    return resultado

def _publicar(app,msg):
    app.post('estado',J1=msg['j1_mano'],J2=msg['j2_mano'],casa_cartas=msg['casa_cartas'],
             activo=msg.get('activo'),final=msg.get('final',False),mensaje=msg.get('mensaje',''))

EMOJIS = ('😀','😂','😎','😮','👏','🔥','❤️','😢')

class CanalGUI:
    """Un lector independiente para recibir emojis incluso durante un turno local."""
    def __init__(self,conn,app,otro):
        self.conn=conn; self.app=app; self.otro=otro
        self.entrantes=queue.Queue(); self.candado=threading.Lock()
        self.activo=True
        threading.Thread(target=self._leer,daemon=True).start()
        threading.Thread(target=self._enviar_emojis,daemon=True).start()
    def enviar(self,msg):
        with self.candado: self.conn.enviar(msg)
    def _leer(self):
        try:
            while self.activo and not self.app.cerrando:
                msg=self.conn.recibir()
                if msg.get('tipo')=='EMOJI':
                    emoji=msg.get('emoji')
                    if emoji in EMOJIS:
                        self.app.post('emoji',jugador=self.otro,emoji=emoji)
                else:
                    self.entrantes.put(msg)
        except (OSError,ConnectionError,TimeoutError,ValueError) as e:
            self.entrantes.put({'tipo':'DESCONEXION','mensaje':str(e)})
    def _enviar_emojis(self):
        while self.activo and not self.app.cerrando:
            try: emoji=self.app.emojis_salientes.get(timeout=.2)
            except queue.Empty: continue
            if emoji in EMOJIS:
                try: self.enviar({'tipo':'EMOJI','emoji':emoji})
                except ConnectionError: break
    def recibir(self,timeout=None):
        try: msg=self.entrantes.get(timeout=timeout)
        except queue.Empty as e: raise TimeoutError('Tiempo de espera agotado.') from e
        if msg.get('tipo')=='DESCONEXION': raise ConnectionError(msg['mensaje'])
        return msg
    def cerrar(self):
        self.activo=False
        self.conn.cerrar()

def ejecutar_servidor_gui(root,puerto=PUERTO):
    app=VentanaBlackjack(root,'1')
    app.post('info',texto=f'Servidor 192.168.50.10 | Puerto {puerto}')
    def worker():
        srv=None; conn=None
        try:
            srv=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            srv.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1)
            srv.bind(('0.0.0.0',puerto)); srv.listen(1); srv.settimeout(.5)
            app.post('info',texto=f'Esperando cliente en 192.168.50.10:{puerto}...')
            while not app.cerrando:
                try: sock,addr=srv.accept(); break
                except socket.timeout: continue
            else: return
            conn=Conexion(sock)
            conn.enviar({'tipo':'CONEXION_OK'})
            conn=CanalGUI(conn,app,'2')
            app.post('info',texto=f'Cliente conectado: {addr[0]}')
            while not app.cerrando:
                mazo=nuevo_mazo(); m1=[mazo.pop(),mazo.pop()]; m2=[mazo.pop(),mazo.pop()]; casa=[mazo.pop(),mazo.pop()]
                def actualizar(activo=None,mensaje=''):
                    msg=_estado(m1,m2,casa,activo,mensaje=mensaje)
                    _publicar(app,_vista(msg,'J1'))
                    conn.enviar(_vista(msg,'J2'))
                actualizar('J1','Turno del Jugador 1')
                for jugador,mano in [('J1',m1),('J2',m2)]:
                    while puntaje(mano)<21:
                        actualizar(jugador,f'Turno del {"Jugador 1" if jugador=="J1" else "Jugador 2"}')
                        if jugador=='J1':
                            app.post('turno')
                            accion=app.esperar('JUGADA')
                        else:
                            msg=conn.recibir(180)
                            if msg.get('tipo')!='JUGADA' or msg.get('accion') not in ('HIT','STAND'):
                                conn.enviar({'tipo':'ERROR','motivo':'JUGADA_INVALIDA','reintentar':True})
                                continue
                            accion=msg['accion']
                        if accion=='STAND': break
                        mano.append(mazo.pop())
                        actualizar(None,'Carta recibida')
                if puntaje(m1)<=21 or puntaje(m2)<=21:
                    while puntaje(casa)<17: casa.append(mazo.pop())
                p1,p2,pc=puntaje(m1),puntaje(m2),puntaje(casa)
                ganador=resolver(p1,p2,pc)
                etiqueta={'J1':'Jugador 1','J2':'Jugador 2','CASA':'la Casa','EMPATE':'Empate'}[ganador]
                resultado=_estado(m1,m2,casa,final=True,mensaje=f'Resultado: {etiqueta} | J1: {p1} - J2: {p2} - Casa: {pc}')
                _publicar(app,resultado)
                app.post('resultado',ganador=ganador,puntajes={'J1':p1,'J2':p2,'CASA':pc})
                conn.enviar({'tipo':'FIN_RONDA',**resultado,'ganador':ganador,
                             'puntajes':{'J1':p1,'J2':p2,'CASA':pc},'casa':casa,'motivo':''})
                app.post('ronda')
                otra1=app.esperar('CONTROL')=='OTRA_RONDA'
                # El cliente ya puede elegir mientras el servidor decide.
                otra2=conn.recibir(180)
                if otra2.get('tipo')!='CONTROL' or otra2.get('accion')!='OTRA_RONDA' or not otra1:
                    conn.enviar({'tipo':'FIN_PARTIDA','mensaje':'Uno de los jugadores terminó la partida.'})
                    break
                conn.enviar({'tipo':'SIGUIENTE_RONDA'})
            app.post('fin',mensaje='Partida finalizada.')
        except (OSError,ConnectionError,TimeoutError,ValueError) as e:
            if not app.cerrando: app.post('error',mensaje=str(e))
            app.post('fin',mensaje='Servidor detenido.')
        finally:
            if conn: conn.cerrar()
            if srv: srv.close()
    threading.Thread(target=worker,daemon=True).start()
    return app

def ejecutar_cliente_gui(root,host,puerto=PUERTO):
    app=VentanaBlackjack(root,'2')
    app.post('info',texto=f'Conectando a {host}:{puerto}...')
    def worker():
        conn=None
        try:
            conn=Conexion(socket.create_connection((host,puerto),timeout=10))
            if conn.recibir().get('tipo')!='CONEXION_OK': raise ConnectionError('Respuesta inesperada del servidor')
            conn=CanalGUI(conn,app,'1')
            app.post('info',texto=f'Conectado a {host}:{puerto}')
            while not app.cerrando:
                msg=conn.recibir()
                tipo=msg.get('tipo')
                if tipo=='ESTADO':
                    _publicar(app,msg)
                    if msg.get('activo')=='J2':
                        app.post('turno')
                        accion=app.esperar('JUGADA')
                        conn.enviar({'tipo':'JUGADA','accion':accion})
                elif tipo=='ERROR':
                    app.post('error',mensaje='Jugada inválida, vuelve a intentarlo.')
                    if msg.get('reintentar'):
                        app.post('turno')
                        conn.enviar({'tipo':'JUGADA','accion':app.esperar('JUGADA')})
                elif tipo=='FIN_RONDA':
                    _publicar(app,msg)
                    app.post('resultado',ganador=msg['ganador'],puntajes=msg['puntajes'])
                    app.post('ronda')
                    accion=app.esperar('CONTROL')
                    conn.enviar({'tipo':'CONTROL','accion':accion})
                    if accion=='SALIR': break
                    app.post('info',texto='Esperando confirmación de nueva ronda...')
                elif tipo=='SIGUIENTE_RONDA':
                    app.post('info',texto='Nueva ronda iniciada')
                elif tipo=='FIN_PARTIDA':
                    app.post('fin',mensaje=msg.get('mensaje','Partida finalizada.'))
                    break
        except (OSError,ConnectionError,TimeoutError,ValueError) as e:
            if not app.cerrando: app.post('error',mensaje=f'Conexión finalizada: {e}')
        finally:
            if conn: conn.cerrar()
            app.post('fin',mensaje='Partida finalizada.')
    threading.Thread(target=worker,daemon=True).start()
    return app

def ejecutar_partida_local_gui(root):
    raise NotImplementedError('Usa gui-servidor y gui-cliente para jugar en dos máquinas.')

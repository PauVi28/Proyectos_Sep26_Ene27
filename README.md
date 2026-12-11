# Blackjack con interfaz gráfica en ambas máquinas

Proyecto de Eduardo Tituaña, Gabriel Díaz y Stalyn Ojeda.

Copia **esta carpeta completa** en las dos máquinas virtuales Windows (Python 3 con Tkinter).

## Servidor, IP 192.168.50.10

Abre PowerShell en la carpeta y ejecuta:

```powershell
py juego.py gui-servidor 5000
```

## Cliente, IP 192.168.50.11

Abre PowerShell en la carpeta y ejecuta:

```powershell
py juego.py gui-cliente 192.168.50.10 5000
```

El servidor debe estar abierto primero. Si falla la conexión, desde el cliente prueba `ping 192.168.50.10` y `Test-NetConnection 192.168.50.10 -Port 5000`.

En el servidor, para permitir el puerto en el firewall de Windows (PowerShell como administrador):

```powershell
New-NetFirewallRule -DisplayName "Blackjack TCP 5000" -Direction Inbound -Protocol TCP -LocalPort 5000 -Action Allow
```

**Importante:** El modo gráfico usa un protocolo de estado extendido. Para jugar con GUI en ambos equipos, ejecuta esta misma versión del proyecto en ambas máquinas. No mezcles `gui-servidor` con el cliente de consola ni con archivos antiguos.

Las cartas del rival se ocultan hasta el final de la ronda. Cada ventana permite jugar solo cuando corresponde su turno. La Casa juega automáticamente.

## Reacciones con emojis (ambos jugadores)

Durante la conexión, en las dos interfaces hay botones 😀 😂 😎 😮 👏 🔥 ❤️ 😢.
Haz clic en cualquier momento, incluso si no es tu turno. La reacción aparece
con el número del remitente en la pantalla del otro jugador. No interrumpe
las jugadas ni el resultado. Se requiere esta versión actualizada en ambas VM.

All Rights Reserved 2026.

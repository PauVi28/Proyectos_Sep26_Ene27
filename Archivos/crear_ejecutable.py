"""crear_ejecutable.py

Convierte el juego en un programa que se abre con doble clic, sin necesidad de
tener Python instalado. Hay que ejecutarlo en el sistema donde se quiere usar el
programa (en Windows genera un .exe; en Mac, una app; en Linux, un binario).

    pip install pyinstaller
    python crear_ejecutable.py

El resultado queda en la carpeta dist/ (BatallaNaval.exe en Windows).
"""

import os
import subprocess
import sys

CARPETA = os.path.dirname(os.path.abspath(__file__))
SEPARADOR = os.pathsep  # ";" en Windows, ":" en Mac y Linux

comando = [sys.executable, "-m", "PyInstaller", "--noconfirm", "--clean", "--onefile", "--windowed",
           "--name", "BatallaNaval", "--distpath", os.path.join(CARPETA, "dist"),
           "--workpath", os.path.join(CARPETA, "build"), "--specpath", os.path.join(CARPETA, "build")]
for musica in ["musica_menu.mp3", "musica_batalla.mp3"]:
    ruta = os.path.join(CARPETA, musica)
    if os.path.isfile(ruta):
        comando += ["--add-data", ruta + SEPARADOR + "."]
    else:
        print("Aviso: no se encontró " + musica + " (el programa irá sin esa música).")
comando.append(os.path.join(CARPETA, "juego.py"))

print("Creando el ejecutable... (puede tardar un minuto)")
if subprocess.call(comando) != 0:
    print("\nNo se pudo crear. ¿Instalaste PyInstaller? -> pip install pyinstaller")
    raise SystemExit(1)
print("\nListo: busca BatallaNaval en la carpeta 'dist'.")

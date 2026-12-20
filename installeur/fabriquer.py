"""Fabrique Snake-Setup.msi, l'installateur du jeu à partager.

    python installeur/fabriquer.py

Il faut le SDK .NET (https://dotnet.microsoft.com/download). Les autres outils sont téléchargés dans un dossier temporaire."""
import os
import subprocess
import sys
import tempfile
import venv
from pathlib import Path

VERSION = '1.0.0'  # À augmenter à chaque nouvelle version partagée

HERE = Path(__file__).resolve().parent
GAME = HERE.parent
WORK = Path(tempfile.gettempdir(), 'snake-setup')
PYTHON, WIX = WORK / 'venv/Scripts/python.exe', WORK / 'wix/wix.exe'
MSI = GAME / 'Snake-Setup.msi'


def run(*command, **options):
    subprocess.run([str(part) for part in command], cwd=WORK, check=True, **options)


# 1. Les outils
venv.create(WORK / 'venv', with_pip=True)
run(PYTHON, '-m', 'pip', 'install', '--quiet', '--disable-pip-version-check', 'pygame-ce==2.5.8', 'pyinstaller==6.22.3')
run('dotnet', 'tool', 'update', 'wix', '--version', '5.0.2', '--tool-path', WIX.parent)
run(WIX, 'extension', 'add', 'WixToolset.UI.wixext/5.0.2')

# 2. Le jeu et Python réunis dans un dossier, avec Snake.exe
numbers = (*map(int, VERSION.split('.')), 0)
(WORK / 'version.txt').write_text(f"""VSVersionInfo(ffi=FixedFileInfo(filevers={numbers}, prodvers={numbers}), kids=[
    StringFileInfo([StringTable('040c04b0', [
        StringStruct('ProductName', 'Snake'), StringStruct('FileDescription', 'Snake'), StringStruct('CompanyName', 'undefined.boy'),
        StringStruct('ProductVersion', '{VERSION}'), StringStruct('FileVersion', '{VERSION}')])]),
    VarFileInfo([VarStruct('Translation', [0x040c, 1200])])])""", encoding='utf-8')
extra = [(GAME / 'images', 'images'), (GAME / 'sons', 'sons'), (GAME / 'polices', 'polices'),
         (Path(sys.base_prefix, 'LICENSE.txt'), 'licences'), (WORK / 'venv/Lib/site-packages/pygame/docs/generated/LGPL.txt', 'licences')]
run(PYTHON, '-m', 'PyInstaller', '--noconfirm', '--clean', '--log-level', 'WARN', '--windowed', '--name', 'Snake',
    '--icon', HERE / 'icone.ico', '--version-file', WORK / 'version.txt', '--copy-metadata', 'pygame-ce',
    '--exclude-module', 'urllib.request', '--exclude-module', '_hashlib',  # Tout ce qui sert à Internet : inutile ici
    *(f'--add-data={source};{folder}' for source, folder in extra), GAME / 'main.py',
    env={**os.environ, 'PATH': str(Path(os.environ['SystemRoot'], 'System32'))})  # Sinon il ramasse des fichiers d'autres logiciels

# 3. Le .msi
run(WIX, 'build', HERE / 'snake.wxs', '-arch', 'x64', '-culture', 'fr-FR', '-ext', 'WixToolset.UI.wixext', '-pdbtype', 'none',
    '-loc', HERE / 'textes.wxl', '-bindpath', HERE, '-d', f'Version={VERSION}', '-d', f"Jeu={WORK / 'dist/Snake'}", '-o', MSI)
print('Terminé :', MSI)

import os
import subprocess
import webbrowser
from pathlib import Path
from app.core.config import VSCODE_PATH, BLENDER_PATH

def open_browser():
    webbrowser.open("https://www.google.com")

def open_vscode():
    target = VSCODE_PATH or "code"
    subprocess.Popen([target], shell=False)

def open_blender():
    target = BLENDER_PATH or "blender"
    subprocess.Popen([target], shell=False)

def open_terminal():
    if os.name == "nt":
        subprocess.Popen(["cmd.exe"], creationflags=subprocess.CREATE_NEW_CONSOLE)
    else:
        subprocess.Popen(["x-terminal-emulator"])

def take_screenshot():
    from PIL import ImageGrab
    folder = Path.home() / "Pictures" / "JARVIS"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "screenshot.png"
    ImageGrab.grab().save(path)
    return str(path)

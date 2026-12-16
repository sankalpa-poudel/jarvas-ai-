import sys
from PySide6.QtWidgets import QApplication
from app.ui.main_window import JarvisWindow

def main():
    app = QApplication(sys.argv)
    app.setApplicationName("JARVIS")
    app.setStyle("Fusion")
    window = JarvisWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()

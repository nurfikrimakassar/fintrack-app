import sys

try:
    from PyQt6.QtWidgets import QApplication
    from ui.main_window import MainWindow
except ModuleNotFoundError as exc:
    if exc.name == "PyQt6":
        print("PyQt6 belum terpasang. Jalankan: python3 -m pip install -r requirements.txt")
        raise SystemExit(1)
    raise
 
def main():
    app = QApplication(sys.argv)
    app.setApplicationName("FinTrack")
    window = MainWindow()
    window.show()
    sys.exit(app.exec())
 
if __name__ == "__main__":
    main()
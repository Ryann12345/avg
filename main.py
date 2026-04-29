import sys
import os

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    sys.path.insert(0, current_dir)
    
    from PyQt6.QtWidgets import QApplication
    from PyQt6.QtCore import Qt
    from ui.main_window import MainWindow
    
    app = QApplication(sys.argv)
    app.setApplicationName("AGV 仓库路径规划模拟器")
    app.setApplicationVersion("1.0")
    
    window = MainWindow()
    window.showMaximized()
    
    sys.exit(app.exec())

DARK_STYLE = """
QMainWindow {
    background-color: #0a0a0f;
}

QWidget {
    background-color: #0a0a0f;
    color: #e0e0e0;
    font-family: "Microsoft YaHei", "Segoe UI", Arial, sans-serif;
}

QGroupBox {
    border: 1px solid #1a1a2e;
    border-radius: 5px;
    margin-top: 10px;
    padding-top: 10px;
    background-color: #0f0f1a;
    font-weight: bold;
    color: #00d4ff;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 10px;
    padding: 0 5px 0 5px;
}

QPushButton {
    background-color: #1a1a2e;
    border: 1px solid #00d4ff;
    border-radius: 4px;
    padding: 8px 16px;
    color: #00d4ff;
    font-weight: bold;
}

QPushButton:hover {
    background-color: #00d4ff;
    color: #0a0a0f;
}

QPushButton:pressed {
    background-color: #00b3cc;
    color: #0a0a0f;
}

QPushButton:disabled {
    background-color: #1a1a2e;
    border-color: #333;
    color: #555;
}

QComboBox {
    background-color: #1a1a2e;
    border: 1px solid #00d4ff;
    border-radius: 4px;
    padding: 5px;
    color: #e0e0e0;
}

QComboBox::drop-down {
    border: none;
}

QComboBox QAbstractItemView {
    background-color: #1a1a2e;
    border: 1px solid #00d4ff;
    selection-background-color: #00d4ff;
    selection-color: #0a0a0f;
}

QSpinBox, QDoubleSpinBox {
    background-color: #1a1a2e;
    border: 1px solid #00d4ff;
    border-radius: 4px;
    padding: 5px;
    color: #e0e0e0;
}

QLineEdit {
    background-color: #1a1a2e;
    border: 1px solid #00d4ff;
    border-radius: 4px;
    padding: 5px;
    color: #e0e0e0;
}

QTableWidget {
    background-color: #0f0f1a;
    border: 1px solid #1a1a2e;
    gridline-color: #1a1a2e;
    selection-background-color: #00d4ff;
    selection-color: #0a0a0f;
}

QTableWidget::item {
    padding: 5px;
    border-bottom: 1px solid #1a1a2e;
}

QTableWidget::item:selected {
    background-color: #00d4ff;
    color: #0a0a0f;
}

QHeaderView::section {
    background-color: #1a1a2e;
    color: #00d4ff;
    padding: 8px;
    border: none;
    border-bottom: 2px solid #00d4ff;
    font-weight: bold;
}

QListWidget {
    background-color: #0f0f1a;
    border: 1px solid #1a1a2e;
}

QListWidget::item {
    padding: 8px;
    border-bottom: 1px solid #1a1a2e;
}

QListWidget::item:selected {
    background-color: #00d4ff;
    color: #0a0a0f;
}

QProgressBar {
    background-color: #1a1a2e;
    border: 1px solid #00d4ff;
    border-radius: 4px;
    text-align: center;
    color: #e0e0e0;
}

QProgressBar::chunk {
    background-color: #00d4ff;
    border-radius: 3px;
}

QScrollBar:vertical {
    background-color: transparent;
    width: 8px;
    border: none;
    margin: 0px;
}

QScrollBar::handle:vertical {
    background-color: #252540;
    border-radius: 4px;
    min-height: 30px;
    margin: 2px;
}

QScrollBar::handle:vertical:hover {
    background-color: #00d4ff;
}

QScrollBar::handle:vertical:pressed {
    background-color: #00b3cc;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}

QScrollBar:horizontal {
    background-color: transparent;
    height: 8px;
    border: none;
    margin: 0px;
}

QScrollBar::handle:horizontal {
    background-color: #252540;
    border-radius: 4px;
    min-width: 30px;
    margin: 2px;
}

QScrollBar::handle:horizontal:hover {
    background-color: #00d4ff;
}

QScrollBar::handle:horizontal:pressed {
    background-color: #00b3cc;
}

QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {
    width: 0px;
}

QTabWidget::pane {
    border: 1px solid #1a1a2e;
    background-color: #0f0f1a;
}

QTabBar::tab {
    background-color: #1a1a2e;
    border: 1px solid #1a1a2e;
    border-bottom: none;
    padding: 8px 16px;
    color: #888;
}

QTabBar::tab:selected {
    background-color: #0f0f1a;
    border-bottom: 2px solid #00d4ff;
    color: #00d4ff;
}

QTabBar::tab:hover:!selected {
    background-color: #252540;
    color: #00d4ff;
}

QLabel {
    color: #e0e0e0;
}

QMenuBar {
    background-color: #1a1a2e;
    color: #e0e0e0;
}

QMenuBar::item:selected {
    background-color: #00d4ff;
    color: #0a0a0f;
}

QMenu {
    background-color: #1a1a2e;
    border: 1px solid #00d4ff;
}

QMenu::item {
    padding: 5px 20px;
    color: #e0e0e0;
}

QMenu::item:selected {
    background-color: #00d4ff;
    color: #0a0a0f;
}

QStatusBar {
    background-color: #1a1a2e;
    color: #00d4ff;
}

QToolBar {
    background-color: #1a1a2e;
    border: none;
    padding: 5px;
}

QSlider::groove:horizontal {
    background-color: #1a1a2e;
    border: 1px solid #00d4ff;
    height: 8px;
    border-radius: 4px;
}

QSlider::handle:horizontal {
    background-color: #00d4ff;
    width: 18px;
    margin: -5px 0;
    border-radius: 9px;
}

QSlider::sub-page:horizontal {
    background-color: #00d4ff;
    border-radius: 4px;
}
"""


CYBERPUNK_HIGHLIGHT = "#00d4ff"
CYBERPUNK_ACCENT = "#ff0080"
CYBERPUNK_WARNING = "#ffaa00"
CYBERPUNK_DANGER = "#ff4444"
CYBERPUNK_SUCCESS = "#44ff44"
CYBERPUNK_BACKGROUND = "#0a0a0f"
CYBERPUNK_PANEL = "#0f0f1a"
CYBERPUNK_BORDER = "#1a1a2e"


COLORS = {
    'background': '#0a0a0f',
    'panel': '#0f0f1a',
    'border': '#1a1a2e',
    'highlight': '#00d4ff',
    'accent': '#ff0080',
    'warning': '#ffaa00',
    'danger': '#ff4444',
    'success': '#44ff44',
    'text': '#e0e0e0',
    'text_dim': '#888888',
    
    'cell_empty': '#0f0f1a',
    'cell_shelf': '#ffaa00',
    'cell_obstacle': '#ff4444',
    'cell_charger': '#44ff44',
    'cell_order': '#ff0080',
    'cell_robot': '#00d4ff',
    'cell_path': '#1a3a4a',
    'cell_robot_low_battery': '#ff4444',
}


def get_dark_style():
    return DARK_STYLE

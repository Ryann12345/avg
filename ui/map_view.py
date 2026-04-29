from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QFrame, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer, QPoint, QRect
from PyQt6.QtGui import (
    QPainter, QColor, QPen, QBrush, QFont, 
    QPainterPath, QLinearGradient
)
from typing import List, Tuple, Optional, Dict, Any

from map.grid_map import GridMap, CellType
from robot.robot import Robot, RobotManager, RobotStatus
from pathfinding.astar import AStarPathfinder
from .styles import COLORS


class MapGridWidget(QWidget):
    def __init__(
        self,
        map_instance: GridMap,
        robot_manager: RobotManager,
        parent=None
    ):
        super().__init__(parent)
        self.map = map_instance
        self.robot_manager = robot_manager
        self.cell_size = 40
        self.offset_x = 20
        self.offset_y = 20
        
        self.animation_step = 0
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.update_animation)
        self.animation_timer.start(50)
        
        self.setMinimumSize(
            self.map.width * self.cell_size + 40,
            self.map.height * self.cell_size + 40
        )
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding
        )
        
        self.show_paths = True
        self.show_robot_info = True

    def update_animation(self):
        self.animation_step = (self.animation_step + 1) % 100
        self.update()

    def get_cell_rect(self, x: int, y: int) -> QRect:
        return QRect(
            self.offset_x + x * self.cell_size,
            self.offset_y + y * self.cell_size,
            self.cell_size,
            self.cell_size
        )

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        self.draw_background(painter)
        self.draw_grid(painter)
        self.draw_cells(painter)
        self.draw_paths(painter)
        self.draw_robots(painter)
        self.draw_labels(painter)

    def draw_background(self, painter: QPainter):
        gradient = QLinearGradient(0, 0, self.width(), self.height())
        gradient.setColorAt(0, QColor("#0a0a1a"))
        gradient.setColorAt(1, QColor("#0f0f2a"))
        painter.fillRect(self.rect(), gradient)
        
        painter.setPen(QPen(QColor(COLORS['border']), 1))
        for i in range(0, self.width(), 50):
            painter.drawLine(i, 0, i, self.height())
        for i in range(0, self.height(), 50):
            painter.drawLine(0, i, self.width(), i)

    def draw_grid(self, painter: QPainter):
        pen = QPen(QColor(COLORS['border']), 1)
        painter.setPen(pen)
        
        for y in range(self.map.height + 1):
            y_pos = self.offset_y + y * self.cell_size
            painter.drawLine(
                self.offset_x, y_pos,
                self.offset_x + self.map.width * self.cell_size, y_pos
            )
        
        for x in range(self.map.width + 1):
            x_pos = self.offset_x + x * self.cell_size
            painter.drawLine(
                x_pos, self.offset_y,
                x_pos, self.offset_y + self.map.height * self.cell_size
            )

    def draw_cells(self, painter: QPainter):
        for y in range(self.map.height):
            for x in range(self.map.width):
                cell_type = self.map.get_cell(x, y)
                rect = self.get_cell_rect(x, y)
                
                color = QColor(COLORS['cell_empty'])
                
                if cell_type == CellType.SHELF:
                    color = QColor(COLORS['cell_shelf'])
                    painter.fillRect(rect, color)
                    self.draw_shelf_icon(painter, rect)
                elif cell_type == CellType.OBSTACLE:
                    color = QColor(COLORS['cell_obstacle'])
                    painter.fillRect(rect, color)
                    self.draw_obstacle_icon(painter, rect)
                elif cell_type == CellType.CHARGER:
                    color = QColor(COLORS['cell_charger'])
                    self.draw_charger_icon(painter, rect)
                elif cell_type == CellType.ORDER:
                    color = QColor(COLORS['cell_order'])
                    self.draw_order_icon(painter, rect)
                else:
                    painter.fillRect(rect, color)

    def draw_shelf_icon(self, painter: QPainter, rect: QRect):
        margin = 3
        inner_rect = rect.adjusted(margin, margin, -margin, -margin)
        
        painter.setPen(QPen(QColor("#cc8800"), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(inner_rect)
        
        mid_y = inner_rect.top() + inner_rect.height() // 2
        painter.drawLine(
            inner_rect.left() + 2, mid_y,
            inner_rect.right() - 2, mid_y
        )
        
        for i in range(3):
            x = inner_rect.left() + 4 + i * 8
            painter.drawLine(x, inner_rect.top() + 3, x, mid_y - 3)
            painter.drawLine(x, mid_y + 3, x, inner_rect.bottom() - 3)

    def draw_obstacle_icon(self, painter: QPainter, rect: QRect):
        margin = 6
        inner_rect = rect.adjusted(margin, margin, -margin, -margin)
        
        painter.setPen(QPen(QColor("#cc0000"), 3))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawLine(
            inner_rect.topLeft(), inner_rect.bottomRight()
        )
        painter.drawLine(
            inner_rect.topRight(), inner_rect.bottomLeft()
        )

    def draw_charger_icon(self, painter: QPainter, rect: QRect):
        margin = 5
        inner_rect = rect.adjusted(margin, margin, -margin, -margin)
        
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(COLORS['cell_charger']))
        painter.drawRect(inner_rect)
        
        painter.setPen(QPen(QColor("#003300"), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        
        lightning_path = QPainterPath()
        center = inner_rect.center()
        top_x = center.x()
        top_y = inner_rect.top() + 5
        mid_x1 = center.x() - 4
        mid_y = center.y()
        mid_x2 = center.x() + 4
        bot_x = center.x()
        bot_y = inner_rect.bottom() - 5
        
        lightning_path.moveTo(top_x, top_y)
        lightning_path.lineTo(mid_x1, mid_y)
        lightning_path.lineTo(mid_x2, mid_y)
        lightning_path.lineTo(bot_x, bot_y)
        painter.drawPath(lightning_path)
        
        alpha = 50 + int(50 * (self.animation_step / 100))
        painter.setPen(QPen(QColor(0, 255, 68, alpha), 1))
        painter.drawRect(rect.adjusted(-1, -1, 1, 1))

    def draw_order_icon(self, painter: QPainter, rect: QRect):
        margin = 5
        inner_rect = rect.adjusted(margin, margin, -margin, -margin)
        
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor(COLORS['cell_order']))
        painter.drawRect(inner_rect)
        
        painter.setPen(QPen(QColor("#99004c"), 2))
        painter.setBrush(Qt.BrushStyle.NoBrush)
        
        top = inner_rect.top() + 5
        left = inner_rect.left() + 5
        right = inner_rect.right() - 5
        
        painter.drawRect(
            left, top,
            right - left, 3
        )
        painter.drawRect(
            left, top + 6,
            right - left, 3
        )
        painter.drawRect(
            left, top + 12,
            (right - left) // 2, 3
        )
        
        alpha = 50 + int(50 * (self.animation_step / 100))
        painter.setPen(QPen(QColor(255, 0, 128, alpha), 1))
        painter.drawRect(rect.adjusted(-1, -1, 1, 1))

    def draw_paths(self, painter: QPainter):
        if not self.show_paths:
            return
        
        for robot in self.robot_manager.get_all_robots():
            if robot.path and robot.current_path_index < len(robot.path):
                path = robot.path[robot.current_path_index:]
                
                if len(path) < 2:
                    continue
                
                pen = QPen(QColor(COLORS['highlight']), 3, Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                
                points = []
                for x, y in path:
                    rect = self.get_cell_rect(x, y)
                    points.append(rect.center())
                
                for i in range(len(points) - 1):
                    painter.drawLine(points[i], points[i + 1])
                
                for i, (x, y) in enumerate(path):
                    rect = self.get_cell_rect(x, y)
                    alpha = int(100 * (1 - i / len(path)))
                    
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(QColor(0, 212, 255, alpha))
                    painter.drawEllipse(rect.center(), 4, 4)

    def draw_robots(self, painter: QPainter):
        robots = self.robot_manager.get_all_robots()
        
        for robot in robots:
            rect = self.get_cell_rect(robot.x, robot.y)
            
            if robot.is_low_battery:
                base_color = QColor(COLORS['cell_robot_low_battery'])
            else:
                base_color = QColor(COLORS['cell_robot'])
            
            margin = 5
            robot_rect = rect.adjusted(margin, margin, -margin, -margin)
            
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(base_color)
            painter.drawRoundedRect(robot_rect, 5, 5)
            
            glow_alpha = 30 + int(70 * (self.animation_step / 100))
            painter.setPen(QPen(base_color.lighter(150), 2))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            
            glow_rect = robot_rect.adjusted(-2, -2, 2, 2)
            glow_pen = QPen(QColor(
                base_color.red(),
                base_color.green(),
                base_color.blue(),
                glow_alpha
            ), 2)
            painter.setPen(glow_pen)
            painter.drawRoundedRect(glow_rect, 6, 6)
            
            painter.setPen(QPen(QColor("#000000"), 1))
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.drawRoundedRect(robot_rect, 5, 5)
            
            center = robot_rect.center()
            
            painter.setPen(Qt.PenStyle.NoPen)
            if robot.carrying_shelf:
                painter.setBrush(QColor(COLORS['cell_shelf']))
                painter.drawRect(
                    center.x() - 6, center.y() - 4,
                    12, 8
                )
            else:
                painter.setBrush(QColor("#ffffff"))
                painter.drawEllipse(center.x() - 3, center.y() - 3, 6, 6)
            
            if self.show_robot_info:
                text = f"R{robot.id}"
                painter.setPen(QColor("#ffffff"))
                font = QFont("Arial", 8, QFont.Weight.Bold)
                painter.setFont(font)
                
                text_rect = QRect(
                    rect.left(), rect.top() - 15,
                    rect.width(), 15
                )
                painter.drawText(text_rect, Qt.AlignmentFlag.AlignHCenter, text)

    def draw_labels(self, painter: QPainter):
        painter.setPen(QColor(COLORS['text_dim']))
        font = QFont("Arial", 8)
        painter.setFont(font)
        
        for x in range(self.map.width):
            rect = self.get_cell_rect(x, 0)
            label_rect = QRect(
                rect.left(), 0,
                rect.width(), self.offset_y
            )
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, str(x))
        
        for y in range(self.map.height):
            rect = self.get_cell_rect(0, y)
            label_rect = QRect(
                0, rect.top(),
                self.offset_x, rect.height()
            )
            painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, str(y))

    def update_map_size(self):
        self.setMinimumSize(
            self.map.width * self.cell_size + 40,
            self.map.height * self.cell_size + 40
        )
        self.update()


class MapViewPanel(QWidget):
    def __init__(
        self,
        map_instance: GridMap,
        robot_manager: RobotManager,
        parent=None
    ):
        super().__init__(parent)
        self.map = map_instance
        self.robot_manager = robot_manager
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        header_frame = QFrame()
        header_frame.setStyleSheet("background-color: #0f0f1a; border-bottom: 1px solid #1a1a2e;")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(10, 5, 10, 5)
        
        title_label = QLabel("【仓库地图实时监控】")
        title_label.setStyleSheet("""
            color: #00d4ff;
            font-size: 14px;
            font-weight: bold;
            font-family: 'Microsoft YaHei', Arial;
        """)
        header_layout.addWidget(title_label)
        
        header_layout.addStretch()
        
        self.dim_label = QLabel(f"尺寸: {self.map.width}×{self.map.height}")
        self.dim_label.setStyleSheet("color: #888; font-size: 11px;")
        header_layout.addWidget(self.dim_label)
        
        layout.addWidget(header_frame)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setStyleSheet("""
            QScrollArea {
                background-color: #0a0a0f;
                border: 1px solid #1a1a2e;
            }
        """)
        
        self.map_widget = MapGridWidget(self.map, self.robot_manager)
        scroll_area.setWidget(self.map_widget)
        
        layout.addWidget(scroll_area)
        
        legend_frame = QFrame()
        legend_frame.setStyleSheet("background-color: #0f0f1a; border-top: 1px solid #1a1a2e;")
        legend_layout = QHBoxLayout(legend_frame)
        legend_layout.setContentsMargins(10, 5, 10, 5)
        
        legend_items = [
            ("货架", COLORS['cell_shelf']),
            ("障碍", COLORS['cell_obstacle']),
            ("充电桩", COLORS['cell_charger']),
            ("订单点", COLORS['cell_order']),
            ("机器人", COLORS['cell_robot']),
        ]
        
        for name, color in legend_items:
            item_frame = QFrame()
            item_layout = QHBoxLayout(item_frame)
            item_layout.setContentsMargins(0, 0, 0, 0)
            
            color_box = QFrame()
            color_box.setFixedSize(16, 16)
            color_box.setStyleSheet(f"background-color: {color}; border: 1px solid #1a1a2e;")
            item_layout.addWidget(color_box)
            
            label = QLabel(name)
            label.setStyleSheet("color: #888; font-size: 11px;")
            item_layout.addWidget(label)
            
            legend_layout.addWidget(item_frame)
        
        legend_layout.addStretch()
        
        layout.addWidget(legend_frame)

    def refresh(self):
        self.dim_label.setText(f"尺寸: {self.map.width}×{self.map.height}")
        self.map_widget.update_map_size()

    def toggle_paths(self, show: bool):
        self.map_widget.show_paths = show

    def toggle_robot_info(self, show: bool):
        self.map_widget.show_robot_info = show

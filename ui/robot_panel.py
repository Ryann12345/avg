from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGroupBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QProgressBar, QSpinBox,
    QGridLayout, QMessageBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from typing import List, Optional

from robot.robot import RobotManager, Robot, RobotStatus
from .styles import COLORS


class RobotStatusPanel(QWidget):
    def __init__(
        self,
        robot_manager: RobotManager,
        parent=None
    ):
        super().__init__(parent)
        self.robot_manager = robot_manager
        
        self.init_ui()
        
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.refresh)
        self.update_timer.start(200)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        group = QGroupBox("【机器人状态】")
        group.setStyleSheet("""
            QGroupBox {
                border: 1px solid #1a1a2e;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 10px;
                background-color: #0f0f1a;
                font-weight: bold;
                color: #00d4ff;
                font-size: 12px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
        """)
        
        group_layout = QVBoxLayout(group)
        
        control_frame = QFrame()
        control_frame.setStyleSheet("background-color: #0a0a1a; border-radius: 3px;")
        control_layout = QHBoxLayout(control_frame)
        control_layout.setContentsMargins(10, 5, 10, 5)
        
        control_layout.addWidget(QLabel("添加机器人:"))
        
        self.robot_count_spin = QSpinBox()
        self.robot_count_spin.setRange(1, 20)
        self.robot_count_spin.setValue(1)
        self.robot_count_spin.setStyleSheet("""
            QSpinBox {
                background-color: #1a1a2e;
                border: 1px solid #00d4ff;
                border-radius: 4px;
                padding: 5px;
                color: #e0e0e0;
            }
        """)
        control_layout.addWidget(self.robot_count_spin)
        
        self.add_robot_btn = QPushButton("添加")
        self.add_robot_btn.clicked.connect(self.add_robots)
        control_layout.addWidget(self.add_robot_btn)
        
        self.remove_all_btn = QPushButton("移除全部")
        self.remove_all_btn.clicked.connect(self.remove_all_robots)
        control_layout.addWidget(self.remove_all_btn)
        
        control_layout.addStretch()
        
        group_layout.addWidget(control_frame)
        
        self.robot_table = QTableWidget()
        self.robot_table.setColumnCount(7)
        self.robot_table.setHorizontalHeaderLabels([
            "ID", "位置", "状态", "电量", "任务", "携带", "里程"
        ])
        
        header = self.robot_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(6, QHeaderView.ResizeMode.Fixed)
        
        self.robot_table.setColumnWidth(0, 40)
        self.robot_table.setColumnWidth(1, 70)
        self.robot_table.setColumnWidth(2, 60)
        self.robot_table.setColumnWidth(3, 90)
        self.robot_table.setColumnWidth(4, 50)
        self.robot_table.setColumnWidth(5, 50)
        self.robot_table.setColumnWidth(6, 60)
        
        self.robot_table.setAlternatingRowColors(True)
        self.robot_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.robot_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        self.robot_table.setStyleSheet("""
            QTableWidget {
                background-color: #0a0a1a;
                border: 1px solid #1a1a2e;
                gridline-color: #1a1a2e;
                selection-background-color: #00d4ff;
                selection-color: #0a0a0f;
            }
            QTableWidget::item {
                padding: 3px;
                border-bottom: 1px solid #1a1a2e;
            }
            QTableWidget::item:alternate {
                background-color: #0f0f1a;
            }
            QHeaderView::section {
                background-color: #1a1a2e;
                color: #00d4ff;
                padding: 5px;
                border: none;
                border-bottom: 2px solid #00d4ff;
                font-weight: bold;
                font-size: 11px;
            }
        """)
        
        group_layout.addWidget(self.robot_table)
        
        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #0a0a1a; border-radius: 3px;")
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(10, 5, 10, 5)
        
        self.stats_labels = {}
        stats_items = [
            ("总数", "total", "#e0e0e0"),
            ("空闲", "idle", "#44ff44"),
            ("移动中", "moving", "#00d4ff"),
            ("充电中", "charging", "#ffaa00"),
            ("低电量", "low_battery", "#ff4444"),
        ]
        
        for name, key, color in stats_items:
            item_frame = QFrame()
            item_layout = QVBoxLayout(item_frame)
            item_layout.setContentsMargins(0, 0, 0, 0)
            
            value_label = QLabel("0")
            value_label.setStyleSheet(f"""
                color: {color};
                font-size: 14px;
                font-weight: bold;
                text-align: center;
            """)
            value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.stats_labels[key] = value_label
            item_layout.addWidget(value_label)
            
            name_label = QLabel(name)
            name_label.setStyleSheet("""
                color: #888;
                font-size: 10px;
                text-align: center;
            """)
            name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            item_layout.addWidget(name_label)
            
            stats_layout.addWidget(item_frame)
        
        group_layout.addWidget(stats_frame)
        
        layout.addWidget(group)

    def refresh(self):
        robots = self.robot_manager.get_all_robots()
        stats = self.robot_manager.get_statistics()
        
        self.stats_labels['total'].setText(str(stats['total_robots']))
        self.stats_labels['idle'].setText(str(stats['idle_count']))
        self.stats_labels['moving'].setText(str(stats['moving_count']))
        self.stats_labels['charging'].setText(str(stats['charging_count']))
        self.stats_labels['low_battery'].setText(str(stats['low_battery_count']))
        
        self.robot_table.setRowCount(len(robots))
        
        for row, robot in enumerate(robots):
            id_item = QTableWidgetItem(str(robot.id))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.robot_table.setItem(row, 0, id_item)
            
            pos_item = QTableWidgetItem(f"({robot.x}, {robot.y})")
            pos_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.robot_table.setItem(row, 1, pos_item)
            
            status_item = QTableWidgetItem(robot.get_status_text())
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            if robot.status == RobotStatus.IDLE:
                status_item.setForeground(QColor("#44ff44"))
            elif robot.status == RobotStatus.MOVING:
                status_item.setForeground(QColor("#00d4ff"))
            elif robot.status == RobotStatus.CHARGING:
                status_item.setForeground(QColor("#ffaa00"))
            elif robot.status == RobotStatus.RETURNING:
                status_item.setForeground(QColor("#ff4444"))
            else:
                status_item.setForeground(QColor("#e0e0e0"))
            
            self.robot_table.setItem(row, 2, status_item)
            
            battery_widget = QWidget()
            battery_layout = QHBoxLayout(battery_widget)
            battery_layout.setContentsMargins(5, 2, 5, 2)
            
            battery_bar = QProgressBar()
            battery_bar.setRange(0, 100)
            battery_bar.setValue(int(robot.get_battery_percentage()))
            battery_bar.setStyleSheet(f"""
                QProgressBar {{
                    background-color: #1a1a2e;
                    border: 1px solid {robot.get_battery_color()};
                    border-radius: 3px;
                    text-align: center;
                    color: #e0e0e0;
                    font-size: 10px;
                }}
                QProgressBar::chunk {{
                    background-color: {robot.get_battery_color()};
                    border-radius: 2px;
                }}
            """)
            battery_layout.addWidget(battery_bar)
            
            self.robot_table.setCellWidget(row, 3, battery_widget)
            
            task_text = "无"
            if robot.current_task:
                task_text = f"T{robot.current_task.id}"
            task_item = QTableWidgetItem(task_text)
            task_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.robot_table.setItem(row, 4, task_item)
            
            carrying_text = "是" if robot.carrying_shelf else "否"
            carrying_item = QTableWidgetItem(carrying_text)
            carrying_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            if robot.carrying_shelf:
                carrying_item.setForeground(QColor("#ffaa00"))
            self.robot_table.setItem(row, 5, carrying_item)
            
            distance_item = QTableWidgetItem(f"{robot.total_distance_traveled:.0f}")
            distance_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.robot_table.setItem(row, 6, distance_item)

    def add_robots(self):
        count = self.robot_count_spin.value()
        for _ in range(count):
            self.robot_manager.create_robot()
        self.refresh()

    def remove_all_robots(self):
        reply = QMessageBox.question(
            self,
            "确认",
            "确定要移除所有机器人吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.robot_manager.clear_all()
            self.refresh()

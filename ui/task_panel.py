from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGroupBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor
from typing import List, Optional

from task.task_manager import TaskManager, Task, TaskStatus, TaskType
from .styles import COLORS


class TaskQueuePanel(QWidget):
    def __init__(
        self,
        task_manager: TaskManager,
        parent=None
    ):
        super().__init__(parent)
        self.task_manager = task_manager
        
        self.init_ui()
        
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.refresh)
        self.update_timer.start(200)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        group = QGroupBox("【任务队列】")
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
        
        stats_frame = QFrame()
        stats_frame.setStyleSheet("background-color: #0a0a1a; border-radius: 3px;")
        stats_layout = QHBoxLayout(stats_frame)
        stats_layout.setContentsMargins(10, 5, 10, 5)
        
        self.stats_labels = {}
        stats_items = [
            ("待处理", "pending", "#ffaa00"),
            ("执行中", "active", "#00d4ff"),
            ("已完成", "completed", "#44ff44"),
            ("失败", "failed", "#ff4444"),
        ]
        
        for name, key, color in stats_items:
            item_frame = QFrame()
            item_layout = QVBoxLayout(item_frame)
            item_layout.setContentsMargins(0, 0, 0, 0)
            
            value_label = QLabel("0")
            value_label.setStyleSheet(f"""
                color: {color};
                font-size: 16px;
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
        
        self.task_table = QTableWidget()
        self.task_table.setColumnCount(6)
        self.task_table.setHorizontalHeaderLabels([
            "ID", "类型", "状态", "取货点", "送货点", "机器人"
        ])
        
        header = self.task_table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)
        header.setSectionResizeMode(5, QHeaderView.ResizeMode.Fixed)
        
        self.task_table.setColumnWidth(0, 40)
        self.task_table.setColumnWidth(1, 50)
        self.task_table.setColumnWidth(2, 60)
        self.task_table.setColumnWidth(3, 85)
        self.task_table.setColumnWidth(4, 85)
        self.task_table.setColumnWidth(5, 50)
        
        self.task_table.setAlternatingRowColors(True)
        self.task_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.task_table.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        
        self.task_table.setStyleSheet("""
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
        
        group_layout.addWidget(self.task_table)
        
        button_frame = QFrame()
        button_layout = QHBoxLayout(button_frame)
        button_layout.setContentsMargins(0, 5, 0, 0)
        
        self.import_btn = QPushButton("导入任务")
        self.import_btn.clicked.connect(self.import_tasks)
        
        self.clear_btn = QPushButton("清空任务")
        self.clear_btn.clicked.connect(self.clear_tasks)
        
        self.refresh_btn = QPushButton("刷新")
        self.refresh_btn.clicked.connect(self.refresh)
        
        button_layout.addWidget(self.import_btn)
        button_layout.addWidget(self.clear_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.refresh_btn)
        
        group_layout.addWidget(button_frame)
        
        layout.addWidget(group)

    def refresh(self):
        stats = self.task_manager.get_statistics()
        
        self.stats_labels['pending'].setText(str(stats['pending_count']))
        self.stats_labels['active'].setText(str(stats['active_count']))
        self.stats_labels['completed'].setText(str(stats['completed_count']))
        self.stats_labels['failed'].setText(str(stats['failed_count']))
        
        all_tasks = (
            self.task_manager.get_pending_tasks() +
            self.task_manager.get_active_tasks() +
            self.task_manager.get_completed_tasks()
        )
        
        all_tasks = [t for t in self.task_manager.tasks if t.status != TaskStatus.CANCELLED]
        all_tasks.sort(key=lambda t: t.id)
        
        self.task_table.setRowCount(len(all_tasks))
        
        for row, task in enumerate(all_tasks):
            id_item = QTableWidgetItem(str(task.id))
            id_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(row, 0, id_item)
            
            type_item = QTableWidgetItem(task.get_type_text())
            type_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(row, 1, type_item)
            
            status_item = QTableWidgetItem(task.get_status_text())
            status_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            
            if task.status == TaskStatus.PENDING:
                status_item.setForeground(QColor("#ffaa00"))
            elif task.status == TaskStatus.ASSIGNED or task.status == TaskStatus.EXECUTING:
                status_item.setForeground(QColor("#00d4ff"))
            elif task.status == TaskStatus.COMPLETED:
                status_item.setForeground(QColor("#44ff44"))
            elif task.status == TaskStatus.FAILED:
                status_item.setForeground(QColor("#ff4444"))
            
            self.task_table.setItem(row, 2, status_item)
            
            pickup_text = "无"
            if task.pickup_position:
                pickup_text = f"({task.pickup_position[0]}, {task.pickup_position[1]})"
            pickup_item = QTableWidgetItem(pickup_text)
            pickup_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(row, 3, pickup_item)
            
            delivery_text = "无"
            if task.delivery_position:
                delivery_text = f"({task.delivery_position[0]}, {task.delivery_position[1]})"
            delivery_item = QTableWidgetItem(delivery_text)
            delivery_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(row, 4, delivery_item)
            
            robot_text = "未分配"
            if task.assigned_robot_id:
                robot_text = f"R{task.assigned_robot_id}"
            robot_item = QTableWidgetItem(robot_text)
            robot_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_table.setItem(row, 5, robot_item)

    def import_tasks(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "导入任务文件",
            "",
            "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            if self.task_manager.load_tasks_from_file(file_path):
                QMessageBox.information(self, "成功", "任务导入成功！")
                self.refresh()
            else:
                QMessageBox.warning(self, "失败", "任务导入失败！")

    def clear_tasks(self):
        reply = QMessageBox.question(
            self,
            "确认",
            "确定要清空所有任务吗？",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            self.task_manager.clear_all()
            self.refresh()

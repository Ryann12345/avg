from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGroupBox, QTableWidget, QTableWidgetItem,
    QHeaderView, QFrame, QProgressBar, QGridLayout,
    QTabWidget, QScrollArea, QSizePolicy
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont, QColor, QPainter, QPen, QBrush
from typing import List, Optional, Dict, Any

from robot.robot import RobotManager
from task.task_manager import TaskManager
from .styles import COLORS


class StatCard(QFrame):
    def __init__(
        self,
        title: str,
        value: str = "0",
        color: str = COLORS['highlight'],
        description: str = "",
        parent=None
    ):
        super().__init__(parent)
        self.title = title
        self.value = value
        self.color = color
        self.description = description
        
        self.setMinimumHeight(80)
        self.setStyleSheet(f"""
            StatCard {{
                background-color: #0f0f1a;
                border: 1px solid #1a1a2e;
                border-radius: 5px;
                border-left: 3px solid {color};
            }}
        """)
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 10, 15, 10)
        
        title_label = QLabel(self.title)
        title_label.setStyleSheet("""
            color: #888;
            font-size: 11px;
        """)
        layout.addWidget(title_label)
        
        self.value_label = QLabel(self.value)
        self.value_label.setStyleSheet(f"""
            color: {self.color};
            font-size: 24px;
            font-weight: bold;
        """)
        layout.addWidget(self.value_label)
        
        if self.description:
            desc_label = QLabel(self.description)
            desc_label.setStyleSheet("""
                color: #666;
                font-size: 10px;
            """)
            layout.addWidget(desc_label)

    def set_value(self, value: str):
        self.value = value
        self.value_label.setText(value)


class EfficiencyBarWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumHeight(30)
        self.setMaximumHeight(30)
        self.data = {}
        self.total = 0

    def set_data(self, data: Dict[str, float]):
        self.data = data
        self.total = sum(data.values())
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        if self.total == 0:
            return
        
        rect = self.rect().adjusted(2, 2, -2, -2)
        x = rect.left()
        
        colors = {
            'pending': COLORS['warning'],
            'active': COLORS['highlight'],
            'completed': COLORS['success'],
            'idle': COLORS['success'],
            'moving': COLORS['highlight'],
            'charging': COLORS['warning'],
            'low_battery': COLORS['danger'],
        }
        
        for key, value in self.data.items():
            if value <= 0:
                continue
            
            width = int(rect.width() * (value / self.total))
            if width < 1:
                width = 1
            
            bar_rect = x, rect.top(), width, rect.height()
            
            color = QColor(colors.get(key, COLORS['text_dim']))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(color)
            painter.drawRect(bar_rect[0], bar_rect[1], bar_rect[2], bar_rect[3])
            
            x += width


class StatsPanel(QWidget):
    def __init__(
        self,
        robot_manager: RobotManager,
        task_manager: TaskManager,
        parent=None
    ):
        super().__init__(parent)
        self.robot_manager = robot_manager
        self.task_manager = task_manager
        
        self.simulation_time = 0
        
        self.init_ui()
        
        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.refresh)
        self.update_timer.start(500)

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        main_group = QGroupBox("【效率统计】")
        main_group.setStyleSheet("""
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
        
        main_layout = QVBoxLayout(main_group)
        
        time_frame = QFrame()
        time_frame.setStyleSheet("background-color: #0a0a1a; border-radius: 3px;")
        time_layout = QHBoxLayout(time_frame)
        time_layout.setContentsMargins(10, 5, 10, 5)
        
        time_label = QLabel("仿真时间:")
        time_label.setStyleSheet("color: #888; font-size: 11px;")
        time_layout.addWidget(time_label)
        
        self.time_value_label = QLabel("00:00:00")
        self.time_value_label.setStyleSheet("""
            color: #00d4ff;
            font-size: 14px;
            font-weight: bold;
            font-family: 'Courier New', monospace;
        """)
        time_layout.addWidget(self.time_value_label)
        
        time_layout.addStretch()
        
        self.reset_stats_btn = QPushButton("重置统计")
        self.reset_stats_btn.clicked.connect(self.reset_statistics)
        time_layout.addWidget(self.reset_stats_btn)
        
        main_layout.addWidget(time_frame)
        
        cards_layout = QGridLayout()
        
        self.task_card = StatCard(
            title="总任务数",
            value="0",
            color=COLORS['highlight'],
            description="已创建/已完成"
        )
        
        self.completion_card = StatCard(
            title="完成率",
            value="0%",
            color=COLORS['success'],
            description="已完成/总数"
        )
        
        self.distance_card = StatCard(
            title="总里程",
            value="0",
            color=COLORS['accent'],
            description="所有机器人总行驶距离"
        )
        
        self.efficiency_card = StatCard(
            title="平均耗时",
            value="0s",
            color=COLORS['warning'],
            description="每任务平均执行时间"
        )
        
        cards_layout.addWidget(self.task_card, 0, 0)
        cards_layout.addWidget(self.completion_card, 0, 1)
        cards_layout.addWidget(self.distance_card, 1, 0)
        cards_layout.addWidget(self.efficiency_card, 1, 1)
        
        main_layout.addLayout(cards_layout)
        
        status_label = QLabel("【机器人状态分布】")
        status_label.setStyleSheet("color: #00d4ff; font-size: 11px; font-weight: bold;")
        main_layout.addWidget(status_label)
        
        self.robot_status_bar = EfficiencyBarWidget()
        main_layout.addWidget(self.robot_status_bar)
        
        robot_legend = QFrame()
        robot_legend_layout = QHBoxLayout(robot_legend)
        robot_legend_layout.setContentsMargins(0, 0, 0, 0)
        
        robot_status_items = [
            ("空闲", COLORS['success']),
            ("移动中", COLORS['highlight']),
            ("充电中", COLORS['warning']),
            ("低电量", COLORS['danger']),
        ]
        
        for name, color in robot_status_items:
            item_frame = QFrame()
            item_layout = QHBoxLayout(item_frame)
            item_layout.setContentsMargins(0, 0, 5, 0)
            
            color_box = QFrame()
            color_box.setFixedSize(12, 12)
            color_box.setStyleSheet(f"background-color: {color}; border: 1px solid #1a1a2e;")
            item_layout.addWidget(color_box)
            
            label = QLabel(name)
            label.setStyleSheet("color: #888; font-size: 10px;")
            item_layout.addWidget(label)
            
            robot_legend_layout.addWidget(item_frame)
        
        robot_legend_layout.addStretch()
        main_layout.addWidget(robot_legend)
        
        task_status_label = QLabel("【任务状态分布】")
        task_status_label.setStyleSheet("color: #00d4ff; font-size: 11px; font-weight: bold;")
        main_layout.addWidget(task_status_label)
        
        self.task_status_bar = EfficiencyBarWidget()
        main_layout.addWidget(self.task_status_bar)
        
        task_legend = QFrame()
        task_legend_layout = QHBoxLayout(task_legend)
        task_legend_layout.setContentsMargins(0, 0, 0, 0)
        
        task_status_items = [
            ("待处理", COLORS['warning']),
            ("执行中", COLORS['highlight']),
            ("已完成", COLORS['success']),
        ]
        
        for name, color in task_status_items:
            item_frame = QFrame()
            item_layout = QHBoxLayout(item_frame)
            item_layout.setContentsMargins(0, 0, 5, 0)
            
            color_box = QFrame()
            color_box.setFixedSize(12, 12)
            color_box.setStyleSheet(f"background-color: {color}; border: 1px solid #1a1a2e;")
            item_layout.addWidget(color_box)
            
            label = QLabel(name)
            label.setStyleSheet("color: #888; font-size: 10px;")
            item_layout.addWidget(label)
            
            task_legend_layout.addWidget(item_frame)
        
        task_legend_layout.addStretch()
        main_layout.addWidget(task_legend)
        
        main_layout.addStretch()
        
        layout.addWidget(main_group)

    def refresh(self):
        robot_stats = self.robot_manager.get_statistics()
        task_stats = self.task_manager.get_statistics()
        
        created = task_stats['total_created']
        completed = task_stats['total_completed']
        self.task_card.set_value(f"{created} / {completed}")
        
        completion_rate = task_stats['completion_rate']
        self.completion_card.set_value(f"{completion_rate:.1f}%")
        
        total_distance = robot_stats['total_distance']
        self.distance_card.set_value(f"{total_distance:.0f} 格")
        
        avg_execution = task_stats['avg_execution_time']
        self.efficiency_card.set_value(f"{avg_execution:.0f}s")
        
        robot_status_data = {
            'idle': robot_stats['idle_count'],
            'moving': robot_stats['moving_count'],
            'charging': robot_stats['charging_count'],
            'low_battery': robot_stats['low_battery_count'],
        }
        self.robot_status_bar.set_data(robot_status_data)
        
        task_status_data = {
            'pending': task_stats['pending_count'],
            'active': task_stats['active_count'],
            'completed': task_stats['completed_count'],
        }
        self.task_status_bar.set_data(task_status_data)

    def update_simulation_time(self, time_seconds: int):
        self.simulation_time = time_seconds
        hours = time_seconds // 3600
        minutes = (time_seconds % 3600) // 60
        seconds = time_seconds % 60
        self.time_value_label.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")

    def reset_statistics(self):
        self.robot_manager.reset_all_statistics()
        self.task_manager.reset_statistics()
        self.simulation_time = 0
        self.refresh()
        self.time_value_label.setText("00:00:00")

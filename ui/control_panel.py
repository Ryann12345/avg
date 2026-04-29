from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
    QPushButton, QGroupBox, QFrame, QSlider,
    QSpinBox, QFileDialog, QMessageBox
)
from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtGui import QFont
from typing import Optional

from .styles import COLORS


class ControlPanel(QWidget):
    play_signal = pyqtSignal()
    pause_signal = pyqtSignal()
    step_signal = pyqtSignal()
    reset_signal = pyqtSignal()
    speed_changed = pyqtSignal(int)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.is_playing = False
        self.speed_ms = 500
        
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(5, 5, 5, 5)
        
        group = QGroupBox("【控制面板】")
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
        
        play_frame = QFrame()
        play_frame.setStyleSheet("background-color: #0a0a1a; border-radius: 3px;")
        play_layout = QHBoxLayout(play_frame)
        play_layout.setContentsMargins(10, 10, 10, 10)
        
        self.play_btn = QPushButton("▶ 开始")
        self.play_btn.setMinimumHeight(40)
        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a3a2a;
                border: 2px solid #44ff44;
                border-radius: 5px;
                padding: 8px 16px;
                color: #44ff44;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #44ff44;
                color: #0a0a0f;
            }
        """)
        self.play_btn.clicked.connect(self.toggle_play)
        play_layout.addWidget(self.play_btn)
        
        self.pause_btn = QPushButton("⏸ 暂停")
        self.pause_btn.setMinimumHeight(40)
        self.pause_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a1a;
                border: 2px solid #ffaa00;
                border-radius: 5px;
                padding: 8px 16px;
                color: #ffaa00;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #ffaa00;
                color: #0a0a0f;
            }
        """)
        self.pause_btn.clicked.connect(self.on_pause)
        play_layout.addWidget(self.pause_btn)
        
        self.step_btn = QPushButton("⏭ 单步")
        self.step_btn.setMinimumHeight(40)
        self.step_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a2a3a;
                border: 2px solid #00d4ff;
                border-radius: 5px;
                padding: 8px 16px;
                color: #00d4ff;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #00d4ff;
                color: #0a0a0f;
            }
        """)
        self.step_btn.clicked.connect(self.on_step)
        play_layout.addWidget(self.step_btn)
        
        self.reset_btn = QPushButton("⟲ 重置")
        self.reset_btn.setMinimumHeight(40)
        self.reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a1a1a;
                border: 2px solid #ff4444;
                border-radius: 5px;
                padding: 8px 16px;
                color: #ff4444;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #ff4444;
                color: #0a0a0f;
            }
        """)
        self.reset_btn.clicked.connect(self.on_reset)
        play_layout.addWidget(self.reset_btn)
        
        group_layout.addWidget(play_frame)
        
        speed_frame = QFrame()
        speed_frame.setStyleSheet("background-color: #0a0a1a; border-radius: 3px;")
        speed_layout = QHBoxLayout(speed_frame)
        speed_layout.setContentsMargins(10, 10, 10, 10)
        
        speed_label = QLabel("速度:")
        speed_label.setStyleSheet("color: #888; font-size: 11px;")
        speed_layout.addWidget(speed_label)
        
        self.speed_slider = QSlider(Qt.Orientation.Horizontal)
        self.speed_slider.setRange(0, 4)
        self.speed_slider.setValue(2)
        self.speed_slider.setStyleSheet("""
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
        """)
        self.speed_slider.valueChanged.connect(self.on_speed_changed)
        speed_layout.addWidget(self.speed_slider)
        
        self.speed_value_label = QLabel("0.5s")
        self.speed_value_label.setStyleSheet("""
            color: #00d4ff;
            font-size: 12px;
            font-weight: bold;
            min-width: 50px;
        """)
        speed_layout.addWidget(self.speed_value_label)
        
        group_layout.addWidget(speed_frame)
        
        info_frame = QFrame()
        info_frame.setStyleSheet("background-color: #0a0a1a; border-radius: 3px;")
        info_layout = QVBoxLayout(info_frame)
        info_layout.setContentsMargins(10, 10, 10, 10)
        
        step_label = QLabel("【当前步骤】")
        step_label.setStyleSheet("color: #00d4ff; font-size: 11px; font-weight: bold;")
        info_layout.addWidget(step_label)
        
        self.step_info_label = QLabel("等待开始...")
        self.step_info_label.setStyleSheet("""
            color: #e0e0e0;
            font-size: 11px;
            padding: 5px;
            background-color: #0f0f1a;
            border-radius: 3px;
        """)
        self.step_info_label.setWordWrap(True)
        info_layout.addWidget(self.step_info_label)
        
        group_layout.addWidget(info_frame)
        
        help_frame = QFrame()
        help_frame.setStyleSheet("background-color: #0a0a1a; border-radius: 3px;")
        help_layout = QVBoxLayout(help_frame)
        help_layout.setContentsMargins(10, 10, 10, 10)
        
        help_label = QLabel("【操作说明】")
        help_label.setStyleSheet("color: #00d4ff; font-size: 11px; font-weight: bold;")
        help_layout.addWidget(help_label)
        
        help_text = QLabel(
            "1. 设置机器人数量并添加\n"
            "2. 导入任务或使用默认测试任务\n"
            "3. 点击开始按钮运行仿真\n"
            "4. 调整速度滑块控制仿真速度\n"
            "5. 低电量机器人会自动返回充电桩"
        )
        help_text.setStyleSheet("""
            color: #888;
            font-size: 10px;
            line-height: 1.5;
        """)
        help_layout.addWidget(help_text)
        
        group_layout.addWidget(help_frame)
        
        group_layout.addStretch()
        
        layout.addWidget(group)

    def toggle_play(self):
        if self.is_playing:
            self.on_pause()
        else:
            self.on_play()

    def on_play(self):
        self.is_playing = True
        self.play_btn.setText("⏸ 暂停")
        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: #3a3a1a;
                border: 2px solid #ffaa00;
                border-radius: 5px;
                padding: 8px 16px;
                color: #ffaa00;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #ffaa00;
                color: #0a0a0f;
            }
        """)
        self.play_signal.emit()

    def on_pause(self):
        self.is_playing = False
        self.play_btn.setText("▶ 开始")
        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a3a2a;
                border: 2px solid #44ff44;
                border-radius: 5px;
                padding: 8px 16px;
                color: #44ff44;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #44ff44;
                color: #0a0a0f;
            }
        """)
        self.pause_signal.emit()

    def on_step(self):
        self.step_signal.emit()

    def on_reset(self):
        self.is_playing = False
        self.play_btn.setText("▶ 开始")
        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a3a2a;
                border: 2px solid #44ff44;
                border-radius: 5px;
                padding: 8px 16px;
                color: #44ff44;
                font-weight: bold;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #44ff44;
                color: #0a0a0f;
            }
        """)
        self.reset_signal.emit()

    def on_speed_changed(self, value: int):
        speeds = [1000, 750, 500, 250, 100]
        labels = ["1.0s", "0.75s", "0.5s", "0.25s", "0.1s"]
        
        if 0 <= value < len(speeds):
            self.speed_ms = speeds[value]
            self.speed_value_label.setText(labels[value])
            self.speed_changed.emit(self.speed_ms)

    def set_step_info(self, info: str):
        self.step_info_label.setText(info)

    def get_speed_ms(self) -> int:
        return self.speed_ms

    def is_running(self) -> bool:
        return self.is_playing

import sys
import os
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QSplitter, QMessageBox, QStatusBar, QMenuBar,
    QMenu, QFileDialog, QApplication
)
from PyQt6.QtCore import Qt, QTimer, QPoint
from PyQt6.QtGui import QAction, QKeySequence, QFont
from typing import Optional, List, Tuple

from map.grid_map import GridMap, CellType
from pathfinding.astar import AStarPathfinder
from robot.robot import RobotManager, Robot, RobotStatus
from task.task_manager import TaskManager, Task, TaskStatus, TaskType
from ui.styles import get_dark_style, COLORS
from ui.map_view import MapViewPanel
from ui.task_panel import TaskQueuePanel
from ui.robot_panel import RobotStatusPanel
from ui.stats_panel import StatsPanel
from ui.control_panel import ControlPanel


class SimulationEngine:
    def __init__(
        self,
        grid_map: GridMap,
        pathfinder: AStarPathfinder,
        robot_manager: RobotManager,
        task_manager: TaskManager
    ):
        self.map = grid_map
        self.pathfinder = pathfinder
        self.robot_manager = robot_manager
        self.task_manager = task_manager
        
        self.simulation_step = 0
        self.is_running = False
        self.step_info = ""
        
        self.low_battery_threshold = 20.0

    def step(self) -> str:
        self.simulation_step += 1
        info_parts = []
        
        assigned = self.task_manager.find_and_assign_tasks()
        if assigned > 0:
            info_parts.append(f"分配了 {assigned} 个任务")
        
        self._plan_robot_paths()
        
        self._avoid_collisions()
        
        self._move_robots()
        
        self._check_arrivals()
        
        self._check_battery()
        
        self._update_tasks()
        
        if not info_parts:
            info_parts.append(f"仿真步数: {self.simulation_step}")
        
        self.step_info = " | ".join(info_parts)
        return self.step_info

    def _plan_robot_paths(self):
        for robot in self.robot_manager.get_all_robots():
            if robot.status == RobotStatus.IDLE:
                continue
            
            if robot.path and robot.current_path_index < len(robot.path):
                continue
            
            if robot.is_low_battery and not robot.is_returning_to_charge:
                self._plan_charging_path(robot)
                continue
            
            if robot.is_returning_to_charge:
                continue
            
            if robot.current_task:
                self._plan_task_path(robot)

    def _plan_charging_path(self, robot):
        current_pos = robot.get_position()
        
        other_positions = [
            r.get_position() for r in self.robot_manager.get_all_robots() 
            if r != robot
        ]
        
        path = self.pathfinder.find_path_to_nearest_charger(
            current_pos, avoid_positions=other_positions
        )
        
        if path:
            robot.set_path(path)
            robot.is_returning_to_charge = True
            robot.status = RobotStatus.RETURNING
            
            if robot.current_task and not robot.saved_task:
                robot.saved_task = robot.current_task
                robot.saved_path_index = robot.current_path_index

    def _plan_task_path(self, robot: Robot):
        task = robot.current_task
        if not task:
            return
        
        current_pos = robot.get_position()
        
        other_positions = [
            r.get_position() for r in self.robot_manager.get_all_robots() 
            if r != robot
        ]
        
        if not robot.carrying_shelf:
            if task.pickup_position and current_pos != task.pickup_position:
                path = self.pathfinder.find_path(
                    current_pos, task.pickup_position, avoid_positions=other_positions
                )
                if path:
                    robot.set_path(path)
                    task.current_step = 1
                    return
                else:
                    robot.status = RobotStatus.WAITING
            elif task.pickup_position and current_pos == task.pickup_position:
                robot.carrying_shelf = True
                robot.status = RobotStatus.LOADING
                return
        else:
            if task.delivery_position and current_pos != task.delivery_position:
                path = self.pathfinder.find_path(
                    current_pos, task.delivery_position, avoid_positions=other_positions
                )
                if path:
                    robot.set_path(path)
                    task.current_step = 2
                    return
                else:
                    robot.status = RobotStatus.WAITING
            elif task.delivery_position and current_pos == task.delivery_position:
                robot.carrying_shelf = False
                robot.status = RobotStatus.UNLOADING
                return

    def _avoid_collisions(self):
        robots = self.robot_manager.get_all_robots()
        
        for robot in robots:
            next_pos = robot.get_next_position()
            if not next_pos:
                continue
            
            if self.robot_manager.check_collision(next_pos, exclude_robot=robot):
                robot.status = RobotStatus.WAITING
                continue
            
            if self.robot_manager.check_future_collision(next_pos, exclude_robot=robot):
                other_robot = None
                for r in robots:
                    if r != robot and r.get_next_position() == next_pos:
                        other_robot = r
                        break
                
                if other_robot:
                    if robot.id > other_robot.id:
                        robot.status = RobotStatus.WAITING

    def _move_robots(self):
        for robot in self.robot_manager.get_all_robots():
            if robot.status == RobotStatus.WAITING:
                continue
            
            if robot.status == RobotStatus.CHARGING:
                continue
            
            if robot.status in [RobotStatus.LOADING, RobotStatus.UNLOADING]:
                continue
            
            next_pos = robot.get_next_position()
            if not next_pos:
                continue
            
            if self.robot_manager.check_collision(next_pos, exclude_robot=robot):
                robot.status = RobotStatus.WAITING
                continue
            
            has_more = robot.move_along_path()
            robot.status = RobotStatus.MOVING

    def _check_arrivals(self):
        for robot in self.robot_manager.get_all_robots():
            if robot.status == RobotStatus.CHARGING:
                is_full = robot.charge()
                if is_full:
                    robot.status = RobotStatus.IDLE
                    robot.is_returning_to_charge = False
                    robot.is_low_battery = False
                    
                    if robot.saved_task:
                        robot.current_task = robot.saved_task
                        robot.saved_task = None
                        robot.status = RobotStatus.MOVING
                continue
            
            if robot.is_returning_to_charge and robot.has_reached_target():
                pos = robot.get_position()
                if self.map.get_cell(pos[0], pos[1]) == CellType.CHARGER:
                    robot.status = RobotStatus.CHARGING
                    robot.path = []
                    robot.target_position = None
                    continue
            
            if robot.status == RobotStatus.LOADING:
                if robot.current_task:
                    robot.status = RobotStatus.MOVING
                continue
            
            if robot.status == RobotStatus.UNLOADING:
                if robot.current_task:
                    self.task_manager.complete_task(
                        robot.current_task, completed_time=self.simulation_step
                    )
                continue

    def _check_battery(self):
        for robot in self.robot_manager.get_all_robots():
            battery_pct = robot.get_battery_percentage()
            
            if battery_pct <= self.low_battery_threshold:
                robot.is_low_battery = True
                
                if not robot.is_returning_to_charge and robot.status != RobotStatus.CHARGING:
                    current_pos = robot.get_position()
                    
                    if self.map.get_cell(current_pos[0], current_pos[1]) == CellType.CHARGER:
                        robot.status = RobotStatus.CHARGING
                    else:
                        self._plan_charging_path(robot)

    def _update_tasks(self):
        for task in self.task_manager.get_active_tasks():
            if task.assigned_robot_id:
                task.status = TaskStatus.EXECUTING
                
                if task.start_time == 0:
                    task.start_time = self.simulation_step

    def reset(self):
        self.simulation_step = 0
        self.is_running = False
        self.step_info = ""
        
        for robot in self.robot_manager.get_all_robots():
            robot.battery = robot.max_battery
            robot.is_low_battery = False
            robot.is_returning_to_charge = False
            robot.carrying_shelf = False
            robot.current_task = None
            robot.saved_task = None
            robot.path = []
            robot.target_position = None
            robot.status = RobotStatus.IDLE
            robot.current_path_index = 0
            robot.total_distance_traveled = 0
            robot.tasks_completed = 0
            robot.total_charging_time = 0
        
        self.task_manager.clear_all()
        
        self.pathfinder.clear_cache()

    def get_step_info(self) -> str:
        return self.step_info

    def get_simulation_step(self) -> int:
        return self.simulation_step


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("AGV 仓库路径规划模拟器 - 数字孪生大屏")
        self.setMinimumSize(1400, 900)
        
        self._init_core()
        self._init_ui()
        self._init_menu()
        self._init_status_bar()
        self._init_signals()
        
        self.simulation_timer = QTimer(self)
        self.simulation_timer.timeout.connect(self._on_simulation_step)
        
        self._load_default_data()

    def _init_core(self):
        self.map = GridMap()
        self.pathfinder = AStarPathfinder(self.map)
        self.robot_manager = RobotManager(self.map, self.pathfinder)
        self.task_manager = TaskManager(self.map, self.robot_manager)
        self.simulation_engine = SimulationEngine(
            self.map, self.pathfinder, self.robot_manager, self.task_manager
        )

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(5, 5, 5, 5)
        main_layout.setSpacing(5)
        
        left_splitter = QSplitter(Qt.Orientation.Vertical)
        left_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #1a1a2e;
            }
        """)
        
        self.control_panel = ControlPanel()
        left_splitter.addWidget(self.control_panel)
        
        self.stats_panel = StatsPanel(self.robot_manager, self.task_manager)
        left_splitter.addWidget(self.stats_panel)
        
        left_splitter.setSizes([400, 300])
        
        center_splitter = QSplitter(Qt.Orientation.Horizontal)
        center_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #1a1a2e;
            }
        """)
        
        center_splitter.addWidget(left_splitter)
        
        self.map_view = MapViewPanel(self.map, self.robot_manager)
        center_splitter.addWidget(self.map_view)
        
        center_splitter.setSizes([320, 700])
        
        right_splitter = QSplitter(Qt.Orientation.Vertical)
        right_splitter.setStyleSheet("""
            QSplitter::handle {
                background-color: #1a1a2e;
            }
        """)
        
        self.task_panel = TaskQueuePanel(self.task_manager)
        right_splitter.addWidget(self.task_panel)
        
        self.robot_panel = RobotStatusPanel(self.robot_manager)
        right_splitter.addWidget(self.robot_panel)
        
        right_splitter.setSizes([380, 320])
        
        main_layout.addWidget(center_splitter)
        main_layout.addWidget(right_splitter)
        
        self.setStyleSheet(get_dark_style())

    def _init_menu(self):
        menubar = self.menuBar()
        
        file_menu = menubar.addMenu("文件(&F)")
        
        import_map_action = QAction("导入地图", self)
        import_map_action.setShortcut(QKeySequence.StandardKey.Open)
        import_map_action.triggered.connect(self._import_map)
        file_menu.addAction(import_map_action)
        
        import_tasks_action = QAction("导入任务", self)
        import_tasks_action.triggered.connect(self._import_tasks)
        file_menu.addAction(import_tasks_action)
        
        file_menu.addSeparator()
        
        export_map_action = QAction("导出地图", self)
        export_map_action.triggered.connect(self._export_map)
        file_menu.addAction(export_map_action)
        
        export_tasks_action = QAction("导出任务", self)
        export_tasks_action.triggered.connect(self._export_tasks)
        file_menu.addAction(export_tasks_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.setShortcut(QKeySequence.StandardKey.Quit)
        exit_action.triggered.connect(self.close)
        file_menu.addAction(exit_action)
        
        view_menu = menubar.addMenu("视图(&V)")
        
        show_paths_action = QAction("显示路径", self)
        show_paths_action.setCheckable(True)
        show_paths_action.setChecked(True)
        show_paths_action.triggered.connect(self._toggle_paths)
        view_menu.addAction(show_paths_action)
        
        show_robot_info_action = QAction("显示机器人信息", self)
        show_robot_info_action.setCheckable(True)
        show_robot_info_action.setChecked(True)
        show_robot_info_action.triggered.connect(self._toggle_robot_info)
        view_menu.addAction(show_robot_info_action)
        
        help_menu = menubar.addMenu("帮助(&H)")
        
        about_action = QAction("关于", self)
        about_action.triggered.connect(self._show_about)
        help_menu.addAction(about_action)

    def _init_status_bar(self):
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.setStyleSheet("""
            QStatusBar {
                background-color: #1a1a2e;
                color: #00d4ff;
                font-size: 11px;
            }
        """)
        self.status_bar.showMessage("就绪 - 准备开始仿真")

    def _init_signals(self):
        self.control_panel.play_signal.connect(self._start_simulation)
        self.control_panel.pause_signal.connect(self._pause_simulation)
        self.control_panel.step_signal.connect(self._single_step)
        self.control_panel.reset_signal.connect(self._reset_simulation)
        self.control_panel.speed_changed.connect(self._update_simulation_speed)

    def _load_default_data(self):
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        
        default_map_path = os.path.join(data_dir, "default_map.json")
        if os.path.exists(default_map_path):
            self.map.load_from_file(default_map_path)
            self.map_view.refresh()
        
        default_tasks_path = os.path.join(data_dir, "test_tasks.json")
        if os.path.exists(default_tasks_path):
            self.task_manager.load_tasks_from_file(default_tasks_path)
        
        self.robot_manager.create_robot(x=1, y=0)
        self.robot_manager.create_robot(x=1, y=14)
        self.robot_manager.create_robot(x=18, y=0)
        
        self._refresh_all()

    def _start_simulation(self):
        speed = self.control_panel.get_speed_ms()
        self.simulation_timer.start(speed)
        self.simulation_engine.is_running = True
        self.status_bar.showMessage(f"仿真运行中 - 速度: {speed}ms/步")

    def _pause_simulation(self):
        self.simulation_timer.stop()
        self.simulation_engine.is_running = False
        self.status_bar.showMessage("仿真已暂停")

    def _single_step(self):
        self._on_simulation_step()

    def _reset_simulation(self):
        self.simulation_timer.stop()
        self.simulation_engine.reset()
        self.stats_panel.update_simulation_time(0)
        self.control_panel.set_step_info("已重置 - 准备开始仿真")
        self.status_bar.showMessage("仿真已重置")
        
        self._load_default_data()
        self._refresh_all()

    def _update_simulation_speed(self, speed_ms: int):
        if self.simulation_timer.isActive():
            self.simulation_timer.setInterval(speed_ms)
            self.status_bar.showMessage(f"仿真运行中 - 速度: {speed_ms}ms/步")

    def _on_simulation_step(self):
        info = self.simulation_engine.step()
        self.control_panel.set_step_info(info)
        
        step = self.simulation_engine.get_simulation_step()
        self.stats_panel.update_simulation_time(step)
        
        self._refresh_all()

    def _refresh_all(self):
        self.map_view.refresh()
        self.task_panel.refresh()
        self.robot_panel.refresh()
        self.stats_panel.refresh()

    def _import_map(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入地图文件", "", "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            if self.map.load_from_file(file_path):
                self.map_view.refresh()
                QMessageBox.information(self, "成功", "地图导入成功！")
            else:
                QMessageBox.warning(self, "失败", "地图导入失败！")

    def _import_tasks(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入任务文件", "", "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            if self.task_manager.load_tasks_from_file(file_path):
                self.task_panel.refresh()
                QMessageBox.information(self, "成功", "任务导入成功！")
            else:
                QMessageBox.warning(self, "失败", "任务导入失败！")

    def _export_map(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出地图文件", "", "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            if self.map.save_to_file(file_path):
                QMessageBox.information(self, "成功", "地图导出成功！")
            else:
                QMessageBox.warning(self, "失败", "地图导出失败！")

    def _export_tasks(self):
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出任务文件", "", "JSON文件 (*.json);;所有文件 (*.*)"
        )
        
        if file_path:
            if self.task_manager.save_tasks_to_file(file_path):
                QMessageBox.information(self, "成功", "任务导出成功！")
            else:
                QMessageBox.warning(self, "失败", "任务导出失败！")

    def _toggle_paths(self, show: bool):
        self.map_view.toggle_paths(show)

    def _toggle_robot_info(self, show: bool):
        self.map_view.toggle_robot_info(show)

    def _show_about(self):
        QMessageBox.about(
            self,
            "关于 AGV 仓库路径规划模拟器",
            """
            <h3>AGV 仓库路径规划模拟器 v1.0</h3>
            <p>一个用于模拟仓库中AGV机器人路径规划的数字孪生大屏应用。</p>
            
            <h4>主要功能：</h4>
            <ul>
                <li>2D网格地图展示货架、障碍、充电桩和订单点</li>
                <li>支持设置机器人数量和导入测试任务</li>
                <li>A* 路径规划算法</li>
                <li>智能避障和碰撞检测</li>
                <li>电量消耗和低电量自动回充</li>
                <li>任务队列管理和分配</li>
                <li>实时效率统计和机器人状态监控</li>
            </ul>
            
            <h4>操作说明：</h4>
            <ol>
                <li>添加机器人到系统</li>
                <li>导入任务或使用默认测试任务</li>
                <li>点击开始按钮运行仿真</li>
                <li>调整速度滑块控制仿真速度</li>
                <li>观察机器人移动、取货、送货和充电</li>
            </ol>
            
            <p style='color: #888;'>基于 PyQt6 开发 | 深色工业数字孪生大屏风格</p>
            """
        )

    def closeEvent(self, event):
        self.simulation_timer.stop()
        event.accept()

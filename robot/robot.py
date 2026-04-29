from enum import Enum
from typing import List, Tuple, Optional, Any
from map.grid_map import GridMap, CellType
from pathfinding.astar import AStarPathfinder


class RobotStatus(Enum):
    IDLE = "idle"
    MOVING = "moving"
    LOADING = "loading"
    UNLOADING = "unloading"
    CHARGING = "charging"
    RETURNING = "returning"
    WAITING = "waiting"


class Robot:
    def __init__(
        self,
        robot_id: int,
        x: int = 0,
        y: int = 0,
        max_battery: float = 100.0,
        battery_drain_rate: float = 0.5,
        charging_rate: float = 5.0,
        low_battery_threshold: float = 20.0
    ):
        self.id = robot_id
        self.x = x
        self.y = y
        self.status: RobotStatus = RobotStatus.IDLE
        
        self.max_battery = max_battery
        self.battery = max_battery
        self.battery_drain_rate = battery_drain_rate
        self.charging_rate = charging_rate
        self.low_battery_threshold = low_battery_threshold
        
        self.path: List[Tuple[int, int]] = []
        self.current_path_index: int = 0
        self.target_position: Optional[Tuple[int, int]] = None
        
        self.carrying_shelf: bool = False
        self.current_task: Optional[Any] = None
        
        self.total_distance_traveled: float = 0.0
        self.tasks_completed: int = 0
        self.total_charging_time: int = 0
        
        self.is_low_battery: bool = False
        self.is_returning_to_charge: bool = False
        self.saved_task: Optional[Any] = None
        self.saved_path_index: int = 0

    def update_position(self, x: int, y: int):
        old_x, old_y = self.x, self.y
        self.x = x
        self.y = y
        
        distance = abs(x - old_x) + abs(y - old_y)
        self.total_distance_traveled += distance
        
        if distance > 0:
            self._drain_battery(distance)

    def _drain_battery(self, distance: float):
        drain = distance * self.battery_drain_rate
        self.battery = max(0.0, self.battery - drain)
        
        if self.battery <= self.low_battery_threshold:
            self.is_low_battery = True
        else:
            self.is_low_battery = False

    def charge(self):
        self.battery = min(self.max_battery, self.battery + self.charging_rate)
        self.total_charging_time += 1
        
        if self.battery >= self.max_battery * 0.9:
            return True
        return False

    def set_path(self, path: List[Tuple[int, int]]):
        self.path = path
        self.current_path_index = 0
        if path:
            self.target_position = path[-1]

    def move_along_path(self) -> bool:
        if not self.path or self.current_path_index >= len(self.path):
            return False
        
        next_x, next_y = self.path[self.current_path_index]
        self.update_position(next_x, next_y)
        self.current_path_index += 1
        
        return self.current_path_index < len(self.path)

    def get_next_position(self) -> Optional[Tuple[int, int]]:
        if not self.path or self.current_path_index >= len(self.path):
            return None
        return self.path[self.current_path_index]

    def has_reached_target(self) -> bool:
        if not self.target_position:
            return True
        return (self.x, self.y) == self.target_position

    def get_position(self) -> Tuple[int, int]:
        return (self.x, self.y)

    def get_status_text(self) -> str:
        status_map = {
            RobotStatus.IDLE: "空闲",
            RobotStatus.MOVING: "移动中",
            RobotStatus.LOADING: "取货中",
            RobotStatus.UNLOADING: "卸货中",
            RobotStatus.CHARGING: "充电中",
            RobotStatus.RETURNING: "回充中",
            RobotStatus.WAITING: "等待中"
        }
        return status_map.get(self.status, "未知")

    def get_battery_percentage(self) -> float:
        return (self.battery / self.max_battery) * 100

    def get_battery_color(self) -> str:
        percentage = self.get_battery_percentage()
        if percentage <= 20:
            return "#ff4444"
        elif percentage <= 50:
            return "#ffaa00"
        else:
            return "#44ff44"

    def reset_statistics(self):
        self.total_distance_traveled = 0.0
        self.tasks_completed = 0
        self.total_charging_time = 0

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'x': self.x,
            'y': self.y,
            'status': self.status.value,
            'battery': self.battery,
            'max_battery': self.max_battery,
            'is_low_battery': self.is_low_battery,
            'carrying_shelf': self.carrying_shelf,
            'path': self.path,
            'current_path_index': self.current_path_index,
            'target_position': self.target_position,
            'total_distance_traveled': self.total_distance_traveled,
            'tasks_completed': self.tasks_completed,
            'total_charging_time': self.total_charging_time
        }

    def from_dict(self, data: dict):
        self.id = data.get('id', self.id)
        self.x = data.get('x', self.x)
        self.y = data.get('y', self.y)
        self.status = RobotStatus(data.get('status', 'idle'))
        self.battery = data.get('battery', self.battery)
        self.max_battery = data.get('max_battery', self.max_battery)
        self.is_low_battery = data.get('is_low_battery', False)
        self.carrying_shelf = data.get('carrying_shelf', False)
        self.path = data.get('path', [])
        self.current_path_index = data.get('current_path_index', 0)
        self.target_position = data.get('target_position')
        self.total_distance_traveled = data.get('total_distance_traveled', 0.0)
        self.tasks_completed = data.get('tasks_completed', 0)
        self.total_charging_time = data.get('total_charging_time', 0)


class RobotManager:
    def __init__(self, map_instance: GridMap, pathfinder: AStarPathfinder):
        self.map = map_instance
        self.pathfinder = pathfinder
        self.robots: List[Robot] = []
        self.next_robot_id = 1

    def create_robot(
        self,
        x: Optional[int] = None,
        y: Optional[int] = None,
        max_battery: float = 100.0,
        battery_drain_rate: float = 0.5,
        charging_rate: float = 5.0
    ) -> Robot:
        if x is None or y is None:
            position = self.map.get_random_empty_position()
            if position:
                x, y = position
            else:
                x, y = 0, 0
        
        robot = Robot(
            robot_id=self.next_robot_id,
            x=x,
            y=y,
            max_battery=max_battery,
            battery_drain_rate=battery_drain_rate,
            charging_rate=charging_rate
        )
        self.robots.append(robot)
        self.next_robot_id += 1
        return robot

    def remove_robot(self, robot_id: int) -> bool:
        for robot in self.robots:
            if robot.id == robot_id:
                self.robots.remove(robot)
                return True
        return False

    def get_robot_by_id(self, robot_id: int) -> Optional[Robot]:
        for robot in self.robots:
            if robot.id == robot_id:
                return robot
        return None

    def get_all_robots(self) -> List[Robot]:
        return self.robots

    def get_robots_by_status(self, status: RobotStatus) -> List[Robot]:
        return [robot for robot in self.robots if robot.status == status]

    def get_idle_robots(self) -> List[Robot]:
        return self.get_robots_by_status(RobotStatus.IDLE)

    def get_all_positions(self) -> List[Tuple[int, int]]:
        return [robot.get_position() for robot in self.robots]

    def get_future_positions(self) -> List[Tuple[int, int]]:
        positions = []
        for robot in self.robots:
            if robot.path and robot.current_path_index < len(robot.path):
                positions.append(robot.get_next_position())
        return positions

    def check_collision(self, position: Tuple[int, int], exclude_robot: Optional[Robot] = None) -> bool:
        for robot in self.robots:
            if exclude_robot and robot == exclude_robot:
                continue
            if robot.get_position() == position:
                return True
        return False

    def check_future_collision(
        self,
        position: Tuple[int, int],
        exclude_robot: Optional[Robot] = None
    ) -> bool:
        for robot in self.robots:
            if exclude_robot and robot == exclude_robot:
                continue
            next_pos = robot.get_next_position()
            if next_pos == position:
                return True
        return False

    def get_robot_at_position(self, position: Tuple[int, int]) -> Optional[Robot]:
        for robot in self.robots:
            if robot.get_position() == position:
                return robot
        return None

    def update_all(self):
        pass

    def get_statistics(self) -> dict:
        total_distance = sum(robot.total_distance_traveled for robot in self.robots)
        total_tasks = sum(robot.tasks_completed for robot in self.robots)
        total_charging_time = sum(robot.total_charging_time for robot in self.robots)
        
        idle_count = len(self.get_robots_by_status(RobotStatus.IDLE))
        moving_count = len(self.get_robots_by_status(RobotStatus.MOVING))
        charging_count = len(self.get_robots_by_status(RobotStatus.CHARGING))
        low_battery_count = sum(1 for robot in self.robots if robot.is_low_battery)
        
        avg_battery = 0.0
        if self.robots:
            avg_battery = sum(robot.get_battery_percentage() for robot in self.robots) / len(self.robots)
        
        return {
            'total_robots': len(self.robots),
            'total_distance': total_distance,
            'total_tasks': total_tasks,
            'total_charging_time': total_charging_time,
            'idle_count': idle_count,
            'moving_count': moving_count,
            'charging_count': charging_count,
            'low_battery_count': low_battery_count,
            'avg_battery': avg_battery
        }

    def reset_all_statistics(self):
        for robot in self.robots:
            robot.reset_statistics()

    def clear_all(self):
        self.robots = []
        self.next_robot_id = 1

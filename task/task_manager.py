from enum import Enum
from typing import List, Tuple, Optional, Dict, Any
import json
from map.grid_map import GridMap, CellType
from robot.robot import Robot, RobotManager, RobotStatus


class TaskStatus(Enum):
    PENDING = "pending"
    ASSIGNED = "assigned"
    EXECUTING = "executing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"


class TaskType(Enum):
    PICKUP = "pickup"
    DELIVERY = "delivery"
    TRANSPORT = "transport"


class Task:
    def __init__(
        self,
        task_id: int,
        task_type: TaskType = TaskType.TRANSPORT,
        pickup_position: Optional[Tuple[int, int]] = None,
        delivery_position: Optional[Tuple[int, int]] = None,
        priority: int = 0,
        description: str = ""
    ):
        self.id = task_id
        self.type = task_type
        self.pickup_position = pickup_position
        self.delivery_position = delivery_position
        self.priority = priority
        self.description = description
        
        self.status: TaskStatus = TaskStatus.PENDING
        self.assigned_robot_id: Optional[int] = None
        
        self.current_step: int = 0
        self.total_steps: int = 0
        
        self.created_time: int = 0
        self.start_time: int = 0
        self.completed_time: int = 0
        
        self.estimated_distance: int = 0
        self.actual_distance: int = 0

    def get_status_text(self) -> str:
        status_map = {
            TaskStatus.PENDING: "等待中",
            TaskStatus.ASSIGNED: "已分配",
            TaskStatus.EXECUTING: "执行中",
            TaskStatus.COMPLETED: "已完成",
            TaskStatus.CANCELLED: "已取消",
            TaskStatus.FAILED: "失败"
        }
        return status_map.get(self.status, "未知")

    def get_type_text(self) -> str:
        type_map = {
            TaskType.PICKUP: "取货",
            TaskType.DELIVERY: "送货",
            TaskType.TRANSPORT: "运输"
        }
        return type_map.get(self.type, "未知")

    def calculate_estimated_distance(self) -> int:
        if self.pickup_position and self.delivery_position:
            pickup_x, pickup_y = self.pickup_position
            delivery_x, delivery_y = self.delivery_position
            return abs(pickup_x - delivery_x) + abs(pickup_y - delivery_y)
        return 0

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'type': self.type.value,
            'pickup_position': self.pickup_position,
            'delivery_position': self.delivery_position,
            'priority': self.priority,
            'description': self.description,
            'status': self.status.value,
            'assigned_robot_id': self.assigned_robot_id,
            'current_step': self.current_step,
            'total_steps': self.total_steps,
            'created_time': self.created_time,
            'start_time': self.start_time,
            'completed_time': self.completed_time,
            'estimated_distance': self.estimated_distance,
            'actual_distance': self.actual_distance
        }

    @classmethod
    def from_dict(cls, data: dict) -> 'Task':
        pickup_pos = data.get('pickup_position')
        if isinstance(pickup_pos, list):
            pickup_pos = tuple(pickup_pos)
        
        delivery_pos = data.get('delivery_position')
        if isinstance(delivery_pos, list):
            delivery_pos = tuple(delivery_pos)
        
        task = cls(
            task_id=data.get('id', 0),
            task_type=TaskType(data.get('type', 'transport')),
            pickup_position=pickup_pos,
            delivery_position=delivery_pos,
            priority=data.get('priority', 0),
            description=data.get('description', '')
        )
        task.status = TaskStatus(data.get('status', 'pending'))
        task.assigned_robot_id = data.get('assigned_robot_id')
        task.current_step = data.get('current_step', 0)
        task.total_steps = data.get('total_steps', 0)
        task.created_time = data.get('created_time', 0)
        task.start_time = data.get('start_time', 0)
        task.completed_time = data.get('completed_time', 0)
        task.estimated_distance = data.get('estimated_distance', 0)
        task.actual_distance = data.get('actual_distance', 0)
        return task


class TaskManager:
    def __init__(self, map_instance: GridMap, robot_manager: RobotManager):
        self.map = map_instance
        self.robot_manager = robot_manager
        self.tasks: List[Task] = []
        self.next_task_id = 1
        
        self.total_tasks_created: int = 0
        self.total_tasks_completed: int = 0
        self.total_tasks_failed: int = 0
        
        self.total_wait_time: float = 0.0
        self.total_execution_time: float = 0.0

    def create_task(
        self,
        pickup_position: Tuple[int, int],
        delivery_position: Tuple[int, int],
        task_type: TaskType = TaskType.TRANSPORT,
        priority: int = 0,
        description: str = "",
        created_time: int = 0
    ) -> Task:
        task = Task(
            task_id=self.next_task_id,
            task_type=task_type,
            pickup_position=pickup_position,
            delivery_position=delivery_position,
            priority=priority,
            description=description
        )
        task.estimated_distance = task.calculate_estimated_distance()
        task.created_time = created_time
        self.tasks.append(task)
        self.next_task_id += 1
        self.total_tasks_created += 1
        return task

    def get_task_by_id(self, task_id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def get_tasks_by_status(self, status: TaskStatus) -> List[Task]:
        return [task for task in self.tasks if task.status == status]

    def get_pending_tasks(self) -> List[Task]:
        pending = self.get_tasks_by_status(TaskStatus.PENDING)
        pending.sort(key=lambda t: (-t.priority, t.created_time))
        return pending

    def get_active_tasks(self) -> List[Task]:
        active_statuses = [TaskStatus.ASSIGNED, TaskStatus.EXECUTING]
        return [task for task in self.tasks if task.status in active_statuses]

    def get_completed_tasks(self) -> List[Task]:
        return self.get_tasks_by_status(TaskStatus.COMPLETED)

    def assign_task(self, task: Task, robot: Robot) -> bool:
        if task.status != TaskStatus.PENDING:
            return False
        if robot.status != RobotStatus.IDLE:
            return False
        
        task.status = TaskStatus.ASSIGNED
        task.assigned_robot_id = robot.id
        task.current_step = 0
        task.total_steps = 2
        
        robot.current_task = task
        robot.status = RobotStatus.MOVING
        
        return True

    def find_and_assign_tasks(self) -> int:
        assigned_count = 0
        
        pending_tasks = self.get_pending_tasks()
        idle_robots = self.robot_manager.get_idle_robots()
        
        if not pending_tasks or not idle_robots:
            return assigned_count
        
        for robot in idle_robots:
            if not pending_tasks:
                break
            
            if robot.is_low_battery:
                continue
            
            task = pending_tasks.pop(0)
            if self.assign_task(task, robot):
                assigned_count += 1
        
        return assigned_count

    def cancel_task(self, task_id: int) -> bool:
        task = self.get_task_by_id(task_id)
        if task is None:
            return False
        if task.status in [TaskStatus.COMPLETED, TaskStatus.CANCELLED]:
            return False
        
        task.status = TaskStatus.CANCELLED
        
        if task.assigned_robot_id:
            robot = self.robot_manager.get_robot_by_id(task.assigned_robot_id)
            if robot:
                robot.current_task = None
                robot.path = []
                robot.target_position = None
                robot.status = RobotStatus.IDLE
        
        return True

    def complete_task(self, task: Task, completed_time: int = 0) -> bool:
        if task.status not in [TaskStatus.ASSIGNED, TaskStatus.EXECUTING]:
            return False
        
        task.status = TaskStatus.COMPLETED
        task.completed_time = completed_time
        self.total_tasks_completed += 1
        
        if task.assigned_robot_id:
            robot = self.robot_manager.get_robot_by_id(task.assigned_robot_id)
            if robot:
                robot.tasks_completed += 1
                robot.current_task = None
                robot.carrying_shelf = False
                robot.status = RobotStatus.IDLE
        
        if task.start_time > 0 and task.created_time > 0:
            self.total_wait_time += (task.start_time - task.created_time)
        if task.completed_time > 0 and task.start_time > 0:
            self.total_execution_time += (task.completed_time - task.start_time)
        
        return True

    def fail_task(self, task: Task, reason: str = "") -> bool:
        if task.status not in [TaskStatus.ASSIGNED, TaskStatus.EXECUTING]:
            return False
        
        task.status = TaskStatus.FAILED
        self.total_tasks_failed += 1
        
        if task.assigned_robot_id:
            robot = self.robot_manager.get_robot_by_id(task.assigned_robot_id)
            if robot:
                robot.current_task = None
                robot.path = []
                robot.target_position = None
                robot.status = RobotStatus.IDLE
        
        return True

    def get_statistics(self) -> dict:
        pending_count = len(self.get_pending_tasks())
        active_count = len(self.get_active_tasks())
        completed_count = len(self.get_completed_tasks())
        failed_count = self.total_tasks_failed
        
        avg_wait_time = 0.0
        avg_execution_time = 0.0
        
        if completed_count > 0:
            avg_wait_time = self.total_wait_time / completed_count
            avg_execution_time = self.total_execution_time / completed_count
        
        completion_rate = 0.0
        if self.total_tasks_created > 0:
            completion_rate = (self.total_tasks_completed / self.total_tasks_created) * 100
        
        return {
            'total_created': self.total_tasks_created,
            'total_completed': self.total_tasks_completed,
            'total_failed': self.total_tasks_failed,
            'pending_count': pending_count,
            'active_count': active_count,
            'completed_count': completed_count,
            'failed_count': failed_count,
            'avg_wait_time': avg_wait_time,
            'avg_execution_time': avg_execution_time,
            'completion_rate': completion_rate
        }

    def load_tasks_from_dict(self, data: List[Dict]) -> bool:
        try:
            for task_data in data:
                task = Task.from_dict(task_data)
                if task.id >= self.next_task_id:
                    self.next_task_id = task.id + 1
                self.tasks.append(task)
            return True
        except Exception as e:
            print(f"Error loading tasks from dict: {e}")
            return False

    def load_tasks_from_file(self, filepath: str) -> bool:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return self.load_tasks_from_dict(data.get('tasks', []))
        except Exception as e:
            print(f"Error loading tasks from file: {e}")
            return False

    def save_tasks_to_file(self, filepath: str) -> bool:
        try:
            data = {
                'tasks': [task.to_dict() for task in self.tasks]
            }
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving tasks to file: {e}")
            return False

    def clear_all(self):
        self.tasks = []
        self.next_task_id = 1
        self.total_tasks_created = 0
        self.total_tasks_completed = 0
        self.total_tasks_failed = 0
        self.total_wait_time = 0.0
        self.total_execution_time = 0.0

    def reset_statistics(self):
        self.total_tasks_created = 0
        self.total_tasks_completed = 0
        self.total_tasks_failed = 0
        self.total_wait_time = 0.0
        self.total_execution_time = 0.0

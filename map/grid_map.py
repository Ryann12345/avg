from enum import Enum
from typing import List, Tuple, Dict, Optional
import json


class CellType(Enum):
    EMPTY = 0
    SHELF = 1
    OBSTACLE = 2
    CHARGER = 3
    ORDER = 4
    ROBOT = 5


class GridMap:
    def __init__(self, width: int = 20, height: int = 15):
        self.width = width
        self.height = height
        self.cells: List[List[CellType]] = [
            [CellType.EMPTY for _ in range(width)] for _ in range(height)
        ]
        self.shelves: List[Tuple[int, int]] = []
        self.obstacles: List[Tuple[int, int]] = []
        self.chargers: List[Tuple[int, int]] = []
        self.orders: List[Tuple[int, int]] = []

    def set_cell(self, x: int, y: int, cell_type: CellType) -> bool:
        if not self.is_valid_position(x, y):
            return False
        
        old_type = self.cells[y][x]
        if old_type == CellType.SHELF and (x, y) in self.shelves:
            self.shelves.remove((x, y))
        elif old_type == CellType.OBSTACLE and (x, y) in self.obstacles:
            self.obstacles.remove((x, y))
        elif old_type == CellType.CHARGER and (x, y) in self.chargers:
            self.chargers.remove((x, y))
        elif old_type == CellType.ORDER and (x, y) in self.orders:
            self.orders.remove((x, y))
        
        self.cells[y][x] = cell_type
        
        if cell_type == CellType.SHELF:
            self.shelves.append((x, y))
        elif cell_type == CellType.OBSTACLE:
            self.obstacles.append((x, y))
        elif cell_type == CellType.CHARGER:
            self.chargers.append((x, y))
        elif cell_type == CellType.ORDER:
            self.orders.append((x, y))
        
        return True

    def get_cell(self, x: int, y: int) -> CellType:
        if not self.is_valid_position(x, y):
            return CellType.OBSTACLE
        return self.cells[y][x]

    def is_valid_position(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def is_passable(self, x: int, y: int) -> bool:
        if not self.is_valid_position(x, y):
            return False
        cell_type = self.cells[y][x]
        return cell_type in [CellType.EMPTY, CellType.CHARGER, CellType.ORDER]

    def get_neighbors(self, x: int, y: int) -> List[Tuple[int, int]]:
        neighbors = []
        directions = [(0, -1), (0, 1), (-1, 0), (1, 0)]
        
        for dx, dy in directions:
            nx, ny = x + dx, y + dy
            if self.is_valid_position(nx, ny) and self.is_passable(nx, ny):
                neighbors.append((nx, ny))
        
        return neighbors

    def get_random_empty_position(self) -> Optional[Tuple[int, int]]:
        import random
        empty_positions = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if self.cells[y][x] == CellType.EMPTY
        ]
        if empty_positions:
            return random.choice(empty_positions)
        return None

    def load_from_dict(self, data: Dict) -> bool:
        try:
            self.width = data.get('width', 20)
            self.height = data.get('height', 15)
            self.cells = [
                [CellType.EMPTY for _ in range(self.width)]
                for _ in range(self.height)
            ]
            self.shelves = []
            self.obstacles = []
            self.chargers = []
            self.orders = []
            
            shelves = data.get('shelves', [])
            for shelf in shelves:
                x, y = shelf['x'], shelf['y']
                self.set_cell(x, y, CellType.SHELF)
            
            obstacles = data.get('obstacles', [])
            for obstacle in obstacles:
                x, y = obstacle['x'], obstacle['y']
                self.set_cell(x, y, CellType.OBSTACLE)
            
            chargers = data.get('chargers', [])
            for charger in chargers:
                x, y = charger['x'], charger['y']
                self.set_cell(x, y, CellType.CHARGER)
            
            orders = data.get('orders', [])
            for order in orders:
                x, y = order['x'], order['y']
                self.set_cell(x, y, CellType.ORDER)
            
            return True
        except Exception as e:
            print(f"Error loading map from dict: {e}")
            return False

    def save_to_dict(self) -> Dict:
        return {
            'width': self.width,
            'height': self.height,
            'shelves': [{'x': x, 'y': y} for x, y in self.shelves],
            'obstacles': [{'x': x, 'y': y} for x, y in self.obstacles],
            'chargers': [{'x': x, 'y': y} for x, y in self.chargers],
            'orders': [{'x': x, 'y': y} for x, y in self.orders],
        }

    def load_from_file(self, filepath: str) -> bool:
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return self.load_from_dict(data)
        except Exception as e:
            print(f"Error loading map from file: {e}")
            return False

    def save_to_file(self, filepath: str) -> bool:
        try:
            data = self.save_to_dict()
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Error saving map to file: {e}")
            return False

    def clear(self):
        self.cells = [
            [CellType.EMPTY for _ in range(self.width)]
            for _ in range(self.height)
        ]
        self.shelves = []
        self.obstacles = []
        self.chargers = []
        self.orders = []

    def create_default_map(self):
        self.clear()
        for x in [2, 4, 6, 14, 16, 18]:
            for y in [2, 4, 6, 8, 10, 12]:
                self.set_cell(x, y, CellType.SHELF)
        
        for x in [8, 10, 12]:
            for y in [2, 4, 6, 8, 10, 12]:
                self.set_cell(x, y, CellType.SHELF)
        
        self.set_cell(0, 0, CellType.CHARGER)
        self.set_cell(0, self.height - 1, CellType.CHARGER)
        self.set_cell(self.width - 1, 0, CellType.CHARGER)
        self.set_cell(self.width - 1, self.height - 1, CellType.CHARGER)
        
        self.set_cell(5, 13, CellType.ORDER)
        self.set_cell(15, 13, CellType.ORDER)
        self.set_cell(10, 1, CellType.ORDER)

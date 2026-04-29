import heapq
from typing import List, Tuple, Dict, Optional, Set
from map.grid_map import GridMap, CellType


class Node:
    def __init__(self, x: int, y: int, g: float = 0, h: float = 0, parent=None):
        self.x = x
        self.y = y
        self.g = g
        self.h = h
        self.f = g + h
        self.parent = parent

    def __lt__(self, other):
        return self.f < other.f

    def __eq__(self, other):
        if isinstance(other, Node):
            return self.x == other.x and self.y == other.y
        return False

    def __hash__(self):
        return hash((self.x, self.y))


class AStarPathfinder:
    def __init__(self, map_instance: GridMap):
        self.map = map_instance
        self.explored_nodes: Set[Tuple[int, int]] = set()
        self.path_cache: Dict[Tuple[Tuple[int, int], Tuple[int, int]], List[Tuple[int, int]]] = {}

    def heuristic(self, start: Tuple[int, int], end: Tuple[int, int]) -> float:
        dx = abs(end[0] - start[0])
        dy = abs(end[1] - start[1])
        return dx + dy

    def find_path(
        self,
        start: Tuple[int, int],
        end: Tuple[int, int],
        avoid_positions: Optional[List[Tuple[int, int]]] = None
    ) -> Optional[List[Tuple[int, int]]]:
        if isinstance(start, list):
            start = tuple(start)
        if isinstance(end, list):
            end = tuple(end)
        
        cache_key = (start, end)
        if cache_key in self.path_cache:
            return self.path_cache[cache_key][:]
        
        avoid = set(avoid_positions) if avoid_positions else set()
        
        if not self.map.is_valid_position(start[0], start[1]):
            return None
        if not self.map.is_valid_position(end[0], end[1]):
            return None
        
        if not self.map.is_passable(end[0], end[1]):
            if self.map.get_cell(end[0], end[1]) not in [CellType.SHELF, CellType.ORDER]:
                return None
        
        if start in avoid or end in avoid:
            return None
        
        open_list: List[Node] = []
        closed_set: Set[Tuple[int, int]] = set()
        
        start_node = Node(
            x=start[0],
            y=start[1],
            g=0,
            h=self.heuristic(start, end)
        )
        heapq.heappush(open_list, start_node)
        
        node_dict: Dict[Tuple[int, int], Node] = {
            (start_node.x, start_node.y): start_node
        }
        
        self.explored_nodes = set()
        
        while open_list:
            current_node = heapq.heappop(open_list)
            current_pos = (current_node.x, current_node.y)
            
            if current_pos in closed_set:
                continue
            
            closed_set.add(current_pos)
            self.explored_nodes.add(current_pos)
            
            if current_pos == end:
                path = self._reconstruct_path(current_node)
                if len(path) > 0:
                    self.path_cache[cache_key] = path[:]
                return path
            
            neighbors = self.map.get_neighbors(current_node.x, current_node.y)
            
            for neighbor_pos in neighbors:
                if neighbor_pos in closed_set:
                    continue
                if neighbor_pos in avoid:
                    continue
                
                tentative_g = current_node.g + 1
                tentative_h = self.heuristic(neighbor_pos, end)
                tentative_f = tentative_g + tentative_h
                
                neighbor_key = neighbor_pos
                
                if neighbor_key not in node_dict or tentative_g < node_dict[neighbor_key].g:
                    neighbor_node = Node(
                        x=neighbor_pos[0],
                        y=neighbor_pos[1],
                        g=tentative_g,
                        h=tentative_h,
                        parent=current_node
                    )
                    node_dict[neighbor_key] = neighbor_node
                    heapq.heappush(open_list, neighbor_node)
        
        return None

    def _reconstruct_path(self, node: Node) -> List[Tuple[int, int]]:
        path = []
        current = node
        while current is not None:
            path.append((current.x, current.y))
            current = current.parent
        path.reverse()
        return path

    def find_nearest_charger(self, position: Tuple[int, int]) -> Optional[Tuple[int, int]]:
        if not self.map.chargers:
            return None
        
        nearest = None
        min_distance = float('inf')
        
        for charger in self.map.chargers:
            distance = self.heuristic(position, charger)
            if distance < min_distance:
                min_distance = distance
                nearest = charger
        
        return nearest

    def find_path_to_nearest_charger(
        self,
        position: Tuple[int, int],
        avoid_positions: Optional[List[Tuple[int, int]]] = None
    ) -> Optional[List[Tuple[int, int]]]:
        nearest_charger = self.find_nearest_charger(position)
        if nearest_charger is None:
            return None
        
        return self.find_path(position, nearest_charger, avoid_positions)

    def get_explored_nodes(self) -> Set[Tuple[int, int]]:
        return self.explored_nodes

    def clear_cache(self):
        self.path_cache.clear()
        self.explored_nodes = set()

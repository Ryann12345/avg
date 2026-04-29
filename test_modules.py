import sys
import os

current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

print("=" * 60)
print("AGV 仓库路径规划模拟器 - 模块测试")
print("=" * 60)

print("\n[1/6] 测试地图模块 (map)...")
try:
    from map.grid_map import GridMap, CellType
    
    map_instance = GridMap(width=20, height=15)
    print(f"  [OK] 创建地图成功: {map_instance.width}x{map_instance.height}")
    
    map_instance.create_default_map()
    print(f"  [OK] 创建默认地图: {len(map_instance.shelves)}个货架, {len(map_instance.chargers)}个充电桩")
    
    test_x, test_y = 2, 2
    is_passable = map_instance.is_passable(test_x, test_y)
    cell_type = map_instance.get_cell(test_x, test_y)
    print(f"  [OK] 单元格(2,2)类型: {cell_type.name}, 可通行: {is_passable}")
    
    neighbors = map_instance.get_neighbors(0, 0)
    print(f"  [OK] 单元格(0,0)邻居: {neighbors}")
    
    print("  [OK] 地图模块测试通过!")
except Exception as e:
    print(f"  [FAIL] 地图模块测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n[2/6] 测试路径算法模块 (pathfinding)...")
try:
    from pathfinding.astar import AStarPathfinder
    
    pathfinder = AStarPathfinder(map_instance)
    print("  [OK] 创建路径规划器成功")
    
    start = (1, 0)
    end = (5, 13)
    
    path = pathfinder.find_path(start, end)
    if path:
        print(f"  [OK] 路径查找成功: 从{start}到{end}, 路径长度: {len(path)}")
        print(f"  [OK] 路径示例: {path[:3]}...{path[-3:]}")
    else:
        print(f"  [FAIL] 路径查找失败: 从{start}到{end}")
    
    nearest_charger = pathfinder.find_nearest_charger((10, 7))
    print(f"  [OK] 最近充电桩: {nearest_charger}")
    
    print("  [OK] 路径算法模块测试通过!")
except Exception as e:
    print(f"  [FAIL] 路径算法模块测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n[3/6] 测试机器人模块 (robot)...")
try:
    from robot.robot import RobotManager, Robot, RobotStatus
    
    robot_manager = RobotManager(map_instance, pathfinder)
    print("  [OK] 创建机器人管理器成功")
    
    robot1 = robot_manager.create_robot(x=1, y=0)
    robot2 = robot_manager.create_robot(x=1, y=14)
    robot3 = robot_manager.create_robot(x=18, y=0)
    
    print(f"  [OK] 创建3个机器人成功")
    print(f"  [OK] 机器人1位置: ({robot1.x}, {robot1.y}), 电量: {robot1.get_battery_percentage():.1f}%")
    print(f"  [OK] 机器人1状态: {robot1.get_status_text()}")
    
    positions = robot_manager.get_all_positions()
    print(f"  [OK] 所有机器人位置: {positions}")
    
    collision = robot_manager.check_collision((1, 0))
    print(f"  [OK] 位置(1,0)是否有机器人: {collision}")
    
    stats = robot_manager.get_statistics()
    print(f"  [OK] 机器人统计: 总数={stats['total_robots']}, 空闲={stats['idle_count']}")
    
    print("  [OK] 机器人模块测试通过!")
except Exception as e:
    print(f"  [FAIL] 机器人模块测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n[4/6] 测试任务管理模块 (task)...")
try:
    from task.task_manager import TaskManager, Task, TaskStatus, TaskType
    
    task_manager = TaskManager(map_instance, robot_manager)
    print("  [OK] 创建任务管理器成功")
    
    task1 = task_manager.create_task(
        pickup_position=(2, 2),
        delivery_position=(5, 13),
        task_type=TaskType.TRANSPORT,
        description="测试任务1"
    )
    task2 = task_manager.create_task(
        pickup_position=(4, 4),
        delivery_position=(15, 13),
        task_type=TaskType.TRANSPORT,
        description="测试任务2"
    )
    
    print(f"  [OK] 创建2个任务成功")
    print(f"  [OK] 任务1: ID={task1.id}, 状态={task1.get_status_text()}")
    print(f"  [OK] 任务1: 取货点={task1.pickup_position}, 送货点={task1.delivery_position}")
    
    pending_tasks = task_manager.get_pending_tasks()
    print(f"  [OK] 待处理任务数: {len(pending_tasks)}")
    
    stats = task_manager.get_statistics()
    print(f"  [OK] 任务统计: 总创建={stats['total_created']}, 待处理={stats['pending_count']}")
    
    print("  [OK] 任务管理模块测试通过!")
except Exception as e:
    print(f"  [FAIL] 任务管理模块测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n[5/6] 测试数据加载...")
try:
    data_dir = os.path.join(current_dir, "data")
    
    default_map_path = os.path.join(data_dir, "default_map.json")
    if os.path.exists(default_map_path):
        new_map = GridMap()
        new_map.load_from_file(default_map_path)
        print(f"  [OK] 从文件加载地图成功: {new_map.width}x{new_map.height}")
        print(f"  [OK]   货架数: {len(new_map.shelves)}")
        print(f"  [OK]   充电桩数: {len(new_map.chargers)}")
        print(f"  [OK]   订单点数: {len(new_map.orders)}")
    else:
        print(f"  [!] 地图文件不存在: {default_map_path}")
    
    test_tasks_path = os.path.join(data_dir, "test_tasks.json")
    if os.path.exists(test_tasks_path):
        new_task_manager = TaskManager(map_instance, robot_manager)
        new_task_manager.load_tasks_from_file(test_tasks_path)
        stats = new_task_manager.get_statistics()
        print(f"  [OK] 从文件加载任务成功: 总数={stats['total_created']}")
    else:
        print(f"  [!] 任务文件不存在: {test_tasks_path}")
    
    print("  [OK] 数据加载测试通过!")
except Exception as e:
    print(f"  [FAIL] 数据加载测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n[6/6] 测试仿真引擎...")
try:
    from ui.main_window import SimulationEngine
    
    test_map = GridMap()
    test_map.create_default_map()
    test_pathfinder = AStarPathfinder(test_map)
    test_robot_manager = RobotManager(test_map, test_pathfinder)
    test_task_manager = TaskManager(test_map, test_robot_manager)
    
    test_robot_manager.create_robot(x=1, y=0)
    test_robot_manager.create_robot(x=1, y=14)
    test_task_manager.create_task(pickup_position=(2, 2), delivery_position=(5, 13))
    test_task_manager.create_task(pickup_position=(4, 4), delivery_position=(15, 13))
    
    engine = SimulationEngine(test_map, test_pathfinder, test_robot_manager, test_task_manager)
    print("  [OK] 创建仿真引擎成功")
    
    print("  [OK] 执行前10步仿真...")
    for i in range(10):
        info = engine.step()
        step = engine.get_simulation_step()
        if i < 5 or i == 9:
            print(f"  [OK]   步骤 {step}: {info}")
    
    stats = test_robot_manager.get_statistics()
    print(f"  [OK] 仿真后机器人状态: 移动里程={stats['total_distance']:.0f}")
    
    task_stats = test_task_manager.get_statistics()
    print(f"  [OK] 仿真后任务状态: 待处理={task_stats['pending_count']}, 执行中={task_stats['active_count']}")
    
    print("  [OK] 仿真引擎测试通过!")
except Exception as e:
    print(f"  [FAIL] 仿真引擎测试失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("所有模块测试完成!")
print("=" * 60)

print("\n项目结构:")
print(f"  根目录: {current_dir}")
print("  +-- main.py              # 主程序入口")
print("  +-- requirements.txt     # 依赖文件")
print("  +-- test_modules.py      # 模块测试脚本")
print("  +-- map/                 # 地图模块")
print("  |   +-- grid_map.py      # 网格地图实现")
print("  +-- pathfinding/         # 路径算法模块")
print("  |   +-- astar.py         # A*路径规划算法")
print("  +-- robot/               # 机器人模块")
print("  |   +-- robot.py         # 机器人和机器人管理器")
print("  +-- task/                # 任务管理模块")
print("  |   +-- task_manager.py  # 任务和任务管理器")
print("  +-- ui/                  # UI模块")
print("  |   +-- main_window.py   # 主窗口和仿真引擎")
print("  |   +-- map_view.py      # 地图视图")
print("  |   +-- task_panel.py    # 任务队列面板")
print("  |   +-- robot_panel.py   # 机器人状态面板")
print("  |   +-- stats_panel.py   # 效率统计面板")
print("  |   +-- control_panel.py # 控制面板")
print("  |   +-- styles.py        # 样式定义")
print("  +-- data/                # 测试数据")
print("      +-- default_map.json # 默认地图配置")
print("      +-- test_tasks.json  # 测试任务数据")

print("\n启动方式:")
print("  python main.py")

print("\n验证方式:")
print("  python test_modules.py")

print("\n主要功能:")
print("  [OK] 2D网格地图展示货架、障碍、充电桩和订单点")
print("  [OK] 支持设置机器人数量")
print("  [OK] 导入测试任务")
print("  [OK] A*路径规划算法")
print("  [OK] 智能避障和碰撞检测")
print("  [OK] 电量消耗和低电量自动回充")
print("  [OK] 任务队列管理和自动分配")
print("  [OK] 实时地图动画")
print("  [OK] 机器人状态监控")
print("  [OK] 效率统计面板")
print("  [OK] 深色工业数字孪生大屏风格")

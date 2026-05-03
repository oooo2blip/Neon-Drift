import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

try:
    import pygame
except ImportError:
    print("错误: 未找到 pygame 模块。")
    print("请先安装 pygame: pip install pygame")
    sys.exit(1)

from game import Game


def main():
    print("=" * 50)
    print("    NEON DRIFT: 光轨逃逸")
    print("=" * 50)
    print()
    print("控制方式:")
    print("  ← / A - 向左切换轨道")
    print("  → / D - 向右切换轨道")
    print("  P / ESC - 暂停游戏")
    print()
    print("游戏目标:")
    print("  - 尽可能长时间存活")
    print("  - 躲避障碍物获得高分")
    print("  - 完美闪避可获得额外加分")
    print()
    print("=" * 50)
    print("正在启动游戏...")
    
    try:
        game = Game()
        game.run()
    except Exception as e:
        print(f"游戏运行出错: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()

import game


def main():
    """
    游戏入口

    创建游戏实例并运行游戏主循环
    """
    wild_world = game.WildWorld()
    wild_world.run()


if __name__ == "__main__":
    main()
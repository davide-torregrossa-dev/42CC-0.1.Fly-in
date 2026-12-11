from level import Level


if __name__ == "__main__":
    level = Level("maps/medium/02_circular_loop.txt")
    level.show()
    nodes = level.nodes
    drones = level.drones
    links = level.links

    
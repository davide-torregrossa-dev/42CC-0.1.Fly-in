from enum import Enum


#max drones, max_link_capacity, zone=restricted, zone=priority
class NodeType(Enum):
    DEF = "hub"
    START = "start_hub"
    GOAL = "end_hub"

class Color(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"

class Node():
    def __init__(self, name: str, x: int, y: int, color: int = None, type : str = NodeType.DEF):
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.type = type
    def show(self):
        print(f"Nome: {self.name}, X: {self.x}, Y: {self.y}, Colore: {self.color}, Tipo: {self.type}")

class Link():
    def __init__():
        ...

class Drone():
    def __init__(self, name: str, x: int, y: int, color = None):
        self.name = name
        self.x = x
        self.y = y
        self.color = color

class level():
    def __init__(self, file):
        self.nodes : list[Node] = []
        self.drones : list[Drone] = []
        connections : list[str] = []

        with open(file, 'r') as f:
            lines = f.readlines()
        for line in lines:
            line = line.strip()
            if line.startswith("#") or not line:
                continue

            parts = line.split()
            if not parts:
                continue

            varname = parts[0]
            match varname:
                case "nb_drones:":
                    if len(parts) > 1:
                        try:
                            num_drones = int(parts[1])
                            self.drones = [Drone(f"drone_{i}", 0, 0) for i in range(num_drones)]
                        except ValueError:
                            print(f"Invalid number of drones: {parts[1]}")
                            exit()
                case "hub:" | "start_hub:" | "end_hub:":
                    name = parts[1]
                    rawx = parts[2]
                    rawy = parts[3]
                    rawcolor = None
                    try:
                        x = int(rawx)
                        y = int(rawy)
                    except ValueError:
                        print(f"Invalid coords for {name} zone")
                        exit()
                    if len(parts) > 4:
                        rawcolor = parts[4].replace("[color=", "").replace("]", "", 1)
                        try:
                            color = Color(rawcolor)
                        except ValueError:
                            print(f"Invalid color for {name} zone ({rawcolor}).")
                            exit()
                    node = Node(name, x, y, color, varname[:-1])
                    self.nodes.append(node)
                case "connection:":
                    connections.append(parts[1].split("-"))
                case _:
                    print(f"Invalid varname for {varname}")
                    exit()

        for link in connections:
            ...

        # Ordinare i nodi per coordinata x
        self.nodes.sort(key=lambda n: n.x)




    def get_width():
        ...

    def get_height():
        ...

if __name__ == "__main__":
    # Esempio: crea un livello da un file map
    level_obj = level("maps/easy/01_linear_path.txt")
    print(f"Numero di nodi: {len(level_obj.nodes)}")
    for node in level_obj.nodes:
        node.show()


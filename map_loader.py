from enum import Enum


class NodeType(str, Enum):
    DEF = "hub"
    START = "start_hub"
    GOAL = "end_hub"


class Color(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"
    ORANGE = "orange"


# zone=restricted
# zone=priority

NODE_EXTRA_PARAMS_KEYWORDS = ["color", "max_drones", "zone"]


class Node:
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        color: str | None,
        type: str,
        max_drones: int,
    ):
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.type = type
        self.max_drones = max_drones

    def show(self):
        print(
            f"Nome: {self.name}, X: {self.x}, Y: {self.y}, Colore: {self.color}, Tipo: {self.type}, Max_droni: {self.max_drones}"
        )


class Link:
    def __init__(): ...


class Drone:
    def __init__(self, name: str, x: int, y: int, color=None):
        self.name = name
        self.x = x
        self.y = y
        self.color = color


class level:
    def __init__(self, file):
        self.nodes: list[Node] = []
        self.drones: list[Drone] = []
        connections: list[str] = []

        def node_extra_params_str_to_dict(eps: str):
            eps = eps[1:-1].split()
            out: dict[str, object] = {}
            out["color"] = None
            out["max_drones"] = -1
            for e in eps:
                key, value = e.split("=")
                if key not in NODE_EXTRA_PARAMS_KEYWORDS:
                    print(f"{key} is not a valid extra parameter")
                    exit()
                match key:
                    case "color":
                        try:
                            out[key] = Color(value)
                        except ValueError:
                            print(f"Color {value} does not exist.")
                            exit()
                    case "max_drones":
                        try:
                            out[key] = int(value)
                        except ValueError:
                            print(f"Cannot convert {num_drones} to int.")
            return out

        with open(file, "r") as f:
            lines = f.readlines()
        for line in lines:
            line = line.strip()
            if line.startswith("#") or not line:
                continue

            mandatory_params_str, sep, after = line.partition("[")
            extra_params_str = f"{sep}{after}" if sep else ""

            parts = mandatory_params_str.split()
            if not parts:
                continue

            varname = parts[0]
            match varname:
                case "nb_drones:":
                    if len(parts) > 1:
                        try:
                            num_drones = int(parts[1])
                            self.drones = [
                                Drone(f"drone_{i}", 0, 0)
                                for i in range(num_drones)
                            ]
                        except ValueError:
                            print(f"Invalid number of drones: {parts[1]}")
                            exit()
                case "hub:" | "start_hub:" | "end_hub:":
                    name = parts[1]
                    rawx = parts[2]
                    rawy = parts[3]
                    extra_params_dict: dict[str, object] = {}
                    extra_params_dict["color"] = None
                    extra_params_dict["max_drones"] = -1
                    try:
                        x = int(rawx)
                        y = int(rawy)
                    except ValueError:
                        print(f"Invalid coords for {name} zone")
                        exit()
                    if extra_params_str != "":
                        print(extra_params_str)
                        if extra_params_str[-1] != "]":
                            print(f"Unclosed square bracket in {name}")
                            exit()
                        extra_params_dict = node_extra_params_str_to_dict(
                            extra_params_str
                        )
                    color = extra_params_dict["color"]
                    max_drones = extra_params_dict["max_drones"]
                    node = Node(
                        name, x, y, color, varname[:-1], max_drones
                    )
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

    def get_width(): ...

    def get_height(): ...


if __name__ == "__main__":
    # Esempio: crea un livello da un file map
    level_obj = level(
        "/home/dtorregr/Desktop/42CC-0.1.Fly-in/maps/easy/03_basic_capacity.txt"
    )
    print(f"Numero di nodi: {len(level_obj.nodes)}")

    for node in level_obj.nodes:
        node.show()

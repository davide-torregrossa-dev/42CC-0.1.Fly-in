from enum import Enum
from typing import Callable
from math import inf

# check coordinate negative?
# check solo un nodo
# check no start no goal


class NodeType(Enum):
    DEF = "hub"
    START = "start_hub"
    GOAL = "end_hub"


class Color(Enum):
    RED = "red"
    GREEN = "green"
    BLUE = "blue"
    ORANGE = "orange"
    MAGENTA = "magenta"
    BROWN = "brown"
    BLACK = "black"
    PURPLE = "purple"
    MAROON = "maroon"
    GOLD = "gold"
    CRIMSON = "crimson"
    DKRED = "darkred"


class NodeBehaviour(Enum):
    DEF = "default"
    RESTRICTED = "restricted"
    PRIORITY = "priority"


class Node:
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        color: str | None,
        type: str,
        max_drones: int,
        behaviour: str,
    ):
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.type = type
        self.max_drones = max_drones
        self.behaviour = behaviour

    def show(self):
        print(
            f"Nome: {self.name}, X: {self.x}, Y: {self.y}, Colore: {self.color}, Tipo: {self.type}, max_droni: {self.max_drones}, Comportamento: {self.behaviour}"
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
        self.connections: list[str] = []
        self.node_extraparam_converters_scripts: dict[str, Callable] = {}
        self.node_extraparam_converters_scripts["color"] = (
            self._conv_str_to_color
        )
        self.node_extraparam_converters_scripts["max_drones"] = (
            self._conv_str_to_maxdrones
        )
        self.node_extraparam_converters_scripts["zone"] = (
            self._conv_str_to_nodebehaviour
        )

        with open(file, "r") as f:
            lines = f.readlines()
        for line in lines:
            line = line.strip()
            if line.startswith("#") or not line:
                continue

            mandatory_params_str, sep, extra = line.partition("[")
            extra_params_str = f"{sep}{extra}" if sep else ""
            mandatory_params = mandatory_params_str.split()
            element_type = mandatory_params[0].replace(":", "")

            match element_type:
                case "nb_drones":
                    if len(mandatory_params) != 2:
                        print(
                            f"{element_type} parameters amount must be 2."
                        )
                        exit()
                    try:
                        num_drones = int(mandatory_params[1])
                        self.drones = [
                            Drone(f"drone_{i}", 0, 0)
                            for i in range(num_drones)
                        ]
                    except ValueError:
                        print(
                            f"Invalid number of drones: {mandatory_params[1]}"
                        )
                        exit()
                case "hub" | "start_hub" | "end_hub":
                    params_amt = len(mandatory_params)
                    if params_amt != 4:
                        print(
                            f"{element_type if params_amt == 1 else mandatory_params[1]} parameters amount must be 4."
                        )
                        exit()
                    zonetype = NodeType(element_type)
                    name = mandatory_params[1]
                    rawx = mandatory_params[2]
                    rawy = mandatory_params[3]

                    x, y = self._conv_str_to_coordstuple(rawx, rawy, name)
                    if extra_params_str:
                        if extra_params_str[-1] != "]":
                            print(f"Unclosed square bracket in {name}")
                            exit()
                        extra_params_dict = (
                            self._node_extra_params_str_to_dict(
                                extra_params_str, name
                            )
                        )
                    color = extra_params_dict["color"]
                    max_drones = extra_params_dict["max_drones"]
                    behaviour = extra_params_dict["zone"]
                    node = Node(
                        name, x, y, color, zonetype, max_drones, behaviour
                    )
                    self.nodes.append(node)
                case "connection":
                    self.connections.append(name.split("-"))
                case _:
                    print(f"Invalid element_type for {name}")
                    exit()

        for connection in self.connections:
            ...

        # Ordinare i nodi per coordinata x
        self.nodes.sort(key=lambda n: n.x)

    def _conv_str_to_coordstuple(self, rawx, rawy, nodename):
        try:
            x = int(rawx)
            y = int(rawy)
        except ValueError as e:
            print(
                f"{nodename} node: cannot convert {(rawx, rawy)} to coords"
            )
            exit()
        return (x, y)

    def _conv_str_to_color(self, string, nodename):
        out: str
        try:
            out = Color(string)
        except ValueError:
            print(f"{nodename} node: cannot convert {string} to color.")
            exit()
        return out

    def _conv_str_to_maxdrones(self, string, nodename):
        out: str
        try:
            out = int(string)
        except ValueError:
            print(f"{nodename} node: cannot convert {string} to int.")
            exit()
        return out

    def _conv_str_to_nodebehaviour(self, string, nodename):
        out: str
        try:
            out = NodeBehaviour(string)
        except:
            print(
                f"{nodename} node: cannot convert {string} to zone behaviour."
            )
            exit()

        return out

    def _node_extra_params_str_to_dict(self, eps: str, nodename):
        eps = eps[1:-1].split()
        out: dict[str, object] = {}
        out["color"] = None
        out["max_drones"] = inf
        out["zone"] = NodeBehaviour.DEF

        for e in eps:
            key, value = e.split("=")
            try:
                out[key] = self.node_extraparam_converters_scripts[key](
                    value, nodename
                )
            except KeyError as e:
                print(f"{key} is not a valid extra parameter")

        return out

    def get_width(): ...

    def get_height(): ...

    def show(self):
        print(f"Numero di droni: {len(self.drones)}")
        print(f"Numero di nodi: {len(self.nodes)}")
        for node in self.nodes:
            print("\t", end="")
            node.show()


if __name__ == "__main__":
    # Esempio: crea un livello da un file map
    level_obj = level("maps/medium/02_circular_loop.txt")
    level_obj.show()

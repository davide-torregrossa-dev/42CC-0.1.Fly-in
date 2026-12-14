import sys
from math import inf
from typing import Callable
from node import NodeType, NodeBehaviour
from drone import Drone
from link import Link
from node import Node
from colors import get_rgbcolor
from string_converters import (
    conv_str_to_coordstuple,
    conv_str_to_color,
    conv_str_to_maxdrones,
    conv_str_to_nodebehaviour,
    conv_str_to_max_link_cap,  # usare?
)


class Level:
    def __init__(self, file):
        self.nodes: list[Node] = []
        self.drones: list[Drone] = []
        self.links: list[str] = []
        self.node_extraparam_converters_scripts: dict[str, Callable] = {
            "color": conv_str_to_color,
            "max_drones": conv_str_to_maxdrones,
            "zone": conv_str_to_nodebehaviour,
        }
        self.link_extraparam_converters_scripts: dict[str, Callable] = {
            "max_link_capacity": conv_str_to_max_link_cap
        }

        node_amt_by_type: dict[NodeType, int] = {t: 0 for t in NodeType}
        nodes_by_coords: dict[tuple[int, int], str] = {}
        nodes_by_name: dict[str, Node] = {}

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
                        sys.exit(
                            f"{element_type} parameters amount must be 2."
                        )
                    try:
                        num_drones = int(mandatory_params[1])
                        self.drones = [
                            Drone(f"drone_{i}", 0, 0)
                            for i in range(num_drones)
                        ]
                    except ValueError:
                        sys.exit(
                            f"Invalid number of drones: {mandatory_params[1]}"
                        )
                    if num_drones <= 0:
                        sys.exit(
                            f"Aborting. {element_type} num_drones <= 0"
                        )

                case "hub" | "start_hub" | "end_hub":
                    # Controllo numero params mandatory
                    params_amt = len(mandatory_params)
                    if params_amt != 4:
                        sys.exit(
                            f"{element_type if params_amt == 1 else mandatory_params[1]} "
                            "parameters amount must be 4."
                        )

                    # Tipo, nome e coordinate
                    nodetype = NodeType(element_type)
                    name = mandatory_params[1]
                    x, y = conv_str_to_coordstuple(
                        mandatory_params[2], mandatory_params[3], name
                    )

                    # Controllo duplicati
                    if name in nodes_by_name:
                        sys.exit(f"Duplicate node name: {name}")
                    if (x, y) in nodes_by_coords:
                        sys.exit(
                            f"{name} node: coordinates {(x, y)} already used by "
                            f"{nodes_by_coords[(x, y)]}"
                        )

                    # controllo e dispatch dei parametri extra
                    if extra_params_str:
                        if extra_params_str[-1] != "]":
                            sys.exit(f"Unclosed square bracket in {name}")
                    extra_params_dict = (
                        self._node_extra_params_str_to_dict(
                            extra_params_str, name
                        )
                    )

                    # crea nodo e aggiorna variabili per edge cases
                    node = Node(
                        name=name,
                        x=x,
                        y=y,
                        color=extra_params_dict["color"],
                        type=nodetype,
                        max_drones=(
                            extra_params_dict["max_drones"]
                            if nodetype
                            not in (NodeType.START, NodeType.GOAL)
                            else inf
                        ),
                        behaviour=extra_params_dict["zone"],
                    )
                    if node.type == NodeType.START:
                        node.drones = self.drones

                    self.nodes.append(node)

                    node_amt_by_type[nodetype] += 1
                    nodes_by_name[name] = node
                    nodes_by_coords[(x, y)] = name
                case "connection":
                    if len(mandatory_params) > 2:
                        sys.exit(f"Invalid link {mandatory_params[1]}.")
                    a, b = mandatory_params[1].split("-")
                    max_drones = 1
                    if extra_params_str:
                        if extra_params_str[-1] != "]":
                            sys.exit(f"Unclosed square bracket in {a}-{b}")
                        if len(extra_params_str[1:-1].split("=")) != 2:
                            sys.exit(
                                f"Invalid link {mandatory_params[1]}."
                            )
                        _, max_drones = extra_params_str[1:-1].split("=")
                    self.links.append((a, b, max_drones))
                case _:
                    sys.exit(f"Invalid element_type: {element_type}")

        for i, link_data in enumerate(self.links):
            try:
                a = nodes_by_name[link_data[0]]
                b = nodes_by_name[link_data[1]]
            except KeyError:
                sys.exit(f"Invalid node in {link_data[0]}-{link_data[1]}")

            max_drones = link_data[2]
            if max_drones != 1:
                try:
                    max_drones = int(max_drones)
                except ValueError:
                    sys.exit(f"Cannot convert {max_drones} to int.")

            if max_drones <= 0:
                sys.exit(
                    f"Invalid node max_capacity in {link_data[0]}-{link_data[1]}"
                )

            self.links[i] = Link(a, b, max_drones)

        if len(self.nodes) <= 1:
            sys.exit("Aborting. Two nodes required at least.")
        if node_amt_by_type[NodeType.START] != 1:
            sys.exit("Aborting. Wrong number of start nodes.")
        if node_amt_by_type[NodeType.GOAL] != 1:
            sys.exit("Aborting. Wrong number of goal nodes.")

        self.nodes.sort(key=lambda n: n.x)

    def _node_extra_params_str_to_dict(self, eps: str, nodename):
        out: dict[str, object] = {
            "color": get_rgbcolor("gray"),
            "max_drones": 1,
            "zone": NodeBehaviour.NORMAL,
        }

        if not eps:
            return out

        for e in eps[1:-1].split():
            key, value = e.split("=")
            try:
                out[key] = self.node_extraparam_converters_scripts[key](
                    value, nodename
                )
            except KeyError:
                print(f"{key} is not a valid extra parameter")

        return out

    def get_width(self) -> int:
        if not self.nodes:
            return 0
        xs = [node.x for node in self.nodes]
        return max(xs) - min(xs)

    def get_height(self) -> int:
        if not self.nodes:
            return 0
        ys = [node.y for node in self.nodes]
        return max(ys) - min(ys)

    def show(self):
        print(f"Numero di droni: {len(self.drones)}")
        print(f"Numero di nodi: {len(self.nodes)}")
        for node in self.nodes:
            print("\t", end="")
            node.show()
        print(f"Numero di links: {len(self.links)}")
        for link in self.links:
            print("\t", end="")
            link.show()

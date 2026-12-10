from constants import NodeType, Color, NodeBehaviour


class Node:
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        color: Color | None,
        type: NodeType,
        max_drones: int | float,
        behaviour: NodeBehaviour,
    ):
        self.name = name
        self.x = x
        self.y = y
        self.color = color
        self.type = type
        self.max_drones = max_drones
        self.behaviour = behaviour
        self.nodes = []
    def show(self):
        print(
            f"Nome: {self.name}, X: {self.x}, Y: {self.y}, "
            f"Colore: {self.color}, Tipo: {self.type}, "
            f"max_droni: {self.max_drones}, Comportamento: {self.behaviour}"
        )

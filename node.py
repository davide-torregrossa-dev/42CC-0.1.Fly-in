from constants import NodeType, Color, NodeBehaviour
from drone import Drone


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
        self.drones : list(Drone) = []

    def get_drones_amt(self):
        return len(self.drones)

    def show(self):
        print(
            f"Name: {self.name}, X: {self.x}, Y: {self.y}, "
            f"Color: {self.color}, Type: {self.type}, "
            f"drones: {self.get_drones_amt()}/{self.max_drones}, Behavior: {self.behaviour}"
        )

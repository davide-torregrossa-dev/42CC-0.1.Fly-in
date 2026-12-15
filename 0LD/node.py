from colors import Color
from drone import Drone
from enum import Enum


class NodeType(Enum):
    DEF = "hub"
    START = "start_hub"
    GOAL = "end_hub"


class NodeBehaviour(Enum):
    NORMAL = "normal"
    RESTRICTED = "restricted"
    PRIORITY = "priority"
    BLOCKED = "blocked"


class Node:
    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        color: Color,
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
        self.drones: list[Drone] = []

    def get_drones_amt(self):
        return len(self.drones)

    def show(self):
        print(
            f"Name: {self.name}, X: {self.x}, Y: {self.y}, "
            f"Color: {self.color.name}({self.color.r},{self.color.g},{self.color.b}), "
            f"Type: {self.type}, "
            f"drones: {self.get_drones_amt()}/{self.max_drones}, Behavior: {self.behaviour}"
        )

from enum import Enum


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

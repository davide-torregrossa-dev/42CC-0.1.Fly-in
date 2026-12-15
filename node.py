"""Zone (node) model."""
from __future__ import annotations

from enum import Enum
from typing import TYPE_CHECKING

from colors import Color

if TYPE_CHECKING:
    from drone import Drone
    from link import Link


class NodeType(Enum):
    """Role of a zone, as written in the map file."""

    DEF = "hub"
    START = "start_hub"
    GOAL = "end_hub"


class NodeBehaviour(Enum):
    """Zone type (zone=<type> metadata)."""

    NORMAL = "normal"
    RESTRICTED = "restricted"
    PRIORITY = "priority"
    BLOCKED = "blocked"


class Node:
    """A zone of the network.

    Attributes:
        name: Unique zone name.
        x: X coordinate.
        y: Y coordinate.
        color: Color used for visual output.
        hub_type: Regular, start or end zone.
        max_drones: Zone capacity, inf if unlimited (start and end).
        behaviour: Zone type (normal, restricted, priority, blocked).
        drones: Drones currently in the zone.
        links: Connections starting from this zone.
    """

    def __init__(
        self,
        name: str,
        x: int,
        y: int,
        color: Color,
        hub_type: NodeType,
        max_drones: int | float,
        behaviour: NodeBehaviour,
    ) -> None:
        """Create a zone with no drones and no links."""
        self.name: str = name
        self.x: int = x
        self.y: int = y
        self.color: Color = color
        self.hub_type: NodeType = hub_type
        self.max_drones: int | float = max_drones
        self.behaviour: NodeBehaviour = behaviour
        self.drones: list[Drone] = []
        self.links: list[Link] = []

    @property
    def is_blocked(self) -> bool:
        """Return True if drones cannot enter this zone."""
        return self.behaviour == NodeBehaviour.BLOCKED

    @property
    def cost(self) -> int:
        """Return the turns needed to move into this zone.

        Raises:
            ValueError: If the zone is blocked.
        """
        if self.behaviour == NodeBehaviour.BLOCKED:
            raise ValueError(f"{self.name} is blocked: it has no cost")
        if self.behaviour == NodeBehaviour.RESTRICTED:
            return 2
        return 1

    def get_drones_amt(self) -> int:
        """Return how many drones are in the zone."""
        return len(self.drones)

    def has_room(self) -> bool:
        """Return True if one more drone can enter the zone."""
        return self.get_drones_amt() < self.max_drones

    def show(self) -> None:
        """Print the zone and its occupancy."""
        print(
            f"Name: {self.name}, X: {self.x}, Y: {self.y}, "
            f"Color: {self.color}, Type: {self.hub_type}, "
            f"drones: {self.get_drones_amt()}/{self.max_drones}, "
            f"Behavior: {self.behaviour}"
        )

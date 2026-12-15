"""Connection between two zones."""
from __future__ import annotations

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from drone import Drone
    from node import Node


class Link:
    """A bidirectional connection between two zones.

    Attributes:
        a: First zone.
        b: Second zone.
        max_drones: Max drones crossing this link at the same time.
        drones: Drones currently crossing the link.
    """

    def __init__(self, a: Node, b: Node, max_drones: int) -> None:
        """Create a link between two zones."""
        self.a: Node = a
        self.b: Node = b
        self.max_drones: int = max_drones
        self.drones: list[Drone] = []

    @property
    def name(self) -> str:
        """Return the connection name, as used in the output."""
        return f"{self.a.name}-{self.b.name}"

    def other(self, node: Node) -> Node:
        """Return the zone at the opposite end of the link.

        Args:
            node: One of the two ends of the link.

        Raises:
            ValueError: If node is not an end of this link.
        """
        if node is self.a:
            return self.b
        if node is self.b:
            return self.a
        raise ValueError(f"{node.name} is not part of link {self.name}")

    def get_drones_amt(self) -> int:
        """Return how many drones are on the link."""
        return len(self.drones)

    def has_room(self) -> bool:
        """Return True if one more drone can enter the link."""
        return self.get_drones_amt() < self.max_drones

    def show(self) -> None:
        """Print the link and its occupancy."""
        print(
            f"Link: {self.a.name} <-> {self.b.name} | "
            f"drones: {self.get_drones_amt()}/{self.max_drones}"
        )

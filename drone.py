"""Drone model."""
from __future__ import annotations

from typing import TYPE_CHECKING

from colors import Color

if TYPE_CHECKING:
    from link import Link
    from node import Node


class Drone:
    """A drone moving through the network.

    Attributes:
        id: Drone number, starting from 1 (output name is D<id>).
        color: Optional color used by the renderer.
        position: Zone where the drone currently is.
        in_transit: Connection being crossed towards a restricted zone.
        turns_left: Turns still needed to finish the current crossing.
        path: Zones the drone still has to visit.
        delivered: True once the drone reached the end zone.
    """

    def __init__(self, drone_id: int, color: Color | None = None) -> None:
        """Create a drone that is not placed anywhere yet."""
        self.id: int = drone_id
        self.color: Color | None = color
        self.position: Node | None = None
        self.in_transit: Link | None = None
        self.turns_left: int = 0
        self.path: list[Node] = []
        self.delivered: bool = False

    @property
    def name(self) -> str:
        """Return the identifier used in the simulation output."""
        return f"D{self.id}"

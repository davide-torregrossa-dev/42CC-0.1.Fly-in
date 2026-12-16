"""Level data: the parsed map."""
from drone import Drone
from link import Link
from node import Node


class Level:
    """The parsed map: zones, connections and drones.

    Built by the Parser, which guarantees that the map is valid.
    """

    def __init__(
        self,
        nodes: list[Node],
        links: list[Link],
        drones: list[Drone],
        start: Node,
        end: Node,
    ) -> None:
        """Create the level and place all the drones in the start zone.

        Args:
            nodes: All the zones.
            links: All the connections.
            drones: All the drones.
            start: The start zone.
            end: The end zone.
        """
        self.nodes: list[Node] = sorted(nodes, key=lambda n: n.x)
        self.links: list[Link] = links
        self.drones: list[Drone] = drones
        self.start: Node = start
        self.end: Node = end

        self.start.drones = list(self.drones)
        for drone in self.drones:
            drone.position = self.start

    def get_width(self) -> int:
        """Return the horizontal extent of the map."""
        xs = [node.x for node in self.nodes]
        return max(xs) - min(xs)

    def get_height(self) -> int:
        """Return the vertical extent of the map."""
        ys = [node.y for node in self.nodes]
        return max(ys) - min(ys)

    def show(self) -> None:
        """Print a textual summary of the level."""
        print(f"Numero di droni: {len(self.drones)}")
        print(f"Numero di nodi: {len(self.nodes)}")
        for node in self.nodes:
            print("\t", end="")
            node.show()
        print(f"Numero di links: {len(self.links)}")
        for link in self.links:
            print("\t", end="")
            link.show()

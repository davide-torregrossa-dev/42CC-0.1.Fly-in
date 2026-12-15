"""Map file parsing and level data."""
from math import inf
from typing import Callable, cast

from colors import Color, get_rgbcolor
from drone import Drone
from errors import ParseError
from link import Link
from node import Node, NodeBehaviour, NodeType
from string_converters import (
    conv_str_to_color,
    conv_str_to_coordstuple,
    conv_str_to_max_link_cap,
    conv_str_to_maxdrones,
    conv_str_to_nodebehaviour,
)

Converter = Callable[[str, str], object]


class Level:
    """The parsed map: zones, connections and drones.

    Attributes:
        nodes: All the zones.
        links: All the connections.
        drones: All the drones, placed in the start zone.
        start: The start zone.
        end: The end zone.
    """

    def __init__(self, file: str) -> None:
        """Parse a map file.

        Args:
            file: Path of the map file.

        Raises:
            OSError: If the file cannot be read.
            ParseError: If the map is invalid (message includes the line).
        """
        self.nodes: list[Node] = []
        self.drones: list[Drone] = []
        self.links: list[Link] = []
        self.node_extraparam_converters_scripts: dict[str, Converter] = {
            "color": conv_str_to_color,
            "max_drones": conv_str_to_maxdrones,
            "zone": conv_str_to_nodebehaviour,
        }
        self.link_extraparam_converters_scripts: dict[str, Converter] = {
            "max_link_capacity": conv_str_to_max_link_cap,
        }
        self._nodes_by_name: dict[str, Node] = {}
        self._nodes_by_coords: dict[tuple[int, int], str] = {}
        self._seen_links: set[frozenset[str]] = set()
        self._start: Node | None = None
        self._end: Node | None = None

        with open(file, "r", encoding="utf-8") as f:
            lines = f.readlines()

        is_first = True
        for line_no, raw_line in enumerate(lines, start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            try:
                self._parse_line(line, is_first)
            except ValueError as err:
                raise ParseError(str(err), line_no) from None
            is_first = False

        if is_first:
            raise ParseError("empty file: nb_drones is missing")
        if self._start is None:
            raise ParseError("missing start_hub")
        if self._end is None:
            raise ParseError("missing end_hub")

        self.start: Node = self._start
        self.end: Node = self._end
        self.start.drones = list(self.drones)
        for drone in self.drones:
            drone.position = self.start

        self.nodes.sort(key=lambda n: n.x)

    def _parse_line(self, line: str, is_first: bool) -> None:
        """Parse one non-empty, non-comment line."""
        head, sep, tail = line.partition("[")
        metadata = f"{sep}{tail}"
        tokens = head.split()
        if not tokens:
            raise ValueError("missing element type")
        keyword = tokens[0]
        if not keyword.endswith(":"):
            raise ValueError(f"'{keyword}' must end with ':'")
        element_type = keyword[:-1]
        args = tokens[1:]

        if is_first and element_type != "nb_drones":
            raise ValueError("the first line must define nb_drones")

        match element_type:
            case "nb_drones":
                self._parse_nb_drones(args, metadata, is_first)
            case "hub" | "start_hub" | "end_hub":
                self._parse_node(NodeType(element_type), args, metadata)
            case "connection":
                self._parse_connection(args, metadata)
            case _:
                raise ValueError(f"invalid element type '{element_type}'")

    def _parse_nb_drones(
        self, args: list[str], metadata: str, is_first: bool
    ) -> None:
        """Parse 'nb_drones: <positive_integer>' and create the drones."""
        if not is_first:
            raise ValueError("nb_drones defined more than once")
        if len(args) != 1 or metadata:
            raise ValueError("expected 'nb_drones: <positive_integer>'")
        try:
            amount = int(args[0])
        except ValueError:
            raise ValueError(f"invalid number of drones: {args[0]}") from None
        if amount <= 0:
            raise ValueError("nb_drones must be positive")
        self.drones = [Drone(i) for i in range(1, amount + 1)]

    def _parse_node(
        self, hub_type: NodeType, args: list[str], metadata: str
    ) -> None:
        """Parse a hub, start_hub or end_hub line and create the node."""
        keyword = hub_type.value
        if len(args) != 3:
            raise ValueError(f"expected '{keyword}: <name> <x> <y> [...]'")
        name, raw_x, raw_y = args
        if "-" in name:
            raise ValueError(f"zone name '{name}' cannot contain dashes")
        if name in self._nodes_by_name:
            raise ValueError(f"duplicate zone name: {name}")
        if hub_type == NodeType.START and self._start is not None:
            raise ValueError("only one start_hub is allowed")
        if hub_type == NodeType.GOAL and self._end is not None:
            raise ValueError("only one end_hub is allowed")

        x, y = conv_str_to_coordstuple(raw_x, raw_y, name)
        if (x, y) in self._nodes_by_coords:
            raise ValueError(
                f"{name} node: coordinates {(x, y)} already used by "
                f"{self._nodes_by_coords[(x, y)]}"
            )

        # max_drones is ignored (not even validated) on start and end.
        unlimited = hub_type in (NodeType.START, NodeType.GOAL)
        params = self._parse_metadata(
            metadata,
            name,
            self.node_extraparam_converters_scripts,
            {
                "color": get_rgbcolor("gray"),
                "max_drones": 1,
                "zone": NodeBehaviour.NORMAL,
            },
            ignored={"max_drones"} if unlimited else set(),
        )

        node = Node(
            name=name,
            x=x,
            y=y,
            color=cast(Color, params["color"]),
            hub_type=hub_type,
            max_drones=inf if unlimited else cast(int, params["max_drones"]),
            behaviour=cast(NodeBehaviour, params["zone"]),
        )
        self.nodes.append(node)
        self._nodes_by_name[name] = node
        self._nodes_by_coords[(x, y)] = name
        if hub_type == NodeType.START:
            self._start = node
        elif hub_type == NodeType.GOAL:
            self._end = node

    def _parse_connection(self, args: list[str], metadata: str) -> None:
        """Parse a connection line and create the link."""
        if len(args) != 1:
            raise ValueError("expected 'connection: <zone1>-<zone2> [...]'")
        linkname = args[0]
        parts = linkname.split("-")
        if len(parts) != 2 or not all(parts):
            raise ValueError(
                f"invalid connection '{linkname}': expected <zone1>-<zone2>"
            )
        a_name, b_name = parts
        for zone in parts:
            if zone not in self._nodes_by_name:
                raise ValueError(
                    f"connection {linkname}: zone '{zone}' is not defined "
                    "(zones must be defined before their connections)"
                )
        if a_name == b_name:
            raise ValueError(f"connection {linkname}: links a zone to itself")
        key = frozenset(parts)
        if key in self._seen_links:
            raise ValueError(f"duplicate connection: {linkname}")

        params = self._parse_metadata(
            metadata,
            linkname,
            self.link_extraparam_converters_scripts,
            {"max_link_capacity": 1},
        )

        a = self._nodes_by_name[a_name]
        b = self._nodes_by_name[b_name]
        link = Link(a, b, cast(int, params["max_link_capacity"]))
        a.links.append(link)
        b.links.append(link)
        self.links.append(link)
        self._seen_links.add(key)

    @staticmethod
    def _parse_metadata(
        raw: str,
        owner: str,
        converters: dict[str, Converter],
        defaults: dict[str, object],
        ignored: set[str] | None = None,
    ) -> dict[str, object]:
        """Parse a '[key=value key=value]' block.

        Args:
            raw: The bracketed block, or an empty string.
            owner: Zone or connection name, used in error messages.
            converters: Converter to use for each allowed key.
            defaults: Values returned for the keys that are not present.
            ignored: Allowed keys whose value is not converted.

        Raises:
            ValueError: If the block is malformed or a value is invalid.
        """
        out = dict(defaults)
        if not raw:
            return out
        if not raw.endswith("]"):
            raise ValueError(f"{owner}: unclosed square bracket")
        inner = raw[1:-1]
        if "[" in inner or "]" in inner:
            raise ValueError(f"{owner}: invalid metadata block '{raw}'")
        for token in inner.split():
            key, sep, value = token.partition("=")
            if not sep or not key:
                raise ValueError(
                    f"{owner}: invalid metadata '{token}', "
                    "expected key=value"
                )
            if key not in converters:
                raise ValueError(f"{owner}: unknown metadata key '{key}'")
            if ignored and key in ignored:
                continue
            out[key] = converters[key](value, owner)
        return out

    def get_width(self) -> int:
        """Return the horizontal extent of the map."""
        if not self.nodes:
            return 0
        xs = [node.x for node in self.nodes]
        return max(xs) - min(xs)

    def get_height(self) -> int:
        """Return the vertical extent of the map."""
        if not self.nodes:
            return 0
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

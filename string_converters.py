"""Converters from map file strings to typed values.

All of them raise ValueError with a clear message on invalid input.
"""
from colors import Color, get_rgbcolor
from node import NodeBehaviour


def conv_str_to_coordstuple(
    rawx: str, rawy: str, nodename: str
) -> tuple[int, int]:
    """Convert two strings to integer coordinates."""
    try:
        return (int(rawx), int(rawy))
    except ValueError:
        raise ValueError(
            f"{nodename} node: cannot convert {(rawx, rawy)} to coords"
        ) from None


def conv_str_to_color(string: str, nodename: str) -> Color:
    """Convert any single word to a Color (unknown names become gray)."""
    if not string or " " in string:
        raise ValueError(f"{nodename}: invalid color '{string}'")
    return get_rgbcolor(string)


def conv_str_to_maxdrones(string: str, nodename: str) -> int:
    """Convert a string to a positive zone capacity."""
    try:
        out = int(string)
    except ValueError:
        raise ValueError(
            f"{nodename} node: cannot convert '{string}' to int"
        ) from None
    if out <= 0:
        raise ValueError(f"{nodename} node: max_drones must be positive")
    return out


def conv_str_to_nodebehaviour(string: str, nodename: str) -> NodeBehaviour:
    """Convert a string to a zone type."""
    try:
        return NodeBehaviour(string)
    except ValueError:
        valid = ", ".join(b.value for b in NodeBehaviour)
        raise ValueError(
            f"{nodename} node: invalid zone type '{string}' "
            f"(valid: {valid})"
        ) from None


def conv_str_to_max_link_cap(string: str, linkname: str) -> int:
    """Convert a string to a positive link capacity."""
    try:
        out = int(string)
    except ValueError:
        raise ValueError(
            f"connection {linkname}: cannot convert '{string}' to int"
        ) from None
    if out <= 0:
        raise ValueError(
            f"connection {linkname}: max_link_capacity must be positive"
        )
    return out

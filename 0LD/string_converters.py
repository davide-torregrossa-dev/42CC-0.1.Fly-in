import sys
from colors import get_rgbcolor
from node import NodeBehaviour


def conv_str_to_coordstuple(rawx, rawy, nodename):
    try:
        x = int(rawx)
        y = int(rawy)
    except ValueError:
        sys.exit(
            f"{nodename} node: cannot convert {(rawx, rawy)} to coords"
        )
    return (x, y)


def conv_str_to_color(string, nodename):
    if not string or " " in string:
        raise ValueError(f"{nodename}: invalid color '{string}'")
    return get_rgbcolor(string)


def conv_str_to_maxdrones(string, nodename):
    try:
        out = int(string)
    except ValueError:
        sys.exit(f"{nodename} node: cannot convert {string} to int.")
    if out <= 0:
        sys.exit(f"Aborting. {nodename} max_drones <= 0")
    return out


def conv_str_to_nodebehaviour(string, nodename):
    try:
        out = NodeBehaviour(string)
    except ValueError:
        sys.exit(
            f"{nodename} node: cannot convert {string} to zone behaviour."
        )
    return out


def conv_str_to_max_link_cap(string, linkname): ...

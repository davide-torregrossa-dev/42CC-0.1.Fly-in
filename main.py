import math
import sys
from typing import Any
from errors import ParseError
from link import Link
from parser import Parser
from random import randint
from GFX import (
    visual,
    SpriteContainer,
    DroneSpriteContainer,
)

WINDOW_W = 1920
WINDOW_H = 1080 - 48
NODE_SPR_SIZE = 72
DRONE_SPR_SIZE = 72
LINK_CRUMB_GAP = 28  # px tra i centri di due pallini consecutivi
LINK_CRUMB_MARGIN = NODE_SPR_SIZE  # spazio libero attorno al nodo


def on_key(keycode: int, params: dict[str, Any]) -> None:
    match keycode:
        case 65307:  # Esc
            on_close(None)


def on_loop(params: dict[str, Any]) -> None:
    visual.mlx.mlx_clear_window(visual.mlx_ptr, visual.win)

    nodes = params["spritecontainers"]["nodes"]
    drones = params["spritecontainers"]["drones"]
    #linkcrumbs = params["spritecontainers"]["linkcrumbs"]


    #for crumb in linkcrumbs:
    #    crumb.draw()

    for node in nodes:
        node.update_frame_index()
        node.draw()

    for drone in drones:
        drone.update()  # animazione + ronzio attorno a (rawx, rawy)
        drone.draw()


def on_close(_: Any) -> None:
    visual.mlx.mlx_loop_exit(visual.mlx_ptr)


def spawn_link_crumbs(link: Link) -> list[SpriteContainer]:
    """Crea i pallini lungo il link, da nodo a nodo, equidistanziati.

    I pallini stanno tra i bordi dei due nodi (margine MARGIN dal
    centro di ciascuno) e la distanza tra due pallini e' ~GAP.
    """
    a = link.a.spritecontainer
    b = link.b.spritecontainer
    dx = b.x - a.x
    dy = b.y - a.y
    dist = math.hypot(dx, dy)
    usable = dist - 2 * LINK_CRUMB_MARGIN
    if usable <= 0:
        return []
    n = max(1, round(usable / LINK_CRUMB_GAP))
    crumbs: list[SpriteContainer] = []
    for i in range(n):
        t = (LINK_CRUMB_MARGIN + usable * (i + 0.5) / n) / dist
        crumbs.append(
            SpriteContainer("linkcrumb", a.x + dx * t, a.y + dy * t, 0)
        )
    return crumbs


def main() -> int:

    if len(sys.argv) == 2:
        map_path = sys.argv[1]
    else:
        sys.exit("Error: please provide a map file.")

    try:
        level = Parser(map_path).parse()
    except (OSError, ParseError) as err:
        print(f"Error: {err}", file=sys.stderr)
        exit()
    level.show()

    try:
        visual.setup_mlx()
    except Exception:
        visual.clean()
        exit()

    visual.load_spriteset(
        "node",
        [
            "sprites/spr_node/spr_node_4x_0.png",
            "sprites/spr_node/spr_node_4x_1.png",
            "sprites/spr_node/spr_node_4x_2.png",
            "sprites/spr_node/spr_node_4x_3.png",
        ],
    )

    visual.load_spriteset(
        "drone",
        [
            "sprites/spr_drone/spr_drone_4x_0.png",
            "sprites/spr_drone/spr_drone_4x_1.png",
        ],
    )

    #visual.load_spriteset(
    #    "linkcrumb", ["sprites/spr_link_crumb/spr_link_crumb_4x_0.png"]
    #)

    mlx_params: dict[str, Any] = {}
    mlx_params["spritecontainers"] = {}

    # Crea gli sprite dei nodi
    mlx_params["spritecontainers"]["nodes"] = []
    xmargin = WINDOW_W * 0.1
    ymargin = WINDOW_H * 0.1
    min_x = min(n.x for n in level.nodes)
    min_y = min(n.y for n in level.nodes)
    hgap = (WINDOW_W - 2 * xmargin) / max(level.get_width(), 1)
    vgap = (WINDOW_H - 2 * ymargin) / max(level.get_height(), 1)

    x0 = (WINDOW_W - level.get_width() * hgap) / 2
    y0 = (WINDOW_H - level.get_height() * vgap) / 2

    for node in level.nodes:
        maxabsoffset = 30
        x = int(x0 + (node.x - min_x) * hgap)
        y = int(y0 + (node.y - min_y) * vgap)
        node.spritecontainer = SpriteContainer("node", x, y, 4)
        mlx_params["spritecontainers"]["nodes"].append(
            node.spritecontainer
        )

    """
    # Crea i pallini (linkcrumbs) lungo i link
    mlx_params["spritecontainers"]["linkcrumbs"] = []
    for link in level.links:
        link.crumbs = spawn_link_crumbs(link)
        mlx_params["spritecontainers"]["linkcrumbs"].extend(link.crumbs)
    """

    # Crea gli sprite dei droni
    mlx_params["spritecontainers"]["drones"] = []
    for drone in level.drones:
        yoff = randint(-maxabsoffset, maxabsoffset)
        xoff = randint(-maxabsoffset, maxabsoffset)
        x = level.start.spritecontainer.x + xoff
        y = level.start.spritecontainer.y + yoff
        drone.spritecontainer = DroneSpriteContainer("drone", x, y, 20)
        mlx_params["spritecontainers"]["drones"].append(
            drone.spritecontainer
        )

    visual.mlx.mlx_key_hook(visual.win, on_key, mlx_params)
    visual.mlx.mlx_loop_hook(visual.mlx_ptr, on_loop, mlx_params)
    visual.mlx.mlx_hook(visual.win, 33, 0, on_close, None)
    visual.mlx.mlx_loop(visual.mlx_ptr)
    visual.clean()


if __name__ == "__main__":
    sys.exit(main())

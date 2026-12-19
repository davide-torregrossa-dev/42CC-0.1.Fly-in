import math
import sys
from typing import Any
from colors import Color
from errors import ParseError
from link import Link
from palette import PAIRS, light_dark
from parser import Parser
from random import randint
from GFX import (
    visual,
    SpriteContainer,
    DroneSpriteContainer,
    Blit,
    BlitLayer,
)

WINDOW_W = 1920
WINDOW_H = 1080 - 48
NODE_SPR_SIZE = 72
DRONE_SPR_SIZE = 72
NODE_FPS = 1.5
# Colori dell'occhio nello sprite del nodo (quelli da sostituire)
NODE_LIGHT_COLOR = Color("node_light", 202, 21, 21)
NODE_DARK_COLOR = Color("node_dark", 141, 8, 67)
LINK_CRUMB_GAP = 28  # px tra i centri di due pallini consecutivi
LINK_CRUMB_MARGIN = NODE_SPR_SIZE  # spazio libero attorno al nodo


def on_key(keycode: int, params: dict[str, Any]) -> None:
    match keycode:
        case 65307:  # Esc
            on_close(None)


def on_loop(params: dict[str, Any]) -> None:
    # Link + nodi: una sola immagine opaca a tutto schermo (niente clear)
    background = params["background"]
    background.update()
    background.draw()

    drones = params["spritecontainers"]["drones"]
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

    # Una variante dello sprite del nodo per ogni colore delle mappe:
    # "node_<colore>" (es. node_coral, node_darkblue), con l'occhio
    # ricolorato con la coppia (light, dark) della palette.
    for variant in PAIRS:
        light, dark = light_dark(variant)
        visual.load_swapped_spriteset(
            f"node_{variant}",
            "node",
            {
                NODE_LIGHT_COLOR.to_tuple(): light.to_tuple(),
                NODE_DARK_COLOR.to_tuple(): dark.to_tuple(),
            },
        )

    visual.load_spriteset(
        "drone",
        [
            "sprites/spr_drone/spr_drone_4x_0.png",
            "sprites/spr_drone/spr_drone_4x_1.png",
        ],
    )

    visual.load_spriteset(
        "linkcrumb", ["sprites/spr_link_crumb/spr_link_crumb_4x_0.png"]
    )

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
        maxabsoffset = 5
        x = int(x0 + (node.x - min_x) * hgap)
        y = int(y0 + (node.y - min_y) * vgap)
        node.spritecontainer = SpriteContainer(
            f"node_{node.color.name}",
            x,
            y,
            NODE_FPS,
        )
        mlx_params["spritecontainers"]["nodes"].append(
            node.spritecontainer
        )

    # Crea i pallini (linkcrumbs) lungo i link
    mlx_params["spritecontainers"]["linkcrumbs"] = []
    for link in level.links:
        link.crumbs = spawn_link_crumbs(link)
        mlx_params["spritecontainers"]["linkcrumbs"].extend(link.crumbs)

    # Pre-rasterizza link + nodi: lo spriteset "scene" ha un Blit per ogni
    # frame dell'animazione dei nodi (pallini sotto, nodi sopra).
    crumbs = mlx_params["spritecontainers"]["linkcrumbs"]
    nodes = mlx_params["spritecontainers"]["nodes"]
    scene_frames: list[Blit] = []
    for k in range(len(visual.spritesets["node"])):
        layers: list[BlitLayer] = []
        for crumb in crumbs:
            layers.append(BlitLayer("linkcrumb", 0, crumb.x, crumb.y))
        for node in nodes:
            layers.append(BlitLayer(node.key, k, node.x, node.y))
        scene_frames.append(Blit(visual.win_w, visual.win_h, layers))
    visual.load_spriteset("scene", scene_frames)
    mlx_params["background"] = SpriteContainer(
        "scene", visual.win_w / 2, visual.win_h / 2, NODE_FPS
    )

    # Crea gli sprite dei droni
    mlx_params["spritecontainers"]["drones"] = []
    for drone in level.drones:
        yoff = randint(-maxabsoffset, maxabsoffset)
        xoff = randint(-maxabsoffset, maxabsoffset)
        x = (
            level.start.spritecontainer.x
            + NODE_SPR_SIZE // 2
            - DRONE_SPR_SIZE // 2
            - 8
            + xoff
        )
        y = (
            level.start.spritecontainer.y
            + NODE_SPR_SIZE // 2
            - DRONE_SPR_SIZE // 2
            - 8
            + yoff
        )
        drone.spritecontainer = DroneSpriteContainer("drone", x, y, 16)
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

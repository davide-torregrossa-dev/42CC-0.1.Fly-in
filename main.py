import sys
from typing import Any
from errors import ParseError
from parser import Parser
from random import randint
from GFX import (
    visual,
    SpriteContainer,
)

WINDOW_W = 1920
WINDOW_H = 1080 - 48


def on_key(keycode: int, params: dict[str, Any]) -> None:
    match keycode:
        case 65307:  # Esc
            on_close(None)


def on_loop(params: dict[str, Any]) -> None:
    nodes = params["spritecontainers"]["nodes"]
    drones = params["spritecontainers"]["drones"]

    for node in nodes:
        node.update_frame_index()
        node.draw()

    for drone in drones:
        drone.update_frame_index()
        drone.draw()

    # Disegna linee connessioni nodi
    ...


def on_close(_: Any) -> None:
    visual.mlx.mlx_loop_exit(visual.mlx_ptr)


NODE_SPR_SIZE = 72
DRONE_SPR_SIZE = 72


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
        x = int(x0 + (node.x - min_x) * hgap) - NODE_SPR_SIZE // 2
        y = int(y0 + (node.y - min_y) * vgap) - NODE_SPR_SIZE // 2
        node.spritecontainer = SpriteContainer("node", x, y, 4)
        mlx_params["spritecontainers"]["nodes"].append(
            node.spritecontainer
        )

    # Crea gli sprite dei droni
    mlx_params["spritecontainers"]["drones"] = []
    for drone in level.drones:
        yoff = randint(-maxabsoffset, maxabsoffset)
        xoff = randint(-maxabsoffset, maxabsoffset)
        x = level.start.spritecontainer.x + xoff
        y = level.start.spritecontainer.y + yoff
        drone.spritecontainer = SpriteContainer("drone", x, y, 10)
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

"""MiniLibX drawing helpers: sprites, image surfaces, blits."""

import time
from typing import Any


def strip_png_trailing(path: str) -> None:
    """Toglie i byte dopo IEND, se ci sono."""
    with open(path, "rb") as f:
        data = f.read()
    pos = 8
    while pos + 8 <= len(data):
        length = int.from_bytes(data[pos : pos + 4], "big")
        ctype = data[pos + 4 : pos + 8]
        pos += 12 + length
        if ctype == b"IEND":
            break
    else:
        return
    if pos < len(data):
        with open(path, "wb") as f:
            f.write(data[:pos])


class Visual:
    def __init__(self) -> None:
        self.mlx: Any = None
        self.mlx_ptr: Any = None
        self.win: Any = None
        self.offset_x = 0
        self.offset_y = 0
        self.spritesets: dict[str, list[tuple[Any, int, int]]] = {}

    def load_spriteset(
        self, key: str, framesfiles_paths: list[str]
    ) -> None:
        if key in self.spritesets:
            return
        frames: list[tuple[Any, int, int]] = []
        try:
            for framefile in framesfiles_paths:
                strip_png_trailing(framefile)
                img, w, h = self.mlx.mlx_png_file_to_image(
                    self.mlx_ptr, framefile
                )
                if not img:
                    raise Exception(f"Can't load {framefile}")
                frames.append((img, w, h))
        except Exception:
            for img, _, _ in frames:
                self.mlx.mlx_destroy_image(self.mlx_ptr, img)
            raise
        self.spritesets[key] = frames

    def setup_mlx(self) -> None:
        from mlx import Mlx

        self.mlx = Mlx()

        self.mlx_ptr = self.mlx.mlx_init()
        self.win = self.mlx.mlx_new_window(
            self.mlx_ptr, 1920, 1080, "Amazing!"
        )
        if not self.mlx_ptr:
            raise RuntimeError("can't connect to the display")
        if not self.win:
            raise RuntimeError("can't create the window")

    def load_swapped_spriteset(
        self, key: str, src_key: str, mapping: dict[int, int]
    ) -> None:
        if key in self.spritesets:
            return
        frames: list[tuple[Any, int, int]] = []
        for img, w, h in self.spritesets[src_key]:
            new = self.mlx.mlx_new_image(self.mlx_ptr, w, h)
            _copy_rect(new, img, w, h)
            swap_colors(new, mapping)
            frames.append((new, w, h))
        self.spritesets[key] = frames

    def clean(self) -> None:
        for frames in self.spritesets.values():
            for img, _, _ in frames:
                self.mlx.mlx_destroy_image(self.mlx_ptr, img)
            frames.clear()
        self.spritesets.clear()

        if self.win:
            self.mlx.mlx_destroy_window(self.mlx_ptr, self.win)
            self.win = None
        if self.mlx_ptr:
            self.mlx.mlx_release(self.mlx_ptr)
            self.mlx_ptr = None


visual = Visual()


class SpriteContainer:

    def __init__(self, key: str, x: int, y: int, fps: float = 6.0) -> None:
        self.frames = visual.spritesets[key]
        self.x = x
        self.y = y
        self.frame_index = 0.0
        self.fps = fps
        self.last_time: float | None = None
        self.key = key

    def set_sprite(
        self, key: str, fps: float = 6.0, frame_index: float = 0
    ) -> None:
        self.frames = visual.spritesets[key]
        self.key = key
        self.fps = fps
        self.frame_index = frame_index

    def get_current_frame(self) -> int:
        return int(self.frame_index)

    def update_frame_index(self) -> None:
        now = time.perf_counter()
        if not self.last_time:
            self.last_time = now
            return
        delta_time = now - self.last_time
        self.last_time = now

        delta_time = min(delta_time, 0.25)

        self.frame_index = (
            self.frame_index + delta_time * self.fps
        ) % len(self.frames)

    def anim_ended(self) -> bool:
        return self.get_current_frame() == len(self.frames) - 1

    def pause(self) -> None:
        self.fps = 0

    def stop(self) -> None:
        self.frame_index = 0
        self.fps = 0

    def draw(self) -> None:
        img = self.frames[self.get_current_frame()][0]
        visual.mlx.mlx_put_image_to_window(
            visual.mlx_ptr,
            visual.win,
            img,
            self.x + visual.offset_x,
            self.y + visual.offset_y,
        )


def _copy_rect(
    dst_img: Any, src_img: Any, w: int, h: int, x0: int = 0, y0: int = 0
) -> None:
    src_data, src_bpp, src_line, _ = visual.mlx.mlx_get_data_addr(src_img)
    dst_data, dst_bpp, dst_line, _ = visual.mlx.mlx_get_data_addr(dst_img)
    bytes_per_px = src_bpp // 8
    for row in range(h):
        s = row * src_line
        d = (y0 + row) * dst_line + x0 * bytes_per_px
        dst_data[d : d + w * bytes_per_px] = src_data[
            s : s + w * bytes_per_px
        ]


def swap_colors(
    img: Any,
    mapping: dict[int, int],
    first_row: int = 0,
    last_row: int | None = None,
) -> None:
    if not mapping:
        return
    data, _, line, _ = visual.mlx.mlx_get_data_addr(img)
    pixels = data.cast("I")
    start = first_row * (line // 4)
    stop = len(pixels) if last_row is None else last_row * (line // 4)
    for i, px in enumerate(pixels[start:stop], start):
        new = mapping.get(px)
        if new is not None:
            pixels[i] = new

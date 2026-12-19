"""MiniLibX drawing helpers: sprites, image surfaces, blits."""

import math
import random
import time
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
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


@dataclass
class BlitLayer:
    """Sprite da disegnare in un Blit: frame `frame` dello spriteset
    `key`, con (x, y) al centro."""

    key: str
    frame: int
    x: float
    y: float


@dataclass
class Blit:
    """Un frame composto: canvas opaco width x height su cui si
    disegnano i layer in ordine (con alpha). Si passa a
    Visual.load_spriteset al posto di un Path."""

    width: int
    height: int
    layers: list[BlitLayer] = field(default_factory=list)
    background: int = 0xFF000000  # ARGB


class Visual:
    def __init__(self) -> None:
        self.mlx: Any = None
        self.mlx_ptr: Any = None
        self.win: Any = None
        self.offset_x = 0
        self.offset_y = 0
        self.win_w = 1920
        self.win_h = 1080
        self.snap = 4  # griglia pixel-art (px schermo); 1 = nessuno snap
        self.spritesets: dict[str, list[tuple[Any, int, int]]] = {}

    def load_spriteset(
        self, key: str, sources: Sequence[str | Path | Blit]
    ) -> None:
        """Crea uno spriteset. Ogni frame e' un Path (file png) oppure
        un Blit (frame composto da spriteset gia' caricati)."""
        if key in self.spritesets:
            return
        frames: list[tuple[Any, int, int]] = []
        try:
            for src in sources:
                if isinstance(src, Blit):
                    frames.append(self._compose(src))
                    continue
                path = str(src)
                strip_png_trailing(path)
                img, w, h = self.mlx.mlx_png_file_to_image(
                    self.mlx_ptr, path
                )
                if not img:
                    raise Exception(f"Can't load {path}")
                frames.append((img, w, h))
        except Exception:
            for img, _, _ in frames:
                self.mlx.mlx_destroy_image(self.mlx_ptr, img)
            raise
        self.spritesets[key] = frames

    def _compose(self, blit: Blit) -> tuple[Any, int, int]:
        """Rasterizza un Blit in una nuova immagine opaca."""
        w, h = blit.width, blit.height
        img = self.mlx.mlx_new_image(self.mlx_ptr, w, h)
        try:
            data, _, line, _ = self.mlx.mlx_get_data_addr(img)
            px = blit.background.to_bytes(4, "little")
            data[: line * h] = px * (line // 4 * h)
            for layer in blit.layers:
                src, sw, sh = self.spritesets[layer.key][layer.frame]
                blit_alpha(
                    img,
                    w,
                    h,
                    src,
                    sw,
                    sh,
                    self.snap_px(layer.x - sw / 2),
                    self.snap_px(layer.y - sh / 2),
                )
        except Exception:
            self.mlx.mlx_destroy_image(self.mlx_ptr, img)
            raise
        return img, w, h

    def snap_px(self, v: float) -> int:
        """Arrotonda una coordinata schermo alla griglia pixel-art."""
        return round(v / self.snap) * self.snap

    def setup_mlx(self) -> None:
        from mlx import Mlx

        self.mlx = Mlx()

        self.mlx_ptr = self.mlx.mlx_init()
        self.win = self.mlx.mlx_new_window(
            self.mlx_ptr, self.win_w, self.win_h, "Amazing!"
        )
        if not self.mlx_ptr:
            raise RuntimeError("can't connect to the display")
        if not self.win:
            raise RuntimeError("can't create the window")

    def load_swapped_spriteset(
        self,
        key: str,
        src_key: str,
        mapping: dict[tuple[int, ...], tuple[int, ...]],
    ) -> None:
        """Copia lo spriteset src_key sostituendo i colori di mapping.

        mapping: {(r, g, b): (r, g, b)}; un colore puo' avere anche
        l'alpha: (r, g, b, a). Senza alpha vale 255.
        """
        if key in self.spritesets:
            return
        argb = {
            _rgba_to_argb(k): _rgba_to_argb(v) for k, v in mapping.items()
        }
        frames: list[tuple[Any, int, int]] = []
        for img, w, h in self.spritesets[src_key]:
            new = self.mlx.mlx_new_image(self.mlx_ptr, w, h)
            _copy_rect(new, img, w, h)
            swap_colors(new, argb)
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
    """Sprite animato. (x, y) e' il CENTRO dello sprite.

    key e' la chiave di uno spriteset gia' caricato (visual.spritesets).
    """

    def __init__(
        self, key: str, x: float, y: float, fps: float = 6.0
    ) -> None:
        self.key = key
        self.frames = visual.spritesets[key]
        self.x: float = float(x)
        self.y: float = float(y)
        self.frame_index = 0.0
        self.fps = fps
        self.last_time: float | None = None
        self.dt = 0.0

    def update(self) -> None:
        """Aggiorna lo stato (una volta per frame)."""
        self.update_frame_index()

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
            self.dt = 0.0
            return
        delta_time = now - self.last_time
        self.last_time = now
        self.dt = delta_time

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
        """Disegna lo sprite con (x, y) al CENTRO del frame."""
        img, w, h = self.frames[self.get_current_frame()]
        visual.mlx.mlx_put_image_to_window(
            visual.mlx_ptr,
            visual.win,
            img,
            visual.snap_px(self.x - w / 2) + visual.offset_x,
            visual.snap_px(self.y - h / 2) + visual.offset_y,
        )


class DroneSpriteContainer(SpriteContainer):
    """Sprite che orbita morbidamente attorno a (rawx, rawy).

    rawx, rawy sono le coordinate schermo del "nucleo". Un punto
    attrattore percorre una traiettoria lenta e ondulata (una sinusoide
    per asse, frequenze e fasi casuali) attorno al nucleo; x,y lo
    inseguono con una molla morbida, quindi ritardano, scavalcano e
    tornano: come un elettrone attorno al nucleo.
    """

    def __init__(
        self,
        key: str,
        x: float,
        y: float,
        fps: float = 6.0,
        stiffness: float = 20.0,
        damping: float = 3.5,
        radius: float = 25.0,
        orbit_speed: float = 2.3,
        max_speed: float = 500.0,
    ) -> None:
        super().__init__(key, x, y, fps)
        self.rawx: float = float(x)
        self.rawy: float = float(y)
        self.vx: float = 0.0
        self.vy: float = 0.0
        self.stiffness = stiffness  # forza della spinta verso l'attrattore
        self.damping = damping  # basso = piu' overshoot
        self.radius = radius  # ampiezza dell'orbita (px)
        self.orbit_speed = orbit_speed  # moltiplicatore velocita' orbita
        self.max_speed = max_speed  # tetto alla velocita' (px/s)
        # Frequenze (rad/s) e fasi diverse per asse e per drone.
        self._wx = random.uniform(1.3, 2.1)
        self._wy = random.uniform(1.3, 2.1)
        self._px = random.uniform(0, math.tau)
        self._py = random.uniform(0, math.tau)
        self._ax = random.uniform(0.7, 1.0)  # ellisse, non cerchio
        self._ay = random.uniform(0.7, 1.0)
        self._t = random.uniform(0, 100)

    def set_target(self, rawx: float, rawy: float) -> None:
        """Imposta il nucleo attorno a cui orbitare (coord schermo)."""
        self.rawx = float(rawx)
        self.rawy = float(rawy)

    def snap_to_target(self) -> None:
        """Teletrasporta lo sprite sul nucleo e azzera la velocita'."""
        self.x, self.y = self.rawx, self.rawy
        self.vx = self.vy = 0.0

    def update(self) -> None:
        """Aggiorna animazione e movimento (una volta per frame)."""
        self.update_frame_index()
        self.update_motion()

    def update_motion(self) -> None:
        """Molla verso un attrattore che orbita attorno a (rawx, rawy)."""
        dt = min(self.dt, 0.05)  # dt piccolo = integrazione stabile
        if dt <= 0:
            return
        self._t += dt * self.orbit_speed

        tx = self.rawx + self.radius * self._ax * math.sin(
            self._wx * self._t + self._px
        )
        ty = self.rawy + self.radius * self._ay * math.sin(
            self._wy * self._t + self._py
        )

        ax = (tx - self.x) * self.stiffness - self.vx * self.damping
        ay = (ty - self.y) * self.stiffness - self.vy * self.damping
        self.vx += ax * dt
        self.vy += ay * dt

        speed = math.hypot(self.vx, self.vy)
        if speed > self.max_speed:
            k = self.max_speed / speed
            self.vx *= k
            self.vy *= k

        self.x += self.vx * dt
        self.y += self.vy * dt


def _rgba_to_argb(color: tuple[int, ...]) -> int:
    """(r, g, b) o (r, g, b, a) -> int 0xAARRGGBB (alpha 255 se manca)."""
    if len(color) == 3:
        r, g, b = color
        a = 255
    elif len(color) == 4:
        r, g, b, a = color
    else:
        raise ValueError(f"colore non valido: {color!r}")
    return (a << 24) | (r << 16) | (g << 8) | b


def blit_alpha(
    dst: Any,
    dw: int,
    dh: int,
    src: Any,
    sw: int,
    sh: int,
    x0: int,
    y0: int,
) -> None:
    """Disegna src su dst con (x0, y0) in alto a sinistra, con alpha.

    Il quarto byte del pixel e' l'alpha (0 trasparente, 255 opaco).
    dst viene considerata opaca: il risultato ha alpha 255.
    """
    ddata, _, dline, _ = visual.mlx.mlx_get_data_addr(dst)
    sdata, _, sline, _ = visual.mlx.mlx_get_data_addr(src)
    d32 = ddata.cast("I")
    s32 = sdata.cast("I")
    dstride = dline // 4
    sstride = sline // 4
    cx0, cx1 = max(0, -x0), min(sw, dw - x0)
    cy0, cy1 = max(0, -y0), min(sh, dh - y0)
    for sy in range(cy0, cy1):
        so = sy * sstride
        do = (y0 + sy) * dstride + x0
        for sx in range(cx0, cx1):
            p = s32[so + sx]
            a = p >> 24
            if a == 255:
                d32[do + sx] = p
            elif a:
                q = d32[do + sx]
                inv = 255 - a
                r = (
                    ((p >> 16) & 255) * a + ((q >> 16) & 255) * inv
                ) // 255
                gr = (((p >> 8) & 255) * a + ((q >> 8) & 255) * inv) // 255
                b = ((p & 255) * a + (q & 255) * inv) // 255
                d32[do + sx] = 0xFF000000 | (r << 16) | (gr << 8) | b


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

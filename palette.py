"""PICO-8 palette and light/dark pairs for the map colors."""

from colors import Color

# Palette (index, hex) -- PICO-8, sampled from the reference image.
palette: dict[str, Color] = {
    "black": Color("black", 0, 0, 2),  #  0 #000002
    "dark_blue": Color("dark_blue", 29, 43, 83),  #  1 #1D2B53
    "dark_purple": Color("dark_purple", 126, 37, 83),  #  2 #7E2553
    "dark_green": Color("dark_green", 0, 135, 81),  #  3 #008751
    "brown": Color("brown", 171, 82, 54),  #  4 #AB5236
    "dark_gray": Color("dark_gray", 95, 87, 79),  #  5 #5F574F
    "light_gray": Color("light_gray", 194, 195, 199),  #  6 #C2C3C7
    "white": Color("white", 255, 241, 232),  #  7 #FFF1E8
    "red": Color("red", 255, 0, 77),  #  8 #FF004D
    "orange": Color("orange", 255, 163, 0),  #  9 #FFA300
    "yellow": Color("yellow", 255, 236, 39),  # 10 #FFEC27
    "green": Color("green", 0, 228, 54),  # 11 #00E436
    "blue": Color("blue", 41, 173, 255),  # 12 #29ADFF
    "lavender": Color("lavender", 131, 118, 156),  # 13 #83769C
    "pink": Color("pink", 255, 119, 168),  # 14 #FF77A8
    "peach": Color("peach", 255, 204, 170),  # 15 #FFCCAA
}

# For each color name accepted in the maps: (light, dark) as palette names.
#
# Generated automatically, then meant to be edited by hand:
#   light: palette color with the closest hue, weighted with the closest
#          lightness (L*); grays/whites only match the neutral colors.
#   dark:  mostly by lightness: the palette color nearest to
#          L*(light) - 28 and at least 8 darker than the light; hue only
#          breaks ties.
PAIRS: dict[str, tuple[str, str]] = {
    "black": ("black", "black"),
    "blue": ("dark_blue", "black"),
    "brown": ("brown", "dark_purple"),
    "crimson": ("red", "dark_purple"),
    "cyan": ("blue", "dark_green"),
    "darkred": ("dark_purple", "black"),
    "gold": ("yellow", "orange"),
    "green": ("dark_green", "dark_blue"),
    "lime": ("green", "dark_green"),
    "magenta": ("pink", "dark_purple"),
    "maroon": ("dark_purple", "black"),
    "orange": ("orange", "brown"),
    "purple": ("dark_purple", "black"),
    "red": ("red", "dark_purple"),
    "violet": ("dark_purple", "black"),
    "yellow": ("yellow", "orange"),
    "gray": ("dark_gray", "black"),
    "white": ("white", "light_gray"),
    "grey": ("dark_gray", "black"),
    "pink": ("pink", "dark_purple"),
    "teal": ("dark_green", "dark_blue"),
    "navy": ("dark_blue", "black"),
    "olive": ("dark_green", "dark_green"),
    "silver": ("light_gray", "dark_gray"),
    "indigo": ("dark_blue", "black"),
    "turquoise": ("dark_green", "dark_blue"),
    "salmon": ("peach", "pink"),
    "coral": ("orange", "brown"),
    "beige": ("white", "light_gray"),
    "khaki": ("yellow", "green"),
    "lavender": ("white", "light_gray"),
    "darkgreen": ("dark_green", "dark_blue"),
    "darkblue": ("dark_blue", "black"),
    "lightblue": ("blue", "dark_purple"),
    "lightgreen": ("green", "dark_green"),
}


def _key(name: str) -> str:
    """Return the lowercase name if it is in PAIRS, else "grey"."""
    name = name.lower()
    return name if name in PAIRS else "grey"


def light_dark(name: str) -> tuple[Color, Color]:
    """Return the (light, dark) palette colors for a map color name.

    Names not in PAIRS fall back to the pair of "grey".
    """
    light, dark = PAIRS[_key(name)]
    return palette[light], palette[dark]


def get_color(name: str) -> Color:
    """Return the Color of a map color name.

    The Color keeps the map name (so it is a key of PAIRS) and takes the
    RGB of its light palette color. Names not in PAIRS become "grey".
    """
    key = _key(name)
    return Color(key, *palette[PAIRS[key][0]].to_tuple())

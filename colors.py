"""RGB colors used to draw zones."""


class Color:
    """A named RGB color.

    Attributes:
        name: Color name.
        r: Red component (0-255).
        g: Green component (0-255).
        b: Blue component (0-255).
    """

    def __init__(self, name: str, r: int, g: int, b: int) -> None:
        """Create a color from its name and RGB components."""
        self.name: str = name
        self.r: int = r
        self.g: int = g
        self.b: int = b

    def __str__(self) -> str:
        """Return the color as name(r,g,b)."""
        return f"{self.name}({self.r},{self.g},{self.b})"


RGBCOLORS: dict[str, Color] = {
    "black": Color("black", 0, 0, 0),
    "blue": Color("blue", 0, 0, 255),
    "brown": Color("brown", 139, 69, 19),
    "crimson": Color("crimson", 220, 20, 60),
    "cyan": Color("cyan", 0, 255, 255),
    "darkred": Color("darkred", 139, 0, 0),
    "gold": Color("gold", 255, 215, 0),
    "green": Color("green", 0, 128, 0),
    "lime": Color("lime", 0, 255, 0),
    "magenta": Color("magenta", 255, 0, 255),
    "maroon": Color("maroon", 128, 0, 0),
    "orange": Color("orange", 255, 165, 0),
    "purple": Color("purple", 128, 0, 128),
    "red": Color("red", 255, 0, 0),
    "violet": Color("violet", 238, 130, 238),
    "yellow": Color("yellow", 255, 255, 0),
    "gray": Color("gray", 128, 128, 128),
    "white": Color("white", 255, 255, 255),
    "grey": Color("grey", 128, 128, 128),
    "pink": Color("pink", 255, 192, 203),
    "teal": Color("teal", 0, 128, 128),
    "navy": Color("navy", 0, 0, 128),
    "olive": Color("olive", 128, 128, 0),
    "silver": Color("silver", 192, 192, 192),
    "indigo": Color("indigo", 75, 0, 130),
    "turquoise": Color("turquoise", 64, 224, 208),
    "salmon": Color("salmon", 250, 128, 114),
    "coral": Color("coral", 255, 127, 80),
    "beige": Color("beige", 245, 245, 220),
    "khaki": Color("khaki", 240, 230, 140),
    "lavender": Color("lavender", 230, 230, 250),
    "darkgreen": Color("darkgreen", 0, 100, 0),
    "darkblue": Color("darkblue", 0, 0, 139),
    "lightblue": Color("lightblue", 173, 216, 230),
    "lightgreen": Color("lightgreen", 144, 238, 144),
}


def get_rgbcolor(name: str) -> Color:
    """Return the Color for a name, gray if the name is unknown."""
    return RGBCOLORS.get(name.lower(), RGBCOLORS["gray"])

"""RGB color class."""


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

    def to_tuple(self) -> tuple[int, int, int]:
        """Return the color as an (r, g, b) tuple."""
        return (self.r, self.g, self.b)

    def __str__(self) -> str:
        """Return the color as name(r,g,b)."""
        return f"{self.name}({self.r},{self.g},{self.b})"

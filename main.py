"""Entry point: parse a map and print a summary."""
import sys

from errors import ParseError
from level import Level

DEFAULT_MAP = "maps/medium/02_circular_loop.txt"


def main() -> int:
    """Load the map given on the command line and show it."""
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_MAP
    try:
        level = Level(path)
    except (OSError, ParseError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    level.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())

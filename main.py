import sys

from errors import ParseError
from parser import Parser

def main() -> int:
    if len(sys.argv) == 2:
        map_path = sys.argv[1] 
    else:
        sys.exit("Error: please provide a map file.")
    
    try:
        level = Parser(map_path).parse()
    except (OSError, ParseError) as err:
        print(f"Error: {err}", file=sys.stderr)
        return 1
    level.show()
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""Custom exceptions of the project."""


class ParseError(Exception):
    """Raised when the map file is invalid.

    Attributes:
        message: Human readable cause of the error.
        line_no: 1-based line of the map file, or None if not line-bound.
    """

    def __init__(self, message: str, line_no: int | None = None) -> None:
        """Build the error and prefix the message with the line number."""
        prefix = f"line {line_no}: " if line_no is not None else ""
        super().__init__(f"{prefix}{message}")
        self.message = message
        self.line_no = line_no

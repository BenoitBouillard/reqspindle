"""Validate literal implementation references without interpreting or looking them up."""

import re
from unicodedata import category
from urllib.parse import unquote_to_bytes

from .filesystem import safe_segment

ESCAPE_RUN = re.compile(r"(?:%[0-9a-fA-F]{2})+")


def safe_implementation_path(value):
    for segment in value.split("/"):
        if (not safe_segment(segment) or segment.lower() == ".git"
                or any(category(char) == "Cc" for char in segment)):
            return False
        for match in ESCAPE_RUN.finditer(segment):
            raw = unquote_to_bytes(match[0])
            if any(byte < 32 or byte in b"\x7f%/\\" for byte in raw):
                return False
            try:
                decoded = raw.decode("utf-8")
            except UnicodeDecodeError:
                if any(0x80 <= byte <= 0x9f for byte in raw):
                    return False
            else:
                if any(category(char) == "Cc" for char in decoded):
                    return False
        # Latin-1 maps escaped ASCII byte-for-byte without normalizing other text.
        decoded_segment = ESCAPE_RUN.sub(
            lambda match: unquote_to_bytes(match[0]).decode("latin-1"), segment
        )
        if decoded_segment.lower() in {".", "..", ".git"}:
            return False
    return True


def safe_implementation_selector(value):
    return bool(value.strip()) and all(
        category(char) not in {"Cc", "Cs", "Zl", "Zp"} for char in value
    )

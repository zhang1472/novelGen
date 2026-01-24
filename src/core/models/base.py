from enum import Enum


class Status(str, Enum):
    OPEN = "OPEN"
    RESOLVED = "RESOLVED"
    DISCARDED = "DISCARDED"

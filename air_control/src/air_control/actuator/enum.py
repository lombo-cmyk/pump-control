import enum


class Position(enum.Enum):
    LEFT = "LEFT"
    RIGHT = "RIGHT"


POSITION_TO_STATE = {
    Position.LEFT: True,
    Position.RIGHT: False,
}

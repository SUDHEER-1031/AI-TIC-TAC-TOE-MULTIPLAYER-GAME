from dataclasses import dataclass, field
from random import choices
from string import ascii_uppercase, digits


@dataclass
class Room:
    code: str
    players: dict = field(default_factory=dict)
    board: list = field(default_factory=lambda: [""] * 9)
    turn: str = "X"
    finished: bool = False


rooms = {}
WIN_LINES = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))


def create_code():
    while True:
        code = "".join(choices(ascii_uppercase + digits, k=5))
        if code not in rooms:
            return code


def check_winner(board):
    for line in WIN_LINES:
        a, b, c = line
        if board[a] and board[a] == board[b] == board[c]:
            return board[a], line
    if all(board):
        return "draw", None
    return None, None

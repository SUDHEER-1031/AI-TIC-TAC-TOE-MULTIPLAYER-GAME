import math

WIN_LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)


def winner(board):
    for a, b, c in WIN_LINES:
        if board[a] and board[a] == board[b] == board[c]:
            return board[a]
    return None


def available_moves(board):
    return [i for i, value in enumerate(board) if not value]


def minimax(board, maximizing, depth, alpha, beta):
    result = winner(board)
    if result == "O":
        return 10 - depth
    if result == "X":
        return depth - 10
    moves = available_moves(board)
    if not moves:
        return 0

    if maximizing:
        score = -math.inf
        for move in moves:
            board[move] = "O"
            score = max(score, minimax(board, False, depth + 1, alpha, beta))
            board[move] = ""
            alpha = max(alpha, score)
            if beta <= alpha:
                break
        return score

    score = math.inf
    for move in moves:
        board[move] = "X"
        score = min(score, minimax(board, True, depth + 1, alpha, beta))
        board[move] = ""
        beta = min(beta, score)
        if beta <= alpha:
            break
    return score


def best_move(board):
    """Return the unbeatable move for O, or None if no move remains."""
    moves = available_moves(board)
    if not moves:
        return None
    best_score, selected = -math.inf, moves[0]
    for move in moves:
        board[move] = "O"
        score = minimax(board, False, 0, -math.inf, math.inf)
        board[move] = ""
        if score > best_score:
            best_score, selected = score, move
    return selected

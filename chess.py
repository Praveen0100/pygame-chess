import pygame
import sys
from copy import deepcopy

# Constants
WIDTH, HEIGHT = 640, 640
ROWS, COLS = 8, 8
SQUARE_SIZE = WIDTH // COLS

# Colors
WHITE = (240, 217, 181)
BLACK = (181, 136, 99)
HIGHLIGHT = (186, 202, 68)
CHECK_COLOR = (255, 0, 0)
MOVE_HIGHLIGHT = (100, 255, 100)
POPUP_BG = (50, 50, 50)
POPUP_TEXT = (255, 255, 255)
BUTTON_COLOR = (100, 100, 255)
BUTTON_HOVER = (150, 150, 255)

# Load pieces
PIECES = {}
PIECE_NAMES = ['bR', 'bN', 'bB', 'bQ', 'bK', 'bP', 'wR', 'wN', 'wB', 'wQ', 'wK', 'wP']
for name in PIECE_NAMES:
    PIECES[name] = pygame.transform.scale(
        pygame.image.load(f'assets/{name}.png'), (SQUARE_SIZE, SQUARE_SIZE)
    )


class Piece:
    def __init__(self, kind, color):
        self.kind = kind.upper()
        self.color = color

    def __repr__(self):
        return f"{self.color}{self.kind}"


class Board:
    def __init__(self):
        self.board = [[None for _ in range(8)] for _ in range(8)]
        self.to_move = 'w'
        self.setup_startpos()

    def setup_startpos(self):
        layout = [
            'rnbqkbnr',
            'pppppppp',
            '........',
            '........',
            '........',
            '........',
            'PPPPPPPP',
            'RNBQKBNR',
        ]
        for r in range(8):
            for c in range(8):
                ch = layout[r][c]
                if ch != '.':
                    color = 'w' if ch.isupper() else 'b'
                    self.board[r][c] = Piece(ch.upper(), color)

    def draw(self, win, selected_square=None):
        # Draw squares and pieces
        for r in range(ROWS):
            for c in range(COLS):
                color = WHITE if (r + c) % 2 == 0 else BLACK
                pygame.draw.rect(
                    win, color, (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE)
                )
                piece = self.board[r][c]
                if piece:
                    win.blit(
                        PIECES[f'{piece.color}{piece.kind}'],
                        (c * SQUARE_SIZE, r * SQUARE_SIZE),
                    )

        # Highlight king in check
        for color in ['w', 'b']:
            if self.is_in_check(color):
                kr, kc = self.find_king(color)
                pygame.draw.rect(
                    win,
                    CHECK_COLOR,
                    (kc * SQUARE_SIZE, kr * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE),
                    5,
                )

        # Highlight legal moves if a piece is selected
        if selected_square:
            sr, sc = selected_square
            moves = self.get_legal_moves(sr, sc)
            for er, ec in moves:
                pygame.draw.rect(
                    win,
                    MOVE_HIGHLIGHT,
                    (ec * SQUARE_SIZE, er * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE),
                    5,
                )

    def move_piece(self, start, end):
        sr, sc = start
        er, ec = end
        piece = self.board[sr][sc]
        if not piece or piece.color != self.to_move:
            return False

        moves = self.get_legal_moves(sr, sc)
        if (er, ec) not in moves:
            return False

        self.board[er][ec] = piece
        self.board[sr][sc] = None

        if piece.kind == 'P' and (er == 0 or er == 7):
            self.board[er][ec] = Piece('Q', piece.color)

        self.to_move = 'b' if self.to_move == 'w' else 'w'
        return True

    def find_king(self, color):
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p and p.color == color and p.kind == 'K':
                    return (r, c)
        return None

    def is_in_check(self, color):
        king_pos = self.find_king(color)
        if not king_pos:
            return False
        kr, kc = king_pos
        enemy = 'b' if color == 'w' else 'w'
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p and p.color == enemy:
                    moves = self.get_legal_moves(r, c, ignore_check=True)
                    if (kr, kc) in moves:
                        return True
        return False

    def get_legal_moves(self, r, c, ignore_check=False):
        piece = self.board[r][c]
        if not piece:
            return []
        moves = []
        color = piece.color
        directions = []

        def inside_board(x, y):
            return 0 <= x < 8 and 0 <= y < 8

        if piece.kind == 'P':
            step = -1 if color == 'w' else 1
            start_row = 6 if color == 'w' else 1
            if inside_board(r + step, c) and not self.board[r + step][c]:
                moves.append((r + step, c))
                if r == start_row and not self.board[r + 2 * step][c]:
                    moves.append((r + 2 * step, c))
            for dc in [-1, 1]:
                nr, nc = r + step, c + dc
                if inside_board(nr, nc) and self.board[nr][nc]:
                    if self.board[nr][nc].color != color:
                        moves.append((nr, nc))

        elif piece.kind == 'R':
            directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        elif piece.kind == 'B':
            directions = [(-1, -1), (-1, 1), (1, -1), (1, 1)]
        elif piece.kind == 'Q':
            directions = [
                (-1, 0), (1, 0), (0, -1), (0, 1),
                (-1, -1), (-1, 1), (1, -1), (1, 1)
            ]
        elif piece.kind == 'N':
            for dr, dc in [(-2, -1), (-2, 1), (-1, -2), (-1, 2),
                           (1, -2), (1, 2), (2, -1), (2, 1)]:
                nr, nc = r + dr, c + dc
                if inside_board(nr, nc):
                    if not self.board[nr][nc] or self.board[nr][nc].color != color:
                        moves.append((nr, nc))
        elif piece.kind == 'K':
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == dc == 0:
                        continue
                    nr, nc = r + dr, c + dc
                    if inside_board(nr, nc):
                        if not self.board[nr][nc] or self.board[nr][nc].color != color:
                            moves.append((nr, nc))

        for dr, dc in directions:
            nr, nc = r + dr, c + dc
            while inside_board(nr, nc):
                if not self.board[nr][nc]:
                    moves.append((nr, nc))
                else:
                    if self.board[nr][nc].color != color:
                        moves.append((nr, nc))
                    break
                nr += dr
                nc += dc

        if not ignore_check:
            safe_moves = []
            for er, ec in moves:
                temp = deepcopy(self)
                temp.board[er][ec] = temp.board[r][c]
                temp.board[r][c] = None
                if not temp.is_in_check(color):
                    safe_moves.append((er, ec))
            moves = safe_moves

        return moves

    def has_moves(self, color):
        """Check if player has any legal moves left."""
        for r in range(8):
            for c in range(8):
                p = self.board[r][c]
                if p and p.color == color:
                    if self.get_legal_moves(r, c):
                        return True
        return False


def get_square_under_mouse():
    mouse_pos = pygame.Vector2(pygame.mouse.get_pos())
    x, y = [int(v // SQUARE_SIZE) for v in mouse_pos]
    return y, x


def show_popup(win, message):
    font = pygame.font.SysFont(None, 40)
    small_font = pygame.font.SysFont(None, 30)
    popup_rect = pygame.Rect(WIDTH//4, HEIGHT//3, WIDTH//2, HEIGHT//3)
    win.fill((0, 0, 0))
    pygame.draw.rect(win, POPUP_BG, popup_rect)
    text = font.render(message, True, POPUP_TEXT)
    win.blit(text, (popup_rect.centerx - text.get_width()//2, popup_rect.top + 40))

    # Buttons
    restart_button = pygame.Rect(popup_rect.left + 50, popup_rect.bottom - 80, 150, 50)
    exit_button = pygame.Rect(popup_rect.right - 200, popup_rect.bottom - 80, 150, 50)

    pygame.draw.rect(win, BUTTON_COLOR, restart_button)
    pygame.draw.rect(win, BUTTON_COLOR, exit_button)

    restart_text = small_font.render("Restart", True, (0, 0, 0))
    exit_text = small_font.render("Exit", True, (0, 0, 0))
    win.blit(restart_text, (restart_button.centerx - restart_text.get_width()//2, restart_button.centery - 10))
    win.blit(exit_text, (exit_button.centerx - exit_text.get_width()//2, exit_button.centery - 10))

    pygame.display.flip()

    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.MOUSEBUTTONDOWN:
                if restart_button.collidepoint(event.pos):
                    return "restart"
                if exit_button.collidepoint(event.pos):
                    return "exit"


def main():
    pygame.init()
    win = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption('Python Chess — Checkmate Detection')

    board = Board()
    selected_square = None

    clock = pygame.time.Clock()
    run = True
    while run:
        clock.tick(60)

        # Check for checkmate/stalemate
        current_color = board.to_move
        in_check = board.is_in_check(current_color)
        has_moves = board.has_moves(current_color)
        if in_check and not has_moves:
            choice = show_popup(win, f"{current_color.upper()} is Checkmated!")
            if choice == "restart":
                board = Board()
                selected_square = None
            else:
                run = False
        elif not in_check and not has_moves:
            choice = show_popup(win, "Stalemate!")
            if choice == "restart":
                board = Board()
                selected_square = None
            else:
                run = False

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                pos = get_square_under_mouse()
                piece = board.board[pos[0]][pos[1]]
                if selected_square:
                    if board.move_piece(selected_square, pos):
                        selected_square = None
                    else:
                        if piece and piece.color == board.to_move:
                            selected_square = pos
                        else:
                            selected_square = None
                else:
                    if piece and piece.color == board.to_move:
                        selected_square = pos

        board.draw(win, selected_square)
        if selected_square:
            r, c = selected_square
            pygame.draw.rect(
                win, HIGHLIGHT, (c * SQUARE_SIZE, r * SQUARE_SIZE, SQUARE_SIZE, SQUARE_SIZE), 4
            )

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == '__main__':
    main()
